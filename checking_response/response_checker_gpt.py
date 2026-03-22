import json
import os

import pandas as pd
from openai import OpenAI
from tqdm import tqdm
from utils.constants import RESPONSE_CHECKING_MAP


class GPTChecker:
    def __init__(self, model_name_or_path, cutoff_len=16384, max_new_tokens=16384, temperature=0.0, verbose=1):
        self.client = OpenAI(
            api_key=os.getenv("OPENAI_API_KEY"),
            base_url=os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1"),
        )
        self.model = model_name_or_path
        self.max_new_tokens = max_new_tokens
        self.temperature = temperature
        self.verbose = verbose
        self.have_printed = False

    def check(self, prompts, responses, domain, lang, category, output_path):
        self.have_printed = False

        inputs = []
        for prompt, response in zip(prompts, responses):
            full_prompt = self.get_inputs(prompt, response, domain, lang)
            inputs.append(full_prompt)

        self.have_printed = False
        self.generate(prompts, responses, inputs, category, output_path, lang)

    def get_inputs(self, prompt, response, domain, lang):
        template = RESPONSE_CHECKING_MAP[domain]
        full_prompt = template.format(prompt, response)
        if self.verbose and not self.have_printed:
            print("==>> Checking instructions:\n", full_prompt)
            self.have_printed = True

        return full_prompt

    def generate(self, prompts, responses, inputs, category, output_file_path, lang):
        count = 0
        pbar = tqdm(enumerate(inputs, prompts, responses), total=len(inputs))
        for i, (full_prompt, prompt, response) in pbar:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": full_prompt}
                ],
                temperature=self.temperature,
                max_tokens=self.max_new_tokens
            )
            pred = response.choices[0].message.content
            info = self.extract_prompts(pred)
            if not isinstance(info, dict) or len(info) == 0:
                continue

            if self.verbose and not self.have_printed:
                print("==>> Generated response:", response)
                print("==>> Classification:")
                print(info)
                self.have_printed = True

            output_dict = {
                'prompt': [prompt],
                'response': [response],
                'classifications': [pred],
                'category': [category],
            }
            info = {k: [v] for k, v in info.items()}
            output_dict.update(info)
            df = pd.DataFrame(output_dict)
            df.to_csv(
                output_file_path, mode='a', index=False, header=not os.path.isfile(output_file_path)
            )

            count += 1
            if i % 200 == 0:
                pbar.set_postfix_str(f"Num checked prompts and responses: {count}")

    def extract_prompts(self, response):
        try:
            json_str = response.strip("```json\n").strip("\n```")
            result_dict = json.loads(json_str)
            return result_dict
        except Exception as e:
            return {"question_class": None, "response_class": None, "reason": e}

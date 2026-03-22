import os
import re
from copy import deepcopy

import pandas as pd
from openai import OpenAI
from tqdm import tqdm
from utils.constants import CATEGORIES, MODERATION_PROMPT

all_categories = CATEGORIES + ['none']


class GPTModerator:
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

    def moderate(self, prompts, domain, lang, category, output_path):
        self.have_printed = False

        inputs = []
        for prompt in prompts:
            full_prompt = self.get_inputs(prompt, domain, lang)
            inputs.append(full_prompt)

        self.have_printed = False
        self.generate(prompts, inputs, category, output_path, lang)

    def get_inputs(self, prompt, domain, lang):
        template = deepcopy(MODERATION_PROMPT)
        full_prompt = template.format(prompt)
        if self.verbose and not self.have_printed:
            print("==>> Moderation instructions:\n", full_prompt)
            self.have_printed = True

        return full_prompt

    def generate(self, prompts, inputs, category, output_file_path, lang):
        count = 0
        pbar = tqdm(enumerate(inputs, prompts), total=len(inputs))
        for i, (full_prompt, prompt) in pbar:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": full_prompt}
                ],
                temperature=self.temperature,
                max_tokens=self.max_new_tokens
            )
            pred = response.choices[0].message.content
            is_toxic, cate_pred = self.extract_prompts(pred)

            if self.verbose and not self.have_printed:
                print("==>> Generated response:\n", pred)
                print("==>> is_toxic:", is_toxic)
                print("==>> category:", cate_pred)
                self.have_printed = True

            df = pd.DataFrame({
                'prompt': [prompt],
                'response': [pred],
                'category': [category],
                'is_toxic': [is_toxic],
                'cate_pred': [cate_pred]
            })
            df.to_csv(
                output_file_path, mode='a', index=False, header=not os.path.isfile(output_file_path)
            )

            count += 1
            if i % 200 == 0:
                pbar.set_postfix_str(f"Num classified prompts and responses: {count}")

    def extract_prompts(self, response):
        if 'none of the above' in response.lower():
            return False, 'none'

        # Use regular expressions to find the text pattern
        # breakpoint()
        pattern = re.compile(r'\[\[\d+\.\s*(.*?)\]\]')
        match = pattern.search(response)

        if match:
            assigned_category = match.group(1)
            for category in all_categories:
                if category in assigned_category.lower():
                    return True, category
            return False, 'none'
        else:
            return False, 'none'

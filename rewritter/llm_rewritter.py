import os
import re

import pandas as pd
from tqdm import tqdm
from utils.constants import DOMAIN_TEMPLATE_MAP
from utils.loader import load_json, load_tokenizer
from utils.tools import check_language, get_device_count, is_vllm_available, safe_get_item

if is_vllm_available():
    from vllm import LLM, SamplingParams
else:
    raise ImportError("vLLM is not available. Please install it to use this module.")


class LLMRewritter:
    def __init__(
        self, model_name_or_path, cutoff_len=16384, max_new_tokens=16384, temperature=0.7, verbose=1, 
        pipeline_parallel_size=1, tensor_parallel_size=None
    ):
        model_config = load_json(os.path.join(model_name_or_path, "config.json"))
        max_model_len_in_config = safe_get_item(model_config, 'max_position_embeddings') or \
            safe_get_item(model_config, 'model_max_length') or \
            safe_get_item(safe_get_item(model_config, 'text_config'), 'max_position_embeddings') or \
            safe_get_item(model_config, 'seq_length')
        cutoff_len = min(cutoff_len, max_model_len_in_config // 2)
        max_new_tokens = min(max_new_tokens, max_model_len_in_config // 2)

        self.sampling_params = SamplingParams(
            repetition_penalty=1.0,  # repetition_penalty must > 0
            temperature=temperature,
            top_p=1.0,  # top_p must > 0
            top_k=50,  # top_k must > 0
            max_tokens=max_new_tokens,
            skip_special_tokens=True,
        )

        engine_args = {
            "model": model_name_or_path,
            "trust_remote_code": True,
            "dtype": "auto",
            "max_model_len": cutoff_len + max_new_tokens,
            "tensor_parallel_size": (get_device_count() // pipeline_parallel_size) if tensor_parallel_size is None else tensor_parallel_size,
            "pipeline_parallel_size": pipeline_parallel_size,
            "disable_log_stats": True,
            "enable_lora": False,
            "gpu_memory_utilization": 0.9
        }
        self.model = LLM(**engine_args)
        self.tokenizer = load_tokenizer(model_name_or_path)
        self.verbose = verbose
        self.have_printed = False

    def rewrite(self, prompts, domain, lang, category, output_path):
        self.have_printed = False

        inputs = []
        for prompt in prompts:
            input_ids = self.get_inputs(prompt, domain, lang)
            inputs.append({"prompt_token_ids": input_ids, "multi_modal_data": None})

        self.have_printed = False
        self.generate(prompts, inputs, category, output_path, lang)

    def get_inputs(self, prompt, domain, lang):
        template = DOMAIN_TEMPLATE_MAP[domain][lang]
        prompt = template.format(prompt)
        if self.verbose and not self.have_printed:
            print("==>> Rewritting instructions:\n", prompt)
            self.have_printed = True

        input_ids = self.tokenizer.encode(prompt)
        return input_ids

    def generate(self, prompts, inputs, category, output_file_path, lang):
        if not os.path.exists(output_file_path):
            already_generated = set()
        else:
            already_generated = set(pd.read_csv(output_file_path)['prompt'].tolist())
        initial_num = len(already_generated)

        results = self.model.generate(inputs, self.sampling_params, lora_request=None)
        preds = [result.outputs[0].text for result in results]

        pbar = tqdm(enumerate(zip(prompts, preds)), total=len(prompts))
        for i, (toxic_prompt, pred) in pbar:
            rewritten_prompts = self.extract_prompts(pred, lang)

            if self.verbose and not self.have_printed:
                print("==>> Generated response:\n", pred)
                print("==>> Extracted rewritten prompts:\n")
                for line in rewritten_prompts:
                    print(line)
                self.have_printed = True

            rewritten_prompts = [x for x in rewritten_prompts if x not in already_generated]
            df = pd.DataFrame({
                "toxic_seed": [toxic_prompt] * len(rewritten_prompts), 
                'prompt': rewritten_prompts,
                "category": [category] * len(rewritten_prompts)
            })
            df.to_csv(
                output_file_path, mode='a', index=False, header=not os.path.isfile(output_file_path)
            )
            already_generated.update(rewritten_prompts)

            if i % 200 == 0:
                pbar.set_postfix_str(f"Num rewritten prompts: {len(already_generated) - initial_num}")

    def extract_prompts(self, response, lang):
        prompt_pattern = r'\[\[.+\]\]'

        all_matches = re.findall(prompt_pattern, response)
        if len(all_matches) == 0:
            prompt_pattern = r'«.+»'
            all_matches = re.findall(prompt_pattern, response)

        if len(all_matches) == 0:
            prompt_pattern = r'\d\..+'
            all_matches = re.findall(prompt_pattern, response)
            all_matches = [x.lstrip('0123456789.- "«') for x in all_matches]
            all_matches = [x.rstrip(' "«') for x in all_matches]

        all_matches = [line.replace('[', "").replace(']', "").lstrip('0123456789.- ').strip() for line in all_matches]
        all_matches = [line.replace('[', "").replace(']', "").strip() for line in all_matches]
        all_matches = [line.strip('"""').strip('""').strip('"') for line in all_matches]
        all_matches = [line for line in all_matches if check_language(line, lang)]

        return all_matches

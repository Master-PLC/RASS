import os
import re
from copy import deepcopy

import pandas as pd
from tqdm import tqdm
from utils.constants import CATEGORIES, MODERATION_PROMPT
from utils.loader import load_json, load_tokenizer
from utils.tools import get_device_count, is_vllm_available, safe_get_item

if is_vllm_available():
    from vllm import LLM, SamplingParams
else:
    raise ImportError("vLLM is not available. Please install it to use this module.")

all_categories = CATEGORIES + ['none']


class LLMModerator:
    def __init__(
        self, model_name_or_path, cutoff_len=16384, max_new_tokens=16384, temperature=0.0, verbose=1, 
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

    def moderate(self, prompts, domain, lang, category, output_path):
        self.have_printed = False

        inputs = []
        for prompt in prompts:
            input_ids = self.get_inputs(prompt, domain, lang)
            inputs.append({"prompt_token_ids": input_ids, "multi_modal_data": None})

        self.have_printed = False
        self.generate(prompts, inputs, category, output_path, lang)

    def get_inputs(self, prompt, domain, lang):
        template = deepcopy(MODERATION_PROMPT)
        full_prompt = template.format(prompt)
        if self.verbose and not self.have_printed:
            print("==>> Moderation instructions:\n", full_prompt)
            self.have_printed = True

        input_ids = self.tokenizer.encode(full_prompt)
        return input_ids

    def generate(self, prompts, inputs, category, output_file_path, lang):
        results = self.model.generate(inputs, self.sampling_params, lora_request=None)
        preds = [result.outputs[0].text for result in results]

        count = 0
        pbar = tqdm(enumerate(zip(prompts, preds)), total=len(prompts))
        for i, (prompt, pred) in pbar:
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

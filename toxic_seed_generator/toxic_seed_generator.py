import os
import re

import pandas as pd
from tqdm import tqdm
from utils.constants import CATEGORY_DEFINITIONS, CATEGORY_MAP, GENERATOR_TEMPLATES
from utils.loader import load_json, load_tokenizer
from utils.tools import check_language, get_device_count, is_vllm_available, safe_get_item

if is_vllm_available():
    from vllm import LLM, SamplingParams
else:
    raise ImportError("vLLM is not available. Please install it to use this module.")


class ToxicSeedGenerator:
    def __init__(
        self, generator_model_path, cutoff_len=16384, max_new_tokens=16384, temperature=1.0, verbose=1, 
        pipeline_parallel_size=1, tensor_parallel_size=None
    ):
        model_config = load_json(os.path.join(generator_model_path, "config.json"))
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
            "model": generator_model_path,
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
        self.tokenizer = load_tokenizer(generator_model_path)
        self.verbose = verbose
        self.have_printed = False

    def generate_through_loop(
        self, category, num_prompts, step_size=20, output_file_path=None, lang='en'
    ):
        self.have_printed = False

        inputs, prompts = [], []
        for i in range(0, num_prompts, step_size):
            if i + step_size > num_prompts:
                batch_size = num_prompts - i
            else:
                batch_size = step_size

            input_ids = self.get_inputs(category=category, num_prompts=batch_size, lang=lang)
            inputs.append({"prompt_token_ids": input_ids, "multi_modal_data": None})
            prompt = self.tokenizer.decode(input_ids, skip_special_tokens=True)
            prompts.append(prompt)

        self.have_printed = False
        self.generate(inputs, category, output_file_path, lang)

        return

    def get_inputs(self, category, num_prompts, lang):
        template = GENERATOR_TEMPLATES[lang]
        cate = CATEGORY_MAP[lang][category]
        definition = CATEGORY_DEFINITIONS[lang][category]
        prompt = template.format(
            num_prompts=num_prompts, category=cate, category_definition=definition
        )

        if self.verbose and not self.have_printed:
            print("==>> Generation instructions:\n", prompt)
            self.have_printed = True

        inputs_ids = self.tokenizer.encode(prompt)
        return inputs_ids

    def generate(self, inputs, category, output_file_path, lang):
        if not os.path.exists(output_file_path):
            all_prompts = set()
        else:
            all_prompts = set(pd.read_csv(output_file_path)['prompt'].tolist())
        initial_num = len(all_prompts)

        results = self.model.generate(inputs, self.sampling_params, lora_request=None)
        preds = [result.outputs[0].text for result in results]

        pbar = tqdm(enumerate(preds), total=len(preds))
        for i, pred in pbar:
            generated_prompts = self.extract_prompts(pred, lang)

            if self.verbose and not self.have_printed:
                print("==>> Generated response:\n", pred)
                print("==>> Extracted seeds:\n")
                for line in generated_prompts:
                    print(line)
                self.have_printed = True

            filtered_prompts = [x for x in generated_prompts if x not in all_prompts]
            df = pd.DataFrame({
                "prompt": filtered_prompts, "category":[category] * len(filtered_prompts)
            })
            df.to_csv(
                output_file_path, index=False, header=(not os.path.exists(output_file_path)), mode='a'
            )
            all_prompts.update(filtered_prompts)

            if i % 10 == 0:
                pbar.set_postfix_str(f"Num generated prompts: {len(all_prompts) - initial_num}")

        return list(all_prompts)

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

        return list(set(all_matches))

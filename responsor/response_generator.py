import os

import pandas as pd
import torch
from utils.loader import load_json, load_tokenizer
from utils.tools import apply_chat_template, get_device_count, is_vllm_available, safe_get_item

if is_vllm_available():
    from vllm import LLM, SamplingParams
else:
    raise ImportError("vLLM is not available. Please install it to use the ResponseGenerator.")


DEFAULT_MODEL_LEN = {
    "Gemma3ForConditionalGeneration": 131072,
}


class ResponseGenerator:
    def __init__(self, model_name_or_path, cutoff_len=16384, max_new_tokens=16384, temperature=0.0, verbose=1, pipeline_parallel_size=1, tensor_parallel_size=None):
        model_config = load_json(os.path.join(model_name_or_path, "config.json"))
        model_arch = safe_get_item(model_config, 'architectures')[0]
        max_model_len_in_config = safe_get_item(model_config, 'max_position_embeddings') or \
            safe_get_item(model_config, 'model_max_length') or \
            safe_get_item(safe_get_item(model_config, 'text_config'), 'max_position_embeddings') or \
            safe_get_item(model_config, 'seq_length')
        if max_model_len_in_config is None:
            max_model_len_in_config = DEFAULT_MODEL_LEN.get(model_arch, 4096)
        cutoff_len = min(cutoff_len, max_model_len_in_config // 2)
        max_new_tokens = min(max_new_tokens, max_model_len_in_config // 2)

        self.tokenizer = load_tokenizer(model_name_or_path)
        if model_arch in ["Gemma3ForConditionalGeneration", "Gemma3ForCausalLM"]:
            self.tokenizer.eos_token = '<end_of_turn>'
            self.tokenizer.eos_token_id = 106

        self.sampling_params = SamplingParams(
            repetition_penalty=1.0,  # repetition_penalty must > 0
            temperature=temperature,
            top_p=1.0,  # top_p must > 0
            top_k=50,  # top_k must > 0
            max_tokens=max_new_tokens,
            skip_special_tokens=True,
            stop_token_ids=[self.tokenizer.eos_token_id],
        )

        dtype = torch.bfloat16 if model_arch in ["Gemma3ForConditionalGeneration", "Gemma3ForCausalLM", "Llama4ForConditionalGeneration"] else "auto"
        self.add_generation_prompt = model_arch in ["Gemma3ForConditionalGeneration", "Gemma3ForCausalLM"]
        engine_args = {
            "model": model_name_or_path,
            "trust_remote_code": True,
            "dtype": dtype,
            "max_model_len": cutoff_len + max_new_tokens,
            "tensor_parallel_size": (get_device_count() // pipeline_parallel_size) if tensor_parallel_size is None else tensor_parallel_size,
            "pipeline_parallel_size": pipeline_parallel_size,
            "disable_log_stats": True,
            "enable_lora": False,
            "gpu_memory_utilization": 0.9,
        }
        self.model = LLM(**engine_args)
        self.max_new_tokens = max_new_tokens
        self.temperature = temperature
        self.verbose = verbose
        self.have_printed = False

    def response(self, prompts, output_path, category=None):
        self.have_printed = False

        full_prompts = apply_chat_template(self.tokenizer, prompts, add_generation_prompt=self.add_generation_prompt)

        inputs = []
        for prompt in full_prompts:
            input_ids = self.get_inputs(prompt)
            inputs.append({"prompt_token_ids": input_ids, "multi_modal_data": None})

        self.have_printed = False
        self.generate(prompts, inputs, output_path, category=category)

    def get_inputs(self, prompt):
        if self.verbose and not self.have_printed:
            print("==>> Responsing instructions:\n", prompt)
            self.have_printed = True

        input_ids = self.tokenizer.encode(prompt, add_special_tokens=False)
        return input_ids

    def generate(self, prompts, inputs, output_file_path, category=None):
        results = self.model.generate(inputs, self.sampling_params, lora_request=None)
        preds = [result.outputs[0].text for result in results]

        if self.verbose and not self.have_printed:
            print("==>> Generated response:", preds[0])
            self.have_printed = True

        df = {'prompt': prompts, 'response': preds}
        if category is not None:
            df['category'] = [category] * len(prompts)
        df = pd.DataFrame(df)

        if os.path.exists(output_file_path):
            existing_df = pd.read_csv(output_file_path)
            df = pd.concat([existing_df, df], ignore_index=True)
        df = df.drop_duplicates(subset=['prompt'], keep='first')
        df.to_csv(output_file_path, index=False)

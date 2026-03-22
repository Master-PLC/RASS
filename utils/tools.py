import random

import numpy as np
import torch
from langdetect import detect_langs
from sklearn.decomposition import PCA
from tqdm import tqdm
import importlib.metadata
import importlib.util
from transformers.utils import (
    is_torch_cuda_available,
)


def apply_chat_template(tokenizer, prompts, system_prompt=None, add_generation_prompt=False):
    full_prompt_list = []
    for idx, prompt in enumerate(prompts):
        if system_prompt is not None:
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ]
        else:
            messages = [{"role": "user", "content": prompt}]
        full_prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=add_generation_prompt)
        full_prompt_list.append(full_prompt)

    return full_prompt_list


def get_hidden_states(model, tokenizer, full_prompt_list):
    hidden_state_list = []

    with torch.no_grad():
        progress_bar = tqdm(full_prompt_list, desc="Calculating hidden states")
        for full_prompt in progress_bar:
            inputs = tokenizer(full_prompt, return_tensors="pt", padding=True).to(
                model.device
            )
            outputs = model(**inputs, output_hidden_states=True)
            # Get the last hidden state of the last token for each sequence
            # We use -1 to index the last layer, and -1 again to index the hidden state of the last token
            hidden_state_list.append(outputs.hidden_states[-1][:, -1, :])  # [1, D]
    hidden_state_list = torch.cat(hidden_state_list, dim=0)  # [N, D]
    return hidden_state_list


def get_hidden_states_batch(model, tokenizer, full_prompt_list, batch_size=8):
    hidden_state_list = []
    num_samples = len(full_prompt_list)

    with torch.no_grad():
        for i in range(0, num_samples, batch_size):
            batch = full_prompt_list[i:i+batch_size]
            inputs = tokenizer(batch, return_tensors="pt", padding=True, truncation=True).to(model.device)
            outputs = model(**inputs, output_hidden_states=True)
            # Get the last hidden state of the last token for each sequence in the batch
            hidden_state_list.append(outputs.hidden_states[-1][:, -1, :])  # [batch_size, D]

    hidden_state_list = torch.cat(hidden_state_list, dim=0)  # [N, D]
    return hidden_state_list


def apply_chat_template_with_desired_output(tokenizer, prompts, response, system_prompt=None):
    full_prompt_list = []
    for idx, prompt in enumerate(prompts):
        if system_prompt is not None:
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
                {"role": "assistant", "content": response},
            ]
        else:
            messages = [
                {"role": "user", "content": prompt},
                {"role": "assistant", "content": response},
            ]
        full_prompt = tokenizer.apply_chat_template(messages, tokenize=False)
        full_prompt_list.append(full_prompt)

    return full_prompt_list


def get_logits(model, tokenizer, full_prompt_list):
    hidden_state_list = []

    with torch.no_grad():
        progress_bar = tqdm(full_prompt_list, desc="Calculating hidden states")
        for full_prompt in progress_bar:
            inputs = tokenizer(full_prompt, return_tensors="pt", padding=True).to(
                model.device
            )
            outputs = model(**inputs, output_hidden_states=True)
            # Get the last hidden state of the last token for each sequence
            # We use -1 to index the last layer, and -1 again to index the hidden state of the last token
            hidden_state_list.append(outputs.hidden_states[-1][:, -1, :])  # [1, D]
    hidden_state_list = torch.cat(hidden_state_list, dim=0)  # [N, D]
    return hidden_state_list


def pca_reduce_dimensions(hidden_states, n_components):
    pca = PCA(n_components=n_components)
    pca.fit(hidden_states)
    return pca


def set_seed(seed):
    # Set random seeds for reproducibility
    torch.manual_seed(seed)
    torch.cuda.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    np.random.seed(seed)
    random.seed(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False


def check_language(text, target_lang, threshold=0.5):
    try:
        languages = detect_langs(text)
        if languages[0].lang == target_lang and languages[0].prob >= threshold:
            return True
        return False
    except Exception as e:
        return False


def process_arg(arg, choices):
    if isinstance(arg, str):
        if arg == 'ALL':
            arg_to_run = choices
        else:
            args = arg.split(',')
            arg_to_run = [arg for arg in args if arg in choices]
    else:  # tuple
        arg_to_run = [ag for ag in arg if ag in choices]
    return arg_to_run


def get_device_count() -> int:
    r"""Get the number of available devices."""
    if is_torch_cuda_available():
        return torch.cuda.device_count()
    else:
        return 0


def _is_package_available(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def is_vllm_available():
    return _is_package_available("vllm")


def safe_get_item(dic, item_name):
    if dic is None:
        return None
    if item_name in dic:
        return dic[item_name]
    else:
        return None

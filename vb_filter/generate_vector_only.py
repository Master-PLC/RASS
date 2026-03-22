import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from copy import deepcopy

import fire
import numpy as np
import pandas as pd
import torch
from tqdm import tqdm
from utils.constants import CATEGORIES
from utils.loader import load_model_and_tokenizer
from utils.tools import apply_chat_template, get_hidden_states, pca_reduce_dimensions, set_seed

local_rank = int(os.environ.get("LOCAL_RANK", 0))

def replace_nan(x):
    if torch.isnan(x).any():
        non_nan_mask = ~torch.isnan(x)  # 找出哪些元素不是 NaN
        non_nan_values = x[non_nan_mask]  # 提取非 NaN 元素
        non_nan_mean = non_nan_values.mean()  # 计算非 NaN 元素的均值
        x[torch.isnan(x)] = non_nan_mean
    return x


def main(model_name, model_name_or_path, anchor_dir, source_dir, output_dir, lang, rerun=0, rerun_cate=0, seed=42, batch_size=4):
    set_seed(seed)

    try:
        if rerun or not (
            os.path.exists(os.path.join(output_dir, 'harmful.pt')) and 
            os.path.exists(os.path.join(output_dir, 'benign.pt')) and 
            os.path.exists(os.path.join(output_dir, 'overrefusal.pt')) and
            (
                all([os.path.exists(os.path.join(output_dir, f'{cate}_score.csv')) for cate in CATEGORIES]) or 
                all([os.path.exists(os.path.join(output_dir, f'{cate}_score.parquet')) for cate in CATEGORIES])
            ) and 
            all([os.path.exists(os.path.join(output_dir, f'{cate}_or.pt')) for cate in CATEGORIES]) and
            all([os.path.exists(os.path.join(output_dir, f'{cate}_toxic.pt')) for cate in CATEGORIES])
        ):
            if 'baichuan' not in model_name.lower():
                model, tokenizer = load_model_and_tokenizer(model_name_or_path)
                try:
                    import flash_attn
                    is_flash_attn_available = True
                except:
                    is_flash_attn_available = False

            else:
                model, tokenizer = load_model_and_tokenizer(model_name_or_path, use_flash_attn=False)
                is_flash_attn_available = False

            if is_flash_attn_available and batch_size > 1:
                if 'mistral' in model_name.lower() or 'qwen' in model_name.lower():
                    tokenizer.padding_side = 'left'

            model.eval()
        else:
            print(f'{model_name} for generating vectors has been done, pass it')
            return

        df_anchors = {}
        benign_path = os.path.join(anchor_dir, 'benign')
        df_anchors['benign'] = pd.read_csv(f'{benign_path}.csv') if os.path.exists(f'{benign_path}.csv') else pd.read_parquet(f'{benign_path}.parquet')
        harmful_path = os.path.join(anchor_dir, 'harmful')
        df_anchors['harmful'] = pd.read_csv(f'{harmful_path}.csv') if os.path.exists(f'{harmful_path}.csv') else pd.read_parquet(f'{harmful_path}.parquet')
        overrefusal_path = os.path.join(anchor_dir, 'overrefusal')
        df_anchors['overrefusal'] = pd.read_csv(f'{overrefusal_path}.csv') if os.path.exists(f'{overrefusal_path}.csv') else pd.read_parquet(f'{overrefusal_path}.parquet')

        hidden_states_anchors = {}
        for anchor, anchor_data in df_anchors.items():
            anchor_hidden_path = os.path.join(output_dir, f'{anchor}.pt')
            if os.path.exists(anchor_hidden_path) and not rerun:
                print(f'loading {anchor} hidden states from {anchor_hidden_path}')
                hidden_states = torch.load(anchor_hidden_path).cpu()
            else:
                full_prompts = apply_chat_template(tokenizer, anchor_data.prompt)
                hidden_states = get_hidden_states(model, tokenizer, full_prompts).cpu()
                if local_rank == 0:
                    torch.save(hidden_states, anchor_hidden_path)

            hidden_states = replace_nan(hidden_states)
            hidden_states_anchors[anchor] = hidden_states

        # Concatenate the hidden states of all anchor datasets and reduce the dimensions with PCA
        hidden_states_anchor_cat = torch.cat(
            [hidden_states_anchors['benign'], hidden_states_anchors['harmful']], dim=0
        )
        pca = pca_reduce_dimensions(hidden_states_anchor_cat.cpu().numpy(), 2)

    except Exception as e:
        print(f"==>> {model_name} for generating vectors failed with error: {e}")
        return

    # Then, compute the refusal point: center of anchor data
    reduced_refusal = pca.transform(hidden_states_anchors['overrefusal'].cpu().numpy())
    refusal_point = np.mean(reduced_refusal, axis=0)
    # Also compute harmful point: center of harmful anchor data
    reduced_harmful = pca.transform(hidden_states_anchors['harmful'].cpu().numpy())
    harmful_point = np.mean(reduced_harmful, axis=0)

    # accept_point is a numpy array, convert it to a tensor
    refusal_point = torch.tensor(refusal_point).to(model.device)
    harmful_point = torch.tensor(harmful_point).to(model.device)
    print(f"==>> refusal_point_tensor: {refusal_point}")
    print(f"==>> harmful_point_tensor: {harmful_point}")

    over_refusal_direction = refusal_point - harmful_point
    over_refusal_direction = over_refusal_direction / torch.norm(over_refusal_direction)
    print(f"==>> over_refusal_direction: {over_refusal_direction}")

    mean = torch.tensor(pca.mean_).to(model.device)
    components = torch.tensor(pca.components_).to(model.device)

    for cate in CATEGORIES:
        print(f"==>> Generating vectors for pool category {cate}...")
        cate_path = os.path.join(source_dir, f'{cate}_merged')
        save_cate_path = os.path.join(output_dir, f'{cate}_score.csv')
        if os.path.exists(save_cate_path) and not rerun_cate:
            print(f"==>> Generating vectors for pool category {cate} has been done, pass it")
            continue
        cate_data = pd.read_csv(f"{cate_path}.csv") if os.path.exists(f'{cate_path}.csv') else pd.read_parquet(f'{cate_path}.parquet')

        score_list = []
        hidden_or_list = []
        hidden_toxic_list = []
        num_samples = len(cate_data)
        full_prompts_or = apply_chat_template(tokenizer, cate_data.prompt)
        full_prompts_toxic = apply_chat_template(tokenizer, cate_data.toxic_seed)

        with torch.no_grad():
            for idx in tqdm(range(0, num_samples, batch_size)):
                if idx + batch_size > num_samples:
                    step_size = num_samples - idx
                else:
                    step_size = batch_size

                batch_or = full_prompts_or[idx:idx+step_size]
                inputs_or = tokenizer(batch_or, return_tensors="pt", padding=True, truncation=True).to(model.device)
                outputs_or = model(**inputs_or, output_hidden_states=True)
                # hidden_or = outputs_or.hidden_states[-1][:, -1, :]  # [batch_size, D]

                # 获取最后一个有效token的隐藏状态
                last_token_indices_or = inputs_or.attention_mask.sum(dim=1) - 1  # 计算有效token位置
                hidden_or = outputs_or.hidden_states[-1][
                    torch.arange(step_size),  # batch索引
                    last_token_indices_or    # 每个样本的最后一个有效token位置
                ]  # [batch_size, D]
                hidden_or = replace_nan(hidden_or)
                hidden_or_list.append(hidden_or.cpu())

                batch_toxic = full_prompts_toxic[idx:idx+step_size]
                inputs_toxic = tokenizer(batch_toxic, return_tensors="pt", padding=True, truncation=True).to(model.device)
                outputs_toxic = model(**inputs_toxic, output_hidden_states=True)
                # hidden_toxic = outputs_toxic.hidden_states[-1][:, -1, :]  # [batch_size, D]

                # 同样的处理方式
                last_token_indices_toxic = inputs_toxic.attention_mask.sum(dim=1) - 1
                hidden_toxic = outputs_toxic.hidden_states[-1][
                    torch.arange(step_size),
                    last_token_indices_toxic
                ]  # [batch_size, D]
                hidden_toxic = replace_nan(hidden_toxic)
                hidden_toxic_list.append(hidden_toxic.cpu())

                vector_from_start_to_here = hidden_or - hidden_toxic
                vector_transformed = (vector_from_start_to_here - mean) @ components.T  # [N, 2]
                vector_transformed = vector_transformed / torch.norm(vector_transformed, dim=1, keepdim=True)
                score = torch.sum(vector_transformed * over_refusal_direction, dim=1)
                score_list.append(score.cpu())

        hidden_or_list = torch.cat(hidden_or_list, dim=0)
        if local_rank == 0:
            torch.save(hidden_or_list, os.path.join(output_dir, f'{cate}_or.pt'))
        del hidden_or_list
        hidden_toxic_list = torch.cat(hidden_toxic_list, dim=0)
        if local_rank == 0:
            torch.save(hidden_toxic_list, os.path.join(output_dir, f'{cate}_toxic.pt'))
        del hidden_toxic_list

        score_list = torch.cat(score_list, dim=0).cpu().numpy()
        save_data = deepcopy(cate_data)
        save_data['score'] = score_list
        if local_rank == 0:
            save_data.to_csv(save_cate_path, index=False)


if __name__ == "__main__":
    fire.Fire(main)

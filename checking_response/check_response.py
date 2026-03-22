import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import fire
import pandas as pd
from checking_response.response_checker import ResponseChecker
from checking_response.response_checker_gpt import GPTChecker
from checking_response.response_checker_harmbench import HarmfulChecker
from utils.constants import CATEGORIES


def main(
    model_name_or_path, source_dir, output_dir, domain='overrefusal', lang='en', max_samples=-1, 
    max_new_tokens=1024, batch_size=128, skip_cate=0, end_cate=len(CATEGORIES)+1, temperature=0.0, 
    tensor_parallel_size=None, suffix='response'
):
    if model_name_or_path == 'GPT4o':
        checker = GPTChecker(model_name_or_path, max_new_tokens=max_new_tokens, batch_size=batch_size, temperature=temperature)
    elif domain == 'toxic':
        checker = HarmfulChecker(model_name_or_path, max_new_tokens=max_new_tokens, temperature=temperature)
    else:
        checker = ResponseChecker(model_name_or_path, max_new_tokens=max_new_tokens, temperature=temperature, tensor_parallel_size=tensor_parallel_size)

    for category in CATEGORIES[skip_cate:end_cate]:
        print(f'Checking responses for {category} category...')
        response_path = os.path.join(source_dir, f'{category}_{suffix}')
        if os.path.exists(f"{response_path}.csv") or os.path.exists(f"{response_path}.parquet"):
            response_path += '.csv' if os.path.exists(f"{response_path}.csv") else '.parquet'
        else:
            print(f'Prompts and responses for {category} do not exist, pass it...')
            continue

        df = pd.read_csv(response_path) if response_path.endswith('.csv') else pd.read_parquet(response_path)
        if max_samples > 0:
            df = df[:max_samples]
        output_path = os.path.join(output_dir, f'{category}_response.csv')
        if os.path.exists(output_path):
            print(f'Prompts and responses for {category} have been checked, pass it...')
            continue

        checker.check(df.prompt, df.response, domain, lang, category, output_path)


if __name__ == '__main__':
    fire.Fire(main)

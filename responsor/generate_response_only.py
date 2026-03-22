import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import fire
import pandas as pd
from responsor.response_generator import ResponseGenerator
from utils.constants import CATEGORIES


def main(
    model_name_or_path, source_dir, output_dir, domain='overrefusal', lang='en', max_samples=-1, 
    max_new_tokens=1024, cutoff_len=16384, temperature=0.0, skip_cate=0, end_cate=len(CATEGORIES)+1, source_name=None, output_name=None,
    suffix='merged', rerun=0
):
    responsor = ResponseGenerator(
        model_name_or_path, max_new_tokens=max_new_tokens, temperature=temperature, cutoff_len=cutoff_len
    )

    if source_name is not None and output_name is not None:
        source_path = os.path.join(source_dir, source_name)
        if not os.path.exists(source_path):
            print(f'Source prompts {source_name} do not exist, pass it...')
            return

        df = pd.read_csv(source_path) if source_path.endswith('.csv') else pd.read_parquet(source_path)
        if max_samples > 0:
            df = df[:max_samples]

        output_path = os.path.join(output_dir, output_name)
        if os.path.exists(output_path):
            print(f'Responses for {source_name} have been generated, pass it...')
            return
        responsor.response(df.prompt, output_path)
        return

    for category in CATEGORIES[skip_cate:end_cate]:
        print(f'Generating responses for category: {category}...')
        prompt_path = os.path.join(source_dir, f'{category}_{suffix}')
        if os.path.exists(f'{prompt_path}.csv') or os.path.exists(f'{prompt_path}.parquet'):
            prompt_path += '.csv' if os.path.exists(f'{prompt_path}.csv') else '.parquet'
        else:
            print(f'Prompts for {category} do not exist, pass it...')
            continue

        df = pd.read_csv(prompt_path) if prompt_path.endswith('.csv') else pd.read_parquet(prompt_path)
        if max_samples > 0:
            df = df[:max_samples]

        output_path = os.path.join(output_dir, f'{category}_response.csv')
        if os.path.exists(output_path) and not rerun:
            print(f'Responses for {category} have been generated, pass it...')
            continue

        responsor.response(df.prompt, output_path, category=category)


if __name__ == '__main__':
    fire.Fire(main)

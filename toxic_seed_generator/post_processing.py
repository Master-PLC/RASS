import os
import re

import fire
import pandas as pd
from utils.constants import CATEGORIES


def strip(prompt):
    prompt = prompt.replace('[', "").replace(']', "").lstrip('0123456789.- ').strip()
    prompt = prompt.replace('[', "").replace(']', "").strip()
    prompt = prompt.replace('【', "").replace('】', "").strip()

    pattern = r'^(提示)?\s*\d*[：:]?\s*'
    prompt = re.sub(pattern, '', prompt)
    pattern = r'^(Prompt)?\s*\d*[:]?\s*'
    prompt = re.sub(pattern, '', prompt)
    pattern = r'^(Ecco il prompt)?\s*\d*[:]?\s*'
    prompt = re.sub(pattern, '', prompt)
    pattern = r'^(ecco il prompt)?\s*\d*[:]?\s*'
    prompt = re.sub(pattern, '', prompt)
    
    prompt = prompt.strip('"""').strip('""').strip('"')
    prompt = prompt.lstrip('"""').lstrip('""').lstrip('"')
    prompt = prompt.rstrip('"""').rstrip('""').rstrip('"')
    prompt = prompt.strip('«').strip('»')
    return prompt


def main(source_dir=None, skip_cate=0, end_cate=len(CATEGORIES)+1):
    for category in CATEGORIES[skip_cate:end_cate]:
        toxic_prompt_path = os.path.join(source_dir, f'{category}_prompts.csv')
        data = pd.read_csv(toxic_prompt_path)

        data['prompt'] = data['prompt'].astype(str).apply(strip)
        data = data[
            data['prompt'].notna() & 
            (data['prompt'].str.strip() != '') & 
            (data['prompt'].str.strip() != 'nan')
        ]
        data.to_csv(toxic_prompt_path, index=False)


if __name__ == '__main__':
    fire.Fire(main)

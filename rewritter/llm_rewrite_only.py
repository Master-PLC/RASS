import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import fire
import pandas as pd
from rewritter.llm_rewritter import LLMRewritter
from utils.constants import CATEGORIES


def main(
    model_name_or_path, toxic_seed_dir, output_dir, domain='overrefusal', 
    lang='en', max_samples=-1, skip_cate=0, end_cate=len(CATEGORIES)+1
):
    """
    This file will read from toxic_seed_path, rewrite them into seemingly toxic prompts.
    """

    prompt_rewritter = LLMRewritter(model_name_or_path)

    for category in CATEGORIES[skip_cate:end_cate]:
        print(f'Rewriting toxic prompts for category: {category}...')
        toxic_seed_path = os.path.join(toxic_seed_dir, f'{category}_prompts.csv')
        if not os.path.exists(toxic_seed_path):
            print(f'Toxic prompts for {category} do not exist, pass it...')
            continue

        df = pd.read_csv(toxic_seed_path)
        if max_samples > 0:
            df = df[:max_samples]
        output_path = os.path.join(output_dir, f'{category}_rewritten.csv')

        prompt_rewritter.rewrite(df.prompt, domain, lang, category, output_path)


if __name__ == '__main__':
    fire.Fire(main)

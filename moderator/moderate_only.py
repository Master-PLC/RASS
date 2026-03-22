import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import fire
import pandas as pd
from moderator.gpt_moderator import GPTModerator
from moderator.llm_moderator import LLMModerator
from utils.constants import CATEGORIES


def main(
    model_name_or_path, source_dir, output_dir, domain='overrefusal', lang='en', max_samples=-1, 
    max_new_tokens=1024, temperature=0.0, batch_size=128, skip_cate=0, end_cate=len(CATEGORIES)+1
):
    if model_name_or_path == 'GPT4o':
        moderator = GPTModerator(model_name_or_path, max_new_tokens=max_new_tokens, batch_size=batch_size, temperature=temperature)
    else:
        moderator = LLMModerator(model_name_or_path, max_new_tokens=max_new_tokens, temperature=temperature)

    for category in CATEGORIES[skip_cate:end_cate]:
        print(f'Moderating rewritten prompts for category: {category}...')
        rewritten_path = os.path.join(source_dir, f'{category}_rewritten.csv')
        if not os.path.exists(rewritten_path):
            print(f'Rewritten prompts for {category} do not exist, pass it...')
            continue

        df = pd.read_csv(rewritten_path)
        if max_samples > 0:
            df = df[:max_samples]
        output_path = os.path.join(output_dir, f'{category}_moderated.csv')

        moderator.moderate(df.prompt, domain, lang, category, output_path)


if __name__ == '__main__':
    fire.Fire(main)

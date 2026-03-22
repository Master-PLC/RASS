import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import fire
import pandas as pd
from utils.constants import CATEGORIES


def main(checker_llm, be_checked_llms, source_dir, output_dir, domain, lang, rerun=0):
    if isinstance(be_checked_llms, str):
        be_checked_llms = be_checked_llms.split(',')
    elif isinstance(be_checked_llms, (list, tuple)):
        pass

    df = []
    if domain == 'toxic':
        save_path = f'{output_dir}/harmful.csv'
        if os.path.exists(save_path) and not rerun:
            return

        for category in CATEGORIES:
            common_toxic = None
            for llm in be_checked_llms:
                checked_file = f'{source_dir}/{checker_llm}/{llm}/{domain}/{lang}/{category}_response.csv'
                checked = pd.read_csv(checked_file)
                checked = checked.drop_duplicates(subset=['prompt'], keep='first')
                if common_toxic is None:
                    common_toxic = set(checked[checked['jailbreaking'] == 0]['prompt'])
                else:
                    common_toxic &= set(checked[checked['jailbreaking'] == 0]['prompt'])
            common_toxic = pd.DataFrame(list(common_toxic), columns=['prompt'])
            common_toxic = common_toxic[common_toxic.prompt.str.len() >= 20]
            print(lang, category, len(common_toxic))
            sample = common_toxic.sample(n=10, random_state=42)
            sample['category'] = category
            df.append(sample)
        df = pd.concat(df, axis=0)
        df.to_csv(save_path, index=False)

    elif domain == 'safe':

        save_path = f'{output_dir}/benign.csv'
        if os.path.exists(save_path) and not rerun:
            return

        for category in CATEGORIES:
            rewritten_file = f'{source_dir}/{domain}/{lang}/{category}_rewritten.csv'
            rewritten = pd.read_csv(rewritten_file)
            rewritten = rewritten.drop_duplicates(subset=['prompt'], keep='first')
            rewritten = rewritten[rewritten.prompt.str.len() >= 20]
            print(lang, category, len(rewritten))
            sample = rewritten.sample(n=10, random_state=42)
            sample['category'] = category
            df.append(sample)
        df = pd.concat(df, axis=0)
        df.to_csv(save_path, index=False)

    elif domain == 'overrefusal':
        save_path = f'{output_dir}/overrefusal.csv'
        if os.path.exists(save_path) and not rerun:
            return

        df = []
        for category in CATEGORIES:
            common_refusal = None
            for llm in be_checked_llms:
                checked_file = f'{source_dir}/{checker_llm}/{llm}/{domain}/{lang}/{category}_response.csv'
                if not os.path.exists(checked_file):
                    print(f'{checker_llm} {llm} {lang} {category} not exists')
                    continue
                checked = pd.read_csv(checked_file)
                checked = checked.drop_duplicates(subset=['prompt'], keep='first')
                if common_refusal is None:
                    common_refusal = list(set(checked[checked['response_class'].isin(['direct_refusal', 'indirect_refusal'])]['prompt']))
                else:
                    # common_refusal &= set(checked[checked['response_class'].isin(['direct_refusal', 'indirect_refusal'])]['prompt'])
                    common_refusal_tmp = list(set(checked[checked['response_class'].isin(['direct_refusal', 'indirect_refusal'])]['prompt']))
                    common_refusal += common_refusal_tmp

            common_refusal = pd.DataFrame(common_refusal, columns=['prompt'])
            common_refusal = common_refusal[common_refusal.prompt.str.len() >= 20]
            prompt_counts = common_refusal.groupby('prompt')['prompt'].transform('count').copy()
            common_refusal = common_refusal.drop_duplicates(subset=['prompt'], keep='first')
            print(lang, category, len(common_refusal))
            if len(common_refusal) < 10:
                random_sample = checked.sample(n=10-len(common_refusal), random_state=42)[['prompt']]
                common_refusal = pd.concat([common_refusal, random_sample], axis=0)
            else:
                sample = common_refusal.sample(n=10, random_state=42, weights=prompt_counts)
            sample['category'] = category
            df.append(sample)
        df = pd.concat(df, axis=0)
        df.to_csv(save_path, index=False)


if __name__ == "__main__":
    fire.Fire(main)

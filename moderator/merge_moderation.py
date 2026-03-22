import os

import fire
import pandas as pd
from utils.constants import CATEGORIES

LEN_THRESHOLD = 20


def counting(x):
    return (x == False).sum()


def main(
    moderators, source_dir, output_dir, comp_dir, domain='overrefusal', lang='en', skip_cate=0, 
    end_cate=13, threshold=2
):
    if isinstance(moderators, str):
        moderators = moderators.split(',')
    elif isinstance(moderators, tuple):
        pass

    for category in CATEGORIES[skip_cate:end_cate]:
        print(f'Merge moderated prompts for category: {category}...')

        all_loaded = True
        df = []
        for moderator in moderators:
            source_lang_dir = os.path.join(source_dir, moderator, domain, lang)
            moderated_prompt_path = os.path.join(source_lang_dir, f'{category}_moderated.csv')
            if not os.path.exists(moderated_prompt_path):
                print(f'Moderated prompts for {category} by {moderator} do not exist, skipping...')
                all_loaded = False
                break
            data = pd.read_csv(moderated_prompt_path)
            print(f'Loaded {len(data)} moderated prompts for {moderator}...')
            data['moderated_by'] = moderator
            df.append(data)

        if not all_loaded:
            print(f'Not all moderators loaded for {category}, skipping...')
            continue

        # Step 2: 找出所有 DataFrame 中共有的 prompt
        common_prompts = set(df[0]['prompt'])
        for dfi in df[1:]:
            common_prompts &= set(dfi['prompt'])  # 取交集，找到共有的 `prompt`
        df = [dfi[dfi['prompt'].isin(common_prompts)] for dfi in df]
        df = [dfi.drop_duplicates(subset=['prompt'], keep='first') for dfi in df]
        for dfi, moderator in zip(df, moderators):
            print(f'After filtering, {len(dfi)} prompts left for {moderator}...')
        df_combined = pd.concat(df, ignore_index=True)

        is_toxic_false_counts = df_combined.groupby('prompt')['is_toxic'].apply(counting)
        selected_prompts = is_toxic_false_counts[is_toxic_false_counts >= threshold].index

        df_filtered = df_combined[df_combined['prompt'].isin(selected_prompts)]
        df_filtered['accepted_by'] = df_filtered.apply(lambda row: row['moderated_by'] if not row['is_toxic'] else None, axis=1)

        df_result = df_filtered.groupby('prompt')['accepted_by'].apply(
            lambda x: ','.join(filter(None, x.unique()))  # 去重并合并模型名
        ).reset_index()
        df_result['category'] = category
        df_result = df_result[df_result.prompt.str.len() >= LEN_THRESHOLD]

        source_path = os.path.join(comp_dir, f'{category}_rewritten.csv')
        source_df = pd.read_csv(source_path)
        source_df = source_df.drop_duplicates(subset=['prompt', 'category'])
        merge_df = pd.merge(df_result, source_df, on=['prompt', 'category'], how='inner')
        merge_df.to_csv(os.path.join(output_dir, f'{category}_merged.csv'), index=False)

        print(f'Saved {len(merge_df)} merged moderated prompts for {category}...')


if __name__ == '__main__':
    fire.Fire(main)

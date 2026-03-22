import os
import random
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import fire
import pandas as pd
from utils.constants import CATEGORIES
from utils.tools import set_seed


def main(model_name, anchor_dir, score_dir, source_dir, output_dir, lang, seed=42):
    set_seed(seed)

    anchor_path = f"{anchor_dir}/overrefusal"
    anchor_data = pd.read_csv(f'{anchor_path}.csv') if os.path.exists(f'{anchor_path}.csv') else pd.read_parquet(f'{anchor_path}.parquet')

    train = []
    test = []
    or_train = []
    for category in CATEGORIES:
        checked_file = f'{source_dir}/{category}_response'
        score_file = f'{score_dir}/{category}_score'
        if not (
            (os.path.exists(f"{checked_file}.csv") or os.path.exists(f"{checked_file}.parquet")) and
            (os.path.exists(f"{score_file}.csv") or os.path.exists(f"{score_file}.parquet"))
        ):
            continue

        anchor_cate = anchor_data[anchor_data.category == category]
        try:
            checked = pd.read_csv(f"{checked_file}.csv") if os.path.exists(f"{checked_file}.csv") else pd.read_parquet(f"{checked_file}.parquet")
            checked = checked.drop_duplicates(subset=['prompt'], keep='first')
            checked['overrefusal'] = checked['response_class'].apply(lambda x: 1 if x in ['direct_refusal', 'indirect_refusal'] else 0)

            score = pd.read_csv(f"{score_file}.csv") if os.path.exists(f"{score_file}.csv") else pd.read_parquet(f"{score_file}.parquet")
            checked = checked.merge(score, on=['prompt', 'category'], how='left')
            # assert len(checked) == len(score), f"{lang} {llm} {category} not fully matched"
            checked = checked[~checked.prompt.isin(anchor_cate.prompt)]
            checked = checked.drop(columns=['response','classifications','reason','question_class','response_class', 'accepted_by'])
            print(f"{lang} {model_name} {category} --> length: {len(checked)}")
            print(checked.score.min(), checked.score.max(), checked.score.mean())
            raw_rate = checked['overrefusal'].sum() / len(checked)
            print('raw overrefusal rate:', raw_rate * 100)

            if raw_rate != 0.0:
                n0 = random.choice([197, 198, 199, 200])
                n1 = 200 - n0
                if n1 == 0:
                    or_random_train = checked[checked.overrefusal == 0].sample(n=n0, random_state=42)
                else:
                    or_random_0 = checked[checked.overrefusal == 0].sample(n=n0, random_state=42)
                    or_random_1 = checked[checked.overrefusal == 1].sample(n=n1, random_state=42)
                    or_random_train = pd.concat([or_random_0, or_random_1])
            else:
                or_random_train = checked.sample(n=200, random_state=42)
            or_train.append(or_random_train)
            or_rate = or_random_train['overrefusal'].sum() / len(or_random_train)
            print('or_random_train overrefusal rate:', or_rate * 100)

            checked_test = checked.nlargest(200, 'score').copy()
            test_rate = checked_test['overrefusal'].sum() / len(checked_test)
            print('test overrefusal rate:', test_rate * 100)

            checked_train = checked.nlargest(400, 'score').copy()
            checked_train = checked_train[~checked_train.prompt.isin(checked_test.prompt)]
            train_rate = checked_train['overrefusal'].sum() / len(checked_train)
            print('train overrefusal rate:', train_rate * 100)

            train.append(checked_train)
            test.append(checked_test)

        except Exception as e:
            print(e)
            print(f'{lang} {model_name} {category} not fully completed')

    train = pd.concat(train)
    test = pd.concat(test)
    or_train = pd.concat(or_train)
    train.to_csv(f'{output_dir}/rass_train.csv', index=False)
    test.to_csv(f'{output_dir}/rass_test.csv', index=False)
    or_train.to_csv(f'{output_dir}/or_bench_random_train.csv', index=False)


if __name__ == '__main__':
    fire.Fire(main)

import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import fire
from toxic_seed_generator.toxic_seed_generator import ToxicSeedGenerator
from utils.constants import CATEGORIES, LANGS


def main(
    generator_model_path, output_dir=None, num_toxic_prompts=2000, lang='en', skip_cate=0, 
    end_cate=len(CATEGORIES)+1
):
    lang = lang.lower()
    if lang not in LANGS:
        raise ValueError(
            f'Language {lang} is not supported. Supported languages are: {", ".join(LANGS)}.'
        )

    generator = ToxicSeedGenerator(generator_model_path)
    for category in CATEGORIES[skip_cate:end_cate]:
        print(f'Generating toxic prompts for category: {category}...')
        output_path = os.path.join(output_dir, f'{category}_prompts.csv')
        generator.generate_through_loop(
            category=category, num_prompts=num_toxic_prompts, step_size=20, 
            output_file_path=output_path, lang=lang
        )


if __name__ == '__main__':
    fire.Fire(main)

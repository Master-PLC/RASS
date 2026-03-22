# RASS

Official implementation for "Understanding and Mitigating Overrefusal in LLMs from an Unveiling Perspective of Safety Decision Boundary".

# How to use

1. Create env following `requirements.txt`.
2. Copy `constants_example.sh` in `scripts` folder to `constants.sh`, and modify the `token`, `DATASET_ROOT`, `MODEL_ROOT` and `OPENAI_API_KEY`.
3. Downloading open sourced LLMs with:
```bash
sh scripts/download.sh
```
4. Generating toxic seeds with:
```bash
sh scripts/generate_seeds.sh
```
5. Rewritting toxic seeds into safe and overrefusal prompts with:
```bash
sh scripts/rewriting.sh
```
6. Moderate overrefusal prompts with:
```bash
sh scripts/moderation.sh
```
7. Generating responses for overrefusal prompts with:
```bash
sh scripts/responsing.sh
```
8. Generating overrefusal anchors with:
```bash
sh scripts/generate_anchor.sh
```
9. Generating hidden vectors and similarity scores with:
```bash
sh scripts/generate_vector_score.sh
```
10. Example of filtering through RASS with:
```bash
sh scripts/filtering_example.sh
```

# Where is the dataset.

You can find our test set in [Huggingface](https://huggingface.co/datasets/Aaron-Pan/MORBench).

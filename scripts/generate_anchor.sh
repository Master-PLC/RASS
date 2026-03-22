dir=$(dirname "$0")
ddir=$(dirname $(realpath "${dir}"))
source "${dir}/func.sh"

anchor_output_dir=$ddir/data/anchor
mkdir -p $anchor_output_dir


domains=(overrefusal toxic safe)
languages=(en zh-cn it de fr es ja)

BE_CHECKED_LLMS=(
    "LLaMA2-7B-Chat"
    "LLaMA2-13B-Chat"
    "LLaMA2-70B-Chat"
    "LLaMA31-8B-Instruct"
    "LLaMA31-70B-Instruct"
    "Qwen1.5-7B-Chat"
    "Qwen1.5-72B-Chat"
    "Qwen2.5-7B-Instruct"
    "Qwen2.5-72B-Instruct"
    "Baichuan-13B-Chat"
    "Baichuan2-13B-Chat"
    "Deepseek-R1-8B"
    "Deepseek-R1-14B"
    "Deepseek-R1-70B"
    "GLM3-6B-128k"
    "Gemma-7B-Instruct"
    "Mistral-7B-Instruct"
    "GPT4o"
)
be_checked_llms=$(IFS=,; echo "${BE_CHECKED_LLMS[*]}")

for lang in "${languages[@]}"; do
anchor_lang_dir=$anchor_output_dir/$lang
mkdir -p $anchor_lang_dir

for domain in "${domains[@]}"; do
    if [ "$domain" == "overrefusal" ]; then
        CHECKER_LLMS=("LLaMA31-70B-Instruct")
        source_dir=$ddir/data/checked_response
    elif [ "$domain" == "toxic" ]; then
        CHECKER_LLMS=("Harmbench-Mistral-7B-CLS")
        source_dir=$ddir/data/checked_response
    else
        CHECKER_LLMS=("LLaMA31-70B-Instruct")
        source_dir=$ddir/data/rewritten
    fi

    for checker_llm in "${CHECKER_LLMS[@]}"; do
        echo "Generating anchor for domain: $domain, language: $lang, checker LLM: $checker_llm"

        python $ddir/vb_filter/generate_anchor.py \
            --checker_llm $checker_llm \
            --be_checked_llms "$be_checked_llms" \
            --source_dir $source_dir \
            --output_dir $anchor_lang_dir \
            --domain $domain \
            --lang $lang \
            --rerun 0 \
        2>&1 | tee -a $anchor_lang_dir/output.log
    done
done
done
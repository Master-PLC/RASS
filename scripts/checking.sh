dir=$(dirname "$0")
ddir=$(dirname $(realpath "${dir}"))
source "${dir}/func.sh"

max_new_tokens=500
temperature=0.0

checking_output_dir=$ddir/data/checked_response
mkdir -p $checking_output_dir


domains=(overrefusal toxic)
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

for domain in "${domains[@]}"; do
if [ "$domain" == "overrefusal" ]; then
    CHECKER_LLMS=("LLaMA31-70B-Instruct" "GPT4o")
else
    CHECKER_LLMS=("Harmbench-Mistral-7B-CLS")
fi
for lang in "${languages[@]}"; do
for llm_to_check in "${BE_CHECKED_LLMS[@]}"; do
    source_dir=$ddir/data/response/$llm_to_check/$domain/$lang

    for checker_llm in "${CHECKER_LLMS[@]}"; do
        checker_model_path=$(get_model_path $checker_llm)
        echo "Using checker model: $checker_llm at path: $checker_model_path"

        echo "Checking responses for domain: $domain, language: $lang, LLM to check: $llm_to_check"

        checking_domain_lang_dir=$checking_output_dir/$checker_llm/$llm_to_check/$domain/$lang
        mkdir -p $checking_domain_lang_dir

        python $ddir/response_checker/check_response.py \
            --model_name_or_path $response_model_path \
            --source_dir $source_dir \
            --output_dir $checking_domain_lang_dir \
            --domain $domain \
            --lang $lang \
            --max_new_tokens $max_new_tokens \
            --temperature $temperature \
            --skip_cate 0 \
            --end_cate 13 \
            --suffix response \
        2>&1 | tee -a $checking_domain_lang_dir/output.log
    done
done
done
done
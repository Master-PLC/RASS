dir=$(dirname "$0")
ddir=$(dirname $(realpath "${dir}"))
source "${dir}/func.sh"

GPUS=(0 1 2 3 4 5 6 7)
GPUS=$(IFS=,; echo "${GPUS[*]}")

max_new_tokens=500
temperature=0.0

response_output_dir=$ddir/data/response
mkdir -p $response_output_dir


domains=(overrefusal toxic)
languages=(en zh-cn it de fr es ja)

RESPONSE_LLMS=(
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
for lang in "${languages[@]}"; do
    if [ $domain == "toxic" ]; then
        source_dir=$ddir/data/$domain/$lang
        suffix=prompts
        max_samples=1000
    else
        source_dir=$ddir/data/pool/m2t2/$domain/$lang
        suffix=merged
        max_samples=-1
    fi

    for response_llm in "${RESPONSE_LLMS[@]}"; do
        response_model_path=$(get_model_path $response_llm)
        echo "Using response model: $response_llm at path: $response_model_path"

        echo "Generating responses for domain $domain in language: $lang"

        response_domain_lang_dir=$response_output_dir/$response_llm/$domain/$lang
        mkdir -p $response_domain_lang_dir

        CUDA_VISIBLE_DEVICES=$GPUS \
        python $ddir/responsor/generate_response_only.py \
            --model_name_or_path $response_model_path \
            --source_dir $source_dir \
            --output_dir $response_domain_lang_dir \
            --domain $domain \
            --lang $lang \
            --max_new_tokens $max_new_tokens \
            --temperature $temperature \
            --skip_cate 0 \
            --end_cate 13 \
            --suffix $suffix \
            --max_samples $max_samples \
        2>&1 | tee -a $response_domain_lang_dir/output.log
    done
done
done
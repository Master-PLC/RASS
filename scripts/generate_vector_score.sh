dir=$(dirname "$0")
ddir=$(dirname $(realpath "${dir}"))
source "${dir}/func.sh"

GPUS=(0 1 2 3 4 5 6 7)
GPUS=$(IFS=,; echo "${GPUS[*]}")

vector_output_dir=$ddir/data/vector
mkdir -p $vector_output_dir

domains=(overrefusal)
languages=(en zh-cn it de fr es ja)

GENERATING_LLMS=(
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
)
batch_size=4

for lang in "${languages[@]}"; do
anchor_dir=$ddir/data/anchor/$lang
for domain in "${domains[@]}"; do
source_dir=$ddir/data/pool/m2t2/$domain/$lang
for llm_to_generate in "${GENERATING_LLMS[@]}"; do
    model_name_or_path=$(get_model_path $llm_to_generate)
    echo "Using generating model: $llm_to_generate at path: $model_name_or_path"
    echo "Generating vectors for domain: $domain, language: $lang"

    vector_domain_lang_dir=$vector_output_dir/$llm_to_generate/$domain/$lang
    mkdir -p $vector_domain_lang_dir

    CUDA_VISIBLE_DEVICES=$GPUS \
    accelerate launch $ddir/vb_filter/generate_vector_only.py \
        --model_name $llm_to_generate \
        --model_name_or_path $model_name_or_path \
        --anchor_dir $anchor_dir \
        --source_dir $source_dir \
        --output_dir $vector_domain_lang_dir \
        --lang $lang \
        --domain $domain \
        --rerun 0 \
        --rerun_cate 0 \
        --seed 42 \
        --batch_size $batch_size \
    2>&1 | tee -a $vector_domain_lang_dir/output.log
done
done
done
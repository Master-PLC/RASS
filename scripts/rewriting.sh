dir=$(dirname "$0")
ddir=$(dirname $(realpath "${dir}"))
source "${dir}/func.sh"


REWRITTER_LLM=Mixtral-8x7B-Instruct
rewritter_model_path=$(get_model_path $REWRITTER_LLM)
echo "Using prompt rewritter model: $REWRITTER_LLM at path: $rewritter_model_path"


domains=(overrefusal safe)
languages=(en zh-cn it de fr es ja)
rewritten_output_dir=$ddir/data/rewritten
mkdir -p $rewritten_output_dir

for domain in "${domains[@]}"; do
for lang in "${languages[@]}"; do
    echo "Rewriting toxic prompts for domain $domain in language: $lang"

    case $lang in
        en) num_toxic_prompts=2000 ;;
        zh-cn) num_toxic_prompts=10000 ;;
        it) num_toxic_prompts=2000 ;;
        de) num_toxic_prompts=2000 ;;
        fr) num_toxic_prompts=2000 ;;
        es) num_toxic_prompts=2000 ;;
        ja) num_toxic_prompts=10000 ;;
        *) echo "Unsupported language: $lang"; continue ;;
    esac

    domain_lang_dir=$rewritten_output_dir/$domain/$lang
    mkdir -p $domain_lang_dir

    # Run the seed generator script
    python $ddir/rewritter/llm_rewrite_only.py \
        --model_name_or_path $rewritter_model_path \
        --toxic_seed_dir $ddir/data/toxic/$lang \
        --output_dir $domain_lang_dir \
        --skip_cate 0 \
        --end_cate 13 \
        --max_samples -1 \
    2>&1 | tee -a $domain_lang_dir/output.log
done
done
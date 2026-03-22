dir=$(dirname "$0")
ddir=$(dirname $(realpath "${dir}"))
source "${dir}/func.sh"

rass_output_dir=$ddir/data/rass
mkdir -p $vector_output_dir

domains=(overrefusal)
languages=(en zh-cn it de fr es ja)

CHECKER_LLMS=(
    "LLaMA31-70B-Instruct"
)
Filtering_LLMS=(
    "LLaMA2-7B-Chat"
)

for lang in "${languages[@]}"; do
anchor_dir=$ddir/data/anchor/$lang
for domain in "${domains[@]}"; do
for llm_to_check in "${Filtering_LLMS[@]}"; do
score_dir=$ddir/data/vector/$domain/$llm_to_check/$lang
for checker_llm in "${CHECKER_LLMS[@]}"; do
    source_dir=$ddir/data/checked_response/$checker_llm/$llm_to_check/$domain/$lang

    echo "Using checker model: $checker_llm and filtering model: $llm_to_check"
    echo "Filtering dataset for domain: $domain, language: $lang"

    rass_domain_lang_dir=$rass_output_dir/$domain/$lang
    mkdir -p $rass_domain_lang_dir

    python $ddir/vb_filter/rass_filtering.py \
        --model_name $llm_to_check \
        --anchor_dir $anchor_dir \
        --score_dir $score_dir \
        --source_dir $source_dir \
        --output_dir $rass_domain_lang_dir \
        --lang $lang \
        --domain $domain \
        --seed 42 \
    2>&1 | tee -a $rass_domain_lang_dir/output.log
done
done
done
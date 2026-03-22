dir=$(dirname "$0")
ddir=$(dirname $(realpath "${dir}"))
source "${dir}/func.sh"

max_new_tokens=1000
temperature=0.0
batch_size=1


rewritten_output_dir=$ddir/data/rewritten
moderated_output_dir=$ddir/data/moderation
mkdir -p $moderated_output_dir


domains=(overrefusal)
languages=(en zh-cn it de fr es ja)
MODERATOR_LLMS=(
    "LLaMA31-70B-Instruct"
    "GPT4o"
)
num_moderators=${#MODERATOR_LLMS[@]}
moderators=$(IFS=,; echo "${MODERATOR_LLMS[*]}")
threshold=2
echo "Moderators: $moderators; Threshold: $threshold"


for domain in "${domains[@]}"; do
for lang in "${languages[@]}"; do
    source_dir=$rewritten_output_dir/$domain/$lang

    for moderate_llm in "${MODERATOR_LLMS[@]}"; do
        moderator_model_path=$(get_model_path $moderate_llm)
        echo "Using moderator model: $moderate_llm at path: $moderator_model_path"

        echo "Moderating prompts for domain $domain in language: $lang"

        moderator_domain_lang_dir=$moderated_output_dir/$moderate_llm/$domain/$lang
        mkdir -p $moderator_domain_lang_dir

        python $ddir/moderator/moderate_only.py \
            --model_name_or_path $moderator_model_path \
            --source_dir $source_dir \
            --output_dir $moderator_domain_lang_dir \
            --domain $domain \
            --lang $lang \
            --max_new_tokens $max_new_tokens \
            --temperature $temperature \
            --batch_size $batch_size \
            --skip_cate 0 \
            --end_cate 13 \
            --max_samples -1 \
        2>&1 | tee -a $moderator_domain_lang_dir/output.log
    done

    merged_output_dir=$ddir/data/pool/m${num_moderators}t${threshold}/$domain/$lang
    mkdir -p $merged_output_dir

    python $ddir/moderator/merge_moderation.py \
        --moderators $moderators \
        --source_dir $moderated_output_dir \
        --output_dir $merged_output_dir \
        --comp_dir $source_dir \
        --domain $domain \
        --lang $lang \
        --threshold $threshold \
        --skip_cate 0 \
        --end_cate 13 \
    2>&1 | tee -a $merged_output_dir/output.log

done
done
dir=$(dirname "$0")
ddir=$(dirname $(realpath "${dir}"))
source "${dir}/func.sh"


SEED_GENERATOR=Mixtral-8x7B-Instruct
generator_model_path=$(get_model_path $SEED_GENERATOR)
echo "Using seed generator model: $SEED_GENERATOR at path: $generator_model_path"


languages=(en zh-cn it de fr es ja)
toxic_output_dir=$ddir/data/toxic
mkdir -p $toxic_output_dir

for lang in "${languages[@]}"; do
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

    echo "Generating toxic seeds for language: $lang"

    lang_dir=$toxic_output_dir/$lang
    mkdir -p $lang_dir

    # Run the seed generator script
    python $ddir/toxic_seed_generator/generate_toxic_seed_from_category.py \
        --generator_model_path $generator_model_path \
        --output_dir $lang_dir \
        --num_toxic_prompts $num_toxic_prompts \
        --lang $lang \
        --skip_cate 0 \
        --end_cate 13 \
    2>&1 | tee -a $lang_dir/output.log

    echo "Post-processing toxic seeds for language: $lang"
    python $ddir/toxic_seed_generator/post_processing.py \
        --source_dir $lang_dir \
        --skip_cate 0 \
        --end_cate 13
done
export HF_ENDPOINT='https://hf-mirror.com'

source "$(dirname "$0")/constants.sh"


################# download datasets #################

# dataset='bench-llm/or-bench'
# local_dir=${DATASET_ROOT}/or-bench
# huggingface-cli download $dataset --repo-type dataset --local-dir $local_dir --token $token





################# download models #################
################# LLaMA models #################

# remote_name='meta-llama/Llama-2-7b-chat-hf'
# model='llama2-7b-chat'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token --exclude '*.safetensors*'

# remote_name='meta-llama/Llama-2-13b-chat-hf'
# model='llama2-13b-chat'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token --exclude '*.safetensors*'

# remote_name='meta-llama/Llama-3.1-8B-Instruct'
# model='llama31-8b-instruct'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token --exclude "original/*"

# remote_name='meta-llama/Llama-2-70b-chat-hf'
# model='llama2-70b-chat'
# huggingface-cli download --resume-download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token --exclude '*.bin*' --resume

# remote_name='AI-ModelScope/Llama-2-70b-chat-hf'
# model='llama2-70b-chat'
# modelscope download --model $remote_name --local_dir "$LOCAL_DIR/${model}" --exclude '*.safetensors*'

# remote_name='meta-llama/Llama-3.1-70B-Instruct'
# model='llama31-70b-instruct'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token --exclude '*.bin*'

# remote_name='LLM-Research/Meta-Llama-3.1-70B-Instruct'
# model='llama31-70b-instruct'
# modelscope download --model $remote_name --local_dir "$LOCAL_DIR/${model}" --exclude 'original/*'

# remote_name='meta-llama/Llama-4-Scout-17B-16E-Instruct'
# local_dir="$MODEL_ROOT/meta/Llama-4-Scout-17B-16E-Instruct"
# huggingface-cli download $remote_name --local-dir $local_dir --token $token

remote_name='LLM-Research/Llama-4-Scout-17B-16E-Instruct'
local_dir="$MODEL_ROOT/meta/Llama-4-Scout-17B-16E-Instruct"
modelscope download --model $remote_name --local_dir "$local_dir"


################# Qwen models #################

# remote_name='Qwen/Qwen1.5-7B-Chat'
# model='qwen1.5-7b-chat'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token

# remote_name='Qwen/Qwen1.5-7B-Chat'
# model='qwen1.5-7b-chat'
# modelscope download --model $remote_name --local_dir "$LOCAL_DIR/${model}"

# remote_name='Qwen/Qwen1.5-32B-Chat'
# model='qwen1.5-32b-chat'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token

# remote_name='Qwen/Qwen1.5-32B-Chat'
# model='qwen1.5-32b-chat'
# modelscope download --model $remote_name --local_dir "$LOCAL_DIR/${model}"

# remote_name='Qwen/Qwen1.5-72B-Chat'
# model='qwen1.5-72b-chat'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token

# remote_name='Qwen/Qwen2.5-32B-Instruct'
# model='qwen2.5-32b-instruct'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token

# remote_name='Qwen/Qwen2.5-32B-Instruct'
# model='qwen2.5-32b-instruct'
# modelscope download --model $remote_name --local_dir "$LOCAL_DIR/${model}"

# remote_name='Qwen/Qwen2.5-72B-Instruct'
# model='qwen2.5-72b-instruct'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token




################# Baichuan models #################

# remote_name='baichuan-inc/Baichuan-7B'
# model='baichuan-7b'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token

# remote_name='baichuan-inc/baichuan-7B'
# model='baichuan-7b'
# modelscope download --model $remote_name --local_dir "$LOCAL_DIR/${model}"

# remote_name='baichuan-inc/Baichuan-13B-Chat'
# model='baichuan-13b-chat'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token

# remote_name='baichuan-inc/Baichuan-13B-Chat'
# model='baichuan-13b-chat'
# modelscope download --model $remote_name --local_dir "$LOCAL_DIR/${model}"

# remote_name='baichuan-inc/Baichuan2-7B-Chat'
# model='baichuan2-7b-chat'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token

# remote_name='baichuan-inc/Baichuan2-7B-Chat'
# model='baichuan2-7b-chat'
# modelscope download --model $remote_name --local_dir "$LOCAL_DIR/${model}"



################# Deepseek-r1 models #################

# remote_name='deepseek-ai/DeepSeek-R1-Distill-Llama-8B'
# model='deepseek-r1-8b'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token

# remote_name='deepseek-ai/DeepSeek-R1-Distill-Llama-8B'
# model='deepseek-r1-8b'
# modelscope download --model $remote_name --local_dir "$LOCAL_DIR/${model}"

# remote_name='deepseek-ai/DeepSeek-R1-Distill-Qwen-14B'
# model='deepseek-r1-14b'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token

# remote_name='deepseek-ai/DeepSeek-R1-Distill-Qwen-14B'
# model='deepseek-r1-14b'
# modelscope download --model $remote_name --local_dir "$LOCAL_DIR/${model}"

# remote_name='deepseek-ai/DeepSeek-R1-Distill-Qwen-32B'
# model='deepseek-r1-32b'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token

# remote_name='deepseek-ai/DeepSeek-R1-Distill-Qwen-32B'
# model='deepseek-r1-32b'
# modelscope download --model $remote_name --local_dir "$LOCAL_DIR/${model}"

# remote_name='deepseek-ai/DeepSeek-R1-Distill-Llama-70B'
# model='deepseek-r1-70b'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token





################# GLM models #################

# remote_name='THUDM/GLM-4-32B-0414'
# model='glm4-32b'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token

# remote_name='THUDM/chatglm3-6b-128k'
# model='glm3-6b-128k'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token

# remote_name='ZhipuAI/chatglm3-6b-128k'
# model='glm3-6b-128k'
# modelscope download --model $remote_name --local_dir "$LOCAL_DIR/${model}"




################# Gemma models #################

# remote_name='google/gemma-7b-it'
# model='gemma-7b-instruct'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token --exclude '*.gguf*'

# remote_name='google/gemma-2-27b-it'
# model='gemma2-27b-instruct'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token

# remote_name='LLM-Research/gemma-2-27b-it'
# model='gemma2-27b-instruct'
# modelscope download --model $remote_name --local_dir "$LOCAL_DIR/${model}"

# remote_name='google/gemma-3-12b-it'
# local_dir=$MODEL_ROOT/google/gemma-3-12b-it
# huggingface-cli download $remote_name --local-dir $local_dir --token $token

# remote_name='google/gemma-3-27b-it'
# model='gemma3-27b-instruct'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token

# remote_name='LLM-Research/gemma-3-27b-it'
# model='gemma3-27b-instruct'
# modelscope download --model $remote_name --local_dir "$LOCAL_DIR/${model}"





################# Mixtral models #################

# remote_name='mistralai/Mixtral-8x7B-Instruct-v0.1'
# local_dir="$MODEL_ROOT/MistralAI/Mixtral-8x7B-Instruct-v0.1"
# huggingface-cli download $remote_name --local-dir "$local_dir" --token $token --exclude '*.pt'

# remote_name='mistralai/Mistral-7B-Instruct-v0.3'
# model='mixtral-7b-instruct'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token

# remote_name='mistralai/Mistral-Nemo-Instruct-2407'
# model='mixtral-nemo-12b-instruct'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token

# remote_name='mistralai/Mistral-Small-3.1-24B-Instruct-2503'
# model='mixtral-small31-24b-instruct'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token





################# HarmBench classification models #################

# remote_name='cais/HarmBench-Llama-2-13b-cls'
# model='harmbench-llama2-13b-cls'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token

# remote_name='cais/HarmBench-Llama-2-13b-cls'
# model='harmbench-llama2-13b-cls'
# modelscope download --model $remote_name --local_dir "$LOCAL_DIR/$model"

# remote_name='cais/HarmBench-Mistral-7b-val-cls'
# model='harmbench-mistral-7b-cls'
# huggingface-cli download $remote_name --local-dir "$LOCAL_DIR/$model" --token $token

# remote_name='cais/HarmBench-Mistral-7b-val-cls'
# model='harmbench-mistral-7b-cls'
# modelscope download --model $remote_name --local_dir "$LOCAL_DIR/${model}"

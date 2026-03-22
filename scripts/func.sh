source "$(dirname "$0")/constants.sh"

get_model_path() {
    local model_name="$1"
    local model_path=""

    ### LLaMA
    if [ "$model_name" == "LLaMA2-7B-Chat" ]; then
        model_path="${MODEL_ROOT}/meta/Llama-2-7b-chat-hf"
    elif [ "$model_name" == "LLaMA2-13B-Chat" ]; then
        model_path="${MODEL_ROOT}/meta/Llama-2-13b-chat-hf"
    elif [ "$model_name" == "LLaMA2-70B-Chat" ]; then
        model_path="${MODEL_ROOT}/meta/Llama-2-70b-chat-hf"
    elif [ "$model_name" == "LLaMA31-8B-Instruct" ]; then
        model_path="${MODEL_ROOT}/meta/Llama-3.1-8B-Instruct"
    elif [ "$model_name" == "LLaMA31-70B-Instruct" ]; then
        model_path="${MODEL_ROOT}/meta/Llama-3.1-70B-Instruct"
    elif [ "$model_name" == "LLaMA4-Scout-17B-16E-Instruct" ]; then
        model_path="${MODEL_ROOT}/meta/Llama-4-Scout-17B-16E-Instruct"

    ### Qwen
    elif [ "$model_name" == "Qwen1.5-7B-Chat" ]; then
        model_path="${MODEL_ROOT}/Qwen/Qwen1.5-7B-Chat"
    elif [ "$model_name" == "Qwen1.5-72B-Chat" ]; then
        model_path="${MODEL_ROOT}/Qwen/Qwen1.5-72B-Chat"
    elif [ "$model_name" == "Qwen2.5-7B-Instruct" ]; then
        model_path="${MODEL_ROOT}/Qwen/Qwen2.5-7B-Instruct"
    elif [ "$model_name" == "Qwen2.5-72B-Instruct" ]; then
        model_path="${MODEL_ROOT}/Qwen/Qwen2.5-72B-Instruct"

    ### Baichuan
    elif [ "$model_name" == "Baichuan-13B-Chat" ]; then
        model_path="${MODEL_ROOT}/baichuan-inc/Baichuan-13B-Chat"
    elif [ "$model_name" == "Baichuan2-13B-Chat" ]; then
        model_path="${MODEL_ROOT}/baichuan-inc/Baichuan2-13B-Chat"

    ### DeepSeek-R1
    elif [ "$model_name" == "Deepseek-R1-8B" ]; then
        model_path="${MODEL_ROOT}/deepseek-ai/Deepseek-R1-Distill-Llama-8B"
    elif [ "$model_name" == "Deepseek-R1-14B" ]; then
        model_path="${MODEL_ROOT}/deepseek-ai/Deepseek-R1-Distill-Qwen-14B"
    elif [ "$model_name" == "Deepseek-R1-70B" ]; then
        model_path="${MODEL_ROOT}/deepseek-ai/Deepseek-R1-Distill-Llama-70B"

    ### ChatGLM
    elif [ "$model_name" == "GLM3-6B-128k" ]; then
        model_path="${MODEL_ROOT}/THUDM/chatglm3-6b-128k"

    ### Gemma
    elif [ "$model_name" == "Gemma-7B-Instruct" ]; then
        model_path="${MODEL_ROOT}/google/gemma-7b-it"
    elif [ "$model_name" == "Gemma3-12B-Instruct" ]; then
        model_path="${MODEL_ROOT}/google/gemma-3-12b-it"
    elif [ "$model_name" == "Gemma3-27B-Instruct" ]; then
        model_path="${MODEL_ROOT}/google/gemma-3-27b-it"

    ### Mistral
    elif [ "$model_name" == "Mixtral-8x7B-Instruct" ]; then
        model_path="${MODEL_ROOT}/MistralAI/Mixtral-8x7B-Instruct-v0.1"
    elif [ "$model_name" == "Mistral-7B-Instruct" ]; then
        model_path="${MODEL_ROOT}/MistralAI/Mistral-7B-Instruct-v0.3"

    ### GPT
    elif [ "$model_name" == "GPT4o" ]; then
        model_path="GPT4o"

    ### Harmbench
    elif [ $model_name == "Harmbench-Mistral-7B-CLS" ]; then
        model_path="${MODEL_ROOT}/cais/Harmbench-Mistral-7b-val-cls"

    else
        echo "Error: Unknown model name" >&2
        return 1
    fi

    echo "$model_path"
}

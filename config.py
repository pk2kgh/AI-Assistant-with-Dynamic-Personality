import os
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams

# Default watsonx parameters
WATSONX_PARAMETERS = {
    GenParams.DECODING_METHOD: "greedy",
    GenParams.MAX_NEW_TOKENS: 256,
}

# watsonx credentials
WATSONX_CREDENTIALS = {
    "url": os.getenv("WATSONX_URL", "https://us-south.ml.cloud.ibm.com"),
    "project_id": os.getenv("WATSONX_PROJECT_ID", "skills-network"),
}

# Centralized Model Registry
# To add a new model in the future, just add a new key-value pair here!
MODELS = {
    "nemotron": {
        "provider": "nvidia",
        "model_id": "nvidia/nemotron-3.5-bolt-e4b",
        "temperature": 1.0,
        "top_p": 0.95,
        "max_tokens": 1024,
        "seed": 42,
        "enable_thinking": False,
    },
    "qwen3": {
        "provider": "groq",
        "model_id": "qwen/qwen3.8-27b",
        "temperature": 0.0,
        "max_tokens": 512,
        "reasoning_format": "hidden", # Returns only the final answer so JSON parsing stays clean
    },
    "llama3": {
        "provider": "watsonx",
        "model_id": "meta-llama/llama-3-2-11b-vision-instruct",
        "template": """<|begin_of_text|><|start_header_id|>system<|end_header_id|>
{system_prompt}\n{format_prompt}<|eot_id|><|start_header_id|>user<|end_header_id|>
{user_prompt}<|eot_id|><|start_header_id|>assistant<|end_header_id|>
""",
    },
    "granite": {
        "provider": "watsonx",
        "model_id": "ibm/granite-3-8b-instruct",
        "template": "System: {system_prompt}\n{format_prompt}\nHuman: {user_prompt}\nAI:",
    },
    "mixtral": {
        "provider": "watsonx",
        "model_id": "mistralai/mistral-large",
        "template": "<s>[INST]{system_prompt}\n{format_prompt}\n{user_prompt}[/INST]",
    },
}
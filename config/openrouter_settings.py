# OpenRouter Configuration for JARVIS/Bob AI Agent
# Authoritative configuration file. Do not edit without reviewing implications.
# Last Updated: 2026-11-11 (Runtime Context)
# Environment: Windows (C:\Users\Genc\Desktop\Bob)

[OPENROUTER]
api_key = ""
base_url = "https://openrouter.ai/api/v1"
default_model = "google/gemma-7b-it"
models_available = [
    "google/gemma-7b-it",
    "microsoft/phi-3.5-mini-instruct",
    "mistralai/mistral-nemo-12b-instruct:free",
    "huggingfaceh4/zephyr-7b-beta"
]

[PROVIDER_SETTINGS]
openrouter_providers = {
    "google": {
        "name": "Google Gemma",
        "model": "google/gemma-7b-it",
        "context_window": 8192,
        "supported_parameters": ["temperature", "top_p", "max_tokens"],
        "default_params": {"temperature": 0.7, "top_p": 0.9, "max_tokens": 2048}
    },
    "microsoft": {
        "name": "Microsoft Phi-3.5",
        "model": "microsoft/phi-3.5-mini-instruct",
        "context_window": 128000,
        "supported_parameters": ["temperature", "top_p", "max_tokens"],
        "default_params": {"temperature": 0.5, "top_p": 0.9, "max_tokens": 4096}
    },
    "mistralai": {
        "name": "Mistral Nemo (Free)",
        "model": "mistralai/mistral-nemo-12b-instruct:free",
        "context_window": 128000,
        "supported_parameters": ["temperature", "top_p", "max_tokens"],
        "default_params": {"temperature": 0.7, "top_p": 0.9, "max_tokens": 4096}
    }
}

[ROUTING_POLICY]
# Fallback logic: If the primary model fails or is unavailable, try secondary models in list order.
# Strategy: Use the smallest capable model for simple tasks, larger for complex reasoning.
primary_model = "microsoft/phi-3.5-mini-instruct"
fallback_models = [
    "mistralai/mistral-nemo-12b-instruct:free",
    "google/gemma-7b-it"
]
# Timeout in seconds before trying the next model
timeout_per_attempt = 30

[CONTEXT_WINDOW]
system_prompt_prefix_length = 500
max_tokens_generation = 2048
temperature_base = 0.7
top_p_base = 0.9

[MEMORY_INTERFACE]
# Format for passing context to the LLM
context_format = "json"
# Max tokens allocated for memory summary before truncation
memory_summary_max_tokens = 1500

[LOGGING]
log_requests = false
log_responses = true
log_latency = true

import os
from pydantic import BaseModel, Field
from langchain_core.prompts import PromptTemplate, ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_ibm import ChatWatsonx
from langchain_groq import ChatGroq

from config import MODELS, WATSONX_CREDENTIALS, WATSONX_PARAMETERS

# Define JSON output structure
class AIResponse(BaseModel):
    summary: str = Field(description="Summary of the user's message")
    sentiment: int = Field(description="Sentiment score from 0 (negative) to 100 (positive)")
    response: str = Field(description="Suggested response to the user")

json_parser = JsonOutputParser(pydantic_object=AIResponse)

# Cache for initialized models (lazy loading)
_model_cache = {}

def _create_provider_client(cfg: dict):
    """Factory function to initialize a model client based on its provider."""
    provider = cfg["provider"]

    if provider == "groq":
        if not os.getenv("GROQ_API_KEY"):
            raise ValueError("Missing GROQ_API_KEY environment variable.")
        return ChatGroq(
            model=cfg["model_id"],
            temperature=cfg.get("temperature", 0.0),
            max_tokens=cfg.get("max_tokens", 512),
            reasoning_format=cfg.get("reasoning_format", "hidden"),
        )

    elif provider == "watsonx":
        if not (os.getenv("WATSONX_API_KEY") or os.getenv("WATSONX_TOKEN")):
            raise ValueError("Missing WATSONX_API_KEY or WATSONX_TOKEN environment variable.")
        return ChatWatsonx(
            model_id=cfg["model_id"],
            url=WATSONX_CREDENTIALS["url"],
            project_id=WATSONX_CREDENTIALS["project_id"],
            params=WATSONX_PARAMETERS,
        )
    elif provider == "nvidia":
        if not os.getenv("NVIDIA_API_KEY"):
            raise ValueError("Missing NVIDIA_API_KEY environment variable.")
        from langchain_nvidia_ai_endpoints import ChatNVIDIA

        client = ChatNVIDIA(
            model=cfg["model_id"],
            temperature=cfg.get("temperature", 1.0),
            top_p=cfg.get("top_p", 0.95),
            max_completion_tokens=cfg.get("max_tokens", 1024),
            seed=cfg.get("seed", 42),
        )
        # Matches your chat_template_kwargs={"enable_thinking": ...}
        if "enable_thinking" in cfg:
            client = client.with_thinking_mode(enabled=cfg["enable_thinking"])
        return client
    # --- we can add future providers here ---
    # elif provider == "openai":
    #     from langchain_openai import ChatOpenAI
    #     return ChatOpenAI(model=cfg["model_id"], temperature=cfg.get("temperature", 0.0))

    else:
        raise ValueError(f"Unsupported provider: {provider}")

def get_model_client(model_key: str):
    if model_key not in MODELS:
        raise ValueError(f"Unknown model '{model_key}'. Available: {list(MODELS.keys())}")
    if model_key not in _model_cache:
        _model_cache[model_key] = _create_provider_client(MODELS[model_key])
    return _model_cache[model_key]

def generate_ai_response(model_key: str, system_prompt: str, user_prompt: str):
    """Unified entry point for calling any model in config.MODELS."""
    cfg = MODELS[model_key]
    llm = get_model_client(model_key)

    # Use custom raw template if defined (e.g., for watsonx), otherwise use standard chat messages
    if "template" in cfg:
        prompt = PromptTemplate(
            template=cfg["template"],
            input_variables=["system_prompt", "format_prompt", "user_prompt"],
        )
    else:
        prompt = ChatPromptTemplate.from_messages([
            ("system", "{system_prompt}\n\n{format_prompt}"),
            ("human", "{user_prompt}"),
        ])

    chain = prompt | llm | json_parser
    return chain.invoke({
        "system_prompt": system_prompt,
        "user_prompt": user_prompt,
        "format_prompt": json_parser.get_format_instructions(),
    })
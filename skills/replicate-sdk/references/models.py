"""
Replicate Model Registry
Easy-to-access model definitions and metadata.
"""

# Anthropic models available on Replicate
ANTHROPIC_MODELS = {
    "anthropic/claude-sonnet-5": {
        "name": "Claude Sonnet 5",
        "description": "Most agentic Sonnet model, bringing frontier-level coding and tool use",
        "type": "text",
        "context_window": 200000,
    },
    "anthropic/claude-fable-5": {
        "name": "Claude Fable 5",
        "description": "Next generation of intelligence for hardest knowledge work and coding",
        "type": "text",
        "context_window": 200000,
    },
    "anthropic/claude-sonnet-4.6": {
        "name": "Claude Sonnet 4.6",
        "description": "Full upgrade to coding, computer use, long-context reasoning, 1M token context",
        "type": "text",
        "context_window": 1000000,
    },
    "anthropic/claude-opus-4.7": {
        "name": "Claude Opus 4.7",
        "description": "Most capable model with step-change improvement in agentic coding and vision",
        "type": "text",
        "context_window": 1000000,
    },
    "anthropic/claude-opus-4.6": {
        "name": "Claude Opus 4.6",
        "description": "Most intelligent model with state-of-the-art coding and reasoning",
        "type": "text",
        "context_window": 1000000,
    },
    "anthropic/claude-4.5-haiku": {
        "name": "Claude 4.5 Haiku",
        "description": "Fast, cost-effective, one-third cost and twice the speed",
        "type": "text",
        "context_window": 200000,
    },
    "anthropic/claude-4.5-sonnet": {
        "name": "Claude 4.5 Sonnet",
        "description": "Best coding model to date, significant improvements across development lifecycle",
        "type": "text",
        "context_window": 200000,
    },
    "anthropic/claude-4-sonnet": {
        "name": "Claude 4 Sonnet",
        "description": "Significant upgrade to 3.7, superior coding and reasoning",
        "type": "text",
        "context_window": 200000,
    },
    "anthropic/claude-3.7-sonnet": {
        "name": "Claude 3.7 Sonnet",
        "description": "Hybrid reasoning model, first of its kind",
        "type": "text",
        "context_window": 200000,
    },
    "anthropic/claude-3.5-haiku": {
        "name": "Claude 3.5 Haiku",
        "description": "Fastest, most cost-effective, 200K context window",
        "type": "text",
        "context_window": 200000,
    },
}

# OpenAI models available on Replicate
OPENAI_MODELS = {
    "openai/gpt-5": {
        "name": "GPT-5",
        "description": "OpenAI's flagship model",
        "type": "text",
    },
    "openai/gpt-5-mini": {
        "name": "GPT-5 Mini",
        "description": "Smaller, faster GPT-5 variant",
        "type": "text",
    },
    "openai/gpt-5-nano": {
        "name": "GPT-5 Nano",
        "description": "Fastest GPT-5 variant for simple tasks",
        "type": "text",
    },
    "openai/gpt-5.2": {
        "name": "GPT-5.2",
        "description": "OpenAI model variant 5.2",
        "type": "text",
    },
    "openai/gpt-5.6-luna": {
        "name": "GPT-5.6 Luna",
        "description": "OpenAI model variant Luna",
        "type": "text",
    },
    "openai/gpt-5.6-sol": {
        "name": "GPT-5.6 Sol",
        "description": "OpenAI model variant Sol",
        "type": "text",
    },
    "openai/gpt-5.6-terra": {
        "name": "GPT-5.6 Terra",
        "description": "OpenAI model variant Terra",
        "type": "text",
    },
    "openai/gpt-4.1": {
        "name": "GPT-4.1",
        "description": "Long context up to 1M tokens for documents and codebases",
        "type": "text",
    },
    "openai/gpt-4.1-mini": {
        "name": "GPT-4.1 Mini",
        "description": "Smaller GPT-4.1 variant",
        "type": "text",
    },
    "openai/gpt-4.1-nano": {
        "name": "GPT-4.1 Nano",
        "description": "Fastest GPT-4.1 variant",
        "type": "text",
    },
    "openai/gpt-4o": {
        "name": "GPT-4o",
        "description": "Fast, multimodal model for text and vision",
        "type": "text",
    },
    "openai/gpt-4o-mini": {
        "name": "GPT-4o Mini",
        "description": "Smaller, faster GPT-4o",
        "type": "text",
    },
    "openai/gpt-oss-120b": {
        "name": "GPT-OSS 120B",
        "description": "Open source 120B parameter model",
        "type": "text",
    },
    "openai/gpt-oss-20b": {
        "name": "GPT-OSS 20B",
        "description": "Open source 20B parameter model",
        "type": "text",
    },
    "openai/o1": {
        "name": "o1",
        "description": "Reasoning model for complex problem-solving",
        "type": "text",
    },
    "openai/o1-mini": {
        "name": "o1-mini",
        "description": "Smaller reasoning model",
        "type": "text",
    },
    "openai/o4-mini": {
        "name": "o4-mini",
        "description": "Fast reasoning model",
        "type": "text",
    },
}

# Combined allowed models
ALLOWED_MODELS = set(ANTHROPIC_MODELS.keys()) | set(OPENAI_MODELS.keys())


def get_model_info(model_id: str) -> dict:
    """Get metadata for a specific model."""
    all_models = {**ANTHROPIC_MODELS, **OPENAI_MODELS}
    return all_models.get(model_id, {"name": model_id, "description": "Unknown model"})


def list_models_by_provider(provider: str = None) -> dict:
    """List models by provider (anthropic, openai, or all)."""
    if provider == "anthropic":
        return ANTHROPIC_MODELS
    elif provider == "openai":
        return OPENAI_MODELS
    else:
        return {**ANTHROPIC_MODELS, **OPENAI_MODELS}

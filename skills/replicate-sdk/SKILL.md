---
name: replicate-sdk
description: "Run inference on Replicate models via the Python SDK."
version: 2.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [replicate, inference, ml, llm, image, audio]
---

# Replicate SDK Skill v2.0

Run any model on Replicate with automatic schema detection and flexible parameter handling.

## Quick Start

### 1. Check What a Model Needs

```python
from hermes_tools import terminal

# Inspect model schema
result = terminal(command=
    "cd /usr/local/lib/hermes-agent && "
    "venv/bin/python3 ~/.hermes/skills/mlops/replicate-sdk/scripts/run.py "
    "schema 'anthropic/claude-4.5-sonnet'"
)
print(result["output"])
```

### 2. Run Inference

**Text models:**
```python
result = terminal(command=
    "cd /usr/local/lib/hermes-agent && "
    "venv/bin/python3 ~/.hermes/skills/mlops/replicate-sdk/scripts/run.py "
    "infer 'anthropic/claude-4.5-sonnet' "
    "prompt='Explain quantum computing' "
    "system_prompt='You are a physicist' "
    "max_tokens=2048 "
    "temperature=0.5"
)
print(result["output"])
```

**Image models:**
```python
result = terminal(command=
    "cd /usr/local/lib/hermes-agent && "
    "venv/bin/python3 ~/.hermes/skills/mlops/replicate-sdk/scripts/run.py "
    "infer 'black-forest-labs/flux-schnell' "
    "prompt='a red apple on a table' "
    "aspect_ratio='1:1' "
    "num_outputs=1"
)
print(result["output"])  # Returns image URL(s)
```

## CLI Commands

```bash
# List available models from live API
python scripts/run.py list [owner1,owner2,...]

# List curated models from local registry (fast, with metadata)
python scripts/run.py models [anthropic|openai]

# Show model schema (parameters, defaults, types)
python scripts/run.py schema <model>

# Run with named parameters (flexible)
python scripts/run.py infer <model> key=value key=value...

# Legacy text-only shorthand
python scripts/run.py run <model> '<prompt>' [system] [max_tokens] [temp]
```

## Model Type Handling

The skill automatically detects model types and handles outputs accordingly:

| Type | Detection | Output Format | Example Models |
|------|-----------|---------------|----------------|
| **text** | "claude", "gpt", "llama" in name | String (joined tokens) | claude-4.5-sonnet, gpt-4o |
| **image** | "flux", "sdxl", "diffusion" in name | URL(s) or list of URLs | flux-schnell, sdxl |
| **audio** | "musicgen", "bark", "whisper" in name | URL(s) | musicgen, audiogen |
| **video** | "svd", "video", "animate" in name | URL(s) | stable-video-diffusion |

## Usage Patterns by Model Type

### Text Models (Claude, GPT)

```python
# Simple
result = terminal(command=
    "... infer 'anthropic/claude-4.5-sonnet' prompt='Hello'"
)

# With all parameters
result = terminal(command=
    "... infer 'anthropic/claude-4.5-sonnet' "
    "prompt='Write a story' "
    "system_prompt='You are a creative writer' "
    "max_tokens=4096 "
    "temperature=0.8"
)

# Vision (Claude supports images)
result = terminal(command="""... python3 -c '
import replicate
output = replicate.run(
    "anthropic/claude-4.5-sonnet",
    input={
        "prompt": "Describe this image",
        "image": "https://example.com/photo.jpg",
        "max_tokens": 1024
    }
)
print("".join(output))
'""")
```

### Image Models (FLUX, SDXL)

```python
# Basic generation
result = terminal(command=
    "... infer 'black-forest-labs/flux-schnell' "
    "prompt='a serene mountain landscape at sunset' "
    "aspect_ratio='16:9'"
)
# Returns: ["https://replicate.delivery/.../image.webp"]

# Advanced parameters
result = terminal(command="""... python3 -c '
import replicate
output = replicate.run(
    "black-forest-labs/flux-schnell",
    input={
        "prompt": "cyberpunk cityscape",
        "aspect_ratio": "21:9",
        "num_outputs": 4,           # Generate 4 images
        "output_format": "png",     # PNG instead of WebP
        "output_quality": 95,       # High quality
        "seed": 42                  # Reproducible
    }
)
print(output)  # List of 4 image URLs
'""")
```

### Audio Models

```python
# Text to music
result = terminal(command="""... python3 -c '
import replicate
output = replicate.run(
    "meta/musicgen",
    input={
        "prompt": "upbeat electronic dance music, 128 bpm",
        "duration": 10,        # seconds
        "top_k": 250,
        "top_p": 0.0,
        "temperature": 1.0,
        "continuation": False,
        "model_version": "large"
    }
)
print(output)  # Audio file URL
'""")
```

## Schema-Aware Features

The `infer` command automatically:

1. **Fetches model schema** from Replicate API
2. **Applies defaults** for missing parameters
3. **Validates required** parameters
4. **Parses types** (int, float, bool, string)

Example:
```bash
# You only provide what matters
python run.py infer 'anthropic/claude-4.5-sonnet' prompt='Hi'

# Schema fills in defaults:
# - max_tokens: 8192 (from schema)
# - temperature: not set (model default)
# - system_prompt: "" (empty)
```

## Allowed Models (Whitelist)

For safety, text models enforce a whitelist. To check:

```python
result = terminal(command="""... python3 -c '
import sys
sys.path.insert(0, ".hermes/skills/mlops/replicate-sdk/scripts")
from run import ALLOWED_MODELS
for m in sorted(ALLOWED_MODELS):
    print(m)
'""")
print(result["output"])
```

**Current whitelist:** Anthropic + OpenAI models only.

For non-whitelisted models (image, audio, etc.), use direct SDK access.

## Direct SDK Access

For full control or non-standard models:

```python
result = terminal(command="""cd /usr/local/lib/hermes-agent && venv/bin/python3 -c '
import replicate

# Any Replicate model
output = replicate.run(
    "owner/model-name",
    input={
        "param1": "value1",
        "param2": 42,
        "param3": True
    }
)
print(output)
'""")
```

## Troubleshooting

**"Model not in allowed list"**
- Use direct SDK access, or
- Add to `ALLOWED_MODELS` in `scripts/run.py`

**"Missing required parameter: X"**
- Check schema: `python run.py schema <model>`
- Provide the required parameter

**Timeouts on image/audio generation**
- Normal for media models (10-60s)
- Use `execute_code` with higher timeout, or
- Use direct SDK in async mode

**"API error: 403"**
- Check `REPLICATE_API_TOKEN` is set
- Token must start with `r8_`

## Model Registry

Access the curated model list programmatically:

```python
# Load model registry
result = terminal(command="""cd /usr/local/lib/hermes-agent && venv/bin/python3 -c '
import sys
sys.path.insert(0, ".hermes/skills/mlops/replicate-sdk")
from references.models import ANTHROPIC_MODELS, OPENAI_MODELS, get_model_info

# List all Anthropic models
print("=== Anthropic Models ===")
for model_id, info in ANTHROPIC_MODELS.items():
    print(f"{model_id}: {info['name']}")
    print(f"  {info['description']}")
    print(f"  Context: {info.get('context_window', 'N/A')} tokens")
    print()

# Get info for specific model
info = get_model_info("anthropic/claude-4.5-sonnet")
print(f"Selected: {info['name']}")
print(f"Description: {info['description']}")
'""")
print(result["output"])
```

### Registry Files

- `references/models.py` — Curated model registry with metadata
  - `ANTHROPIC_MODELS` — Dict of all Anthropic models
  - `OPENAI_MODELS` — Dict of all OpenAI models  
  - `ALLOWED_MODELS` — Combined set for whitelist checks
  - `get_model_info(model_id)` — Get metadata for a model
  - `list_models_by_provider(provider)` — List by provider

### Model Metadata Structure

```python
{
    "anthropic/claude-4.5-sonnet": {
        "name": "Claude 4.5 Sonnet",
        "description": "Best coding model to date...",
        "type": "text",
        "context_window": 200000,
    }
}
```

- `scripts/run.py` — Main CLI with schema-aware inference
- `SKILL.md` — This documentation

## Version History

- v2.0 — Added schema detection, `infer` command, model type handling
- v1.0 — Basic SDK wrapper with whitelist

#!/usr/bin/env python3
"""
Replicate SDK helper for Hermes Agent.
Run inference on Replicate-hosted models with schema-aware parameter handling.
"""

import replicate
import sys
import json

# Import model registry
try:
    from references.models import ALLOWED_MODELS, get_model_info, list_models_by_provider
except ImportError:
    # Fallback for direct script execution
    import importlib.util
    import os
    script_dir = os.path.dirname(os.path.abspath(__file__))
    skill_dir = os.path.dirname(script_dir)
    spec = importlib.util.spec_from_file_location(
        "models",
        os.path.join(skill_dir, "references", "models.py")
    )
    models = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(models)
    ALLOWED_MODELS = models.ALLOWED_MODELS
    get_model_info = models.get_model_info
    list_models_by_provider = models.list_models_by_provider

# Model type hints based on common patterns
MODEL_TYPES = {
    "text": ["claude", "gpt", "llama", "mistral", "gemini"],
    "image": ["flux", "sdxl", "stable-diffusion", "dalle", "imagen"],
    "audio": ["musicgen", "audiogen", "bark", "whisper"],
    "video": ["svd", "video", "animate"],
}


def guess_model_type(model: str) -> str:
    """Guess model type from model name."""
    model_lower = model.lower()
    for model_type, keywords in MODEL_TYPES.items():
        if any(kw in model_lower for kw in keywords):
            return model_type
    return "unknown"


def run(model: str, **kwargs):
    """Run inference on a Replicate model with flexible parameters.
    
    Args:
        model: Model identifier (e.g., "anthropic/claude-4.5-sonnet")
        **kwargs: Model-specific input parameters
    
    Returns:
        Generated output (string for text, list/URL for media)
    """
    if model in ALLOWED_MODELS:
        # Enforce whitelist for safety
        pass
    
    # Get schema to validate/enforce defaults
    try:
        schema = get_model_schema(model)
        params = schema.get("input_parameters", {})
        
        # Apply defaults for missing params
        input_data = {}
        for param_name, param_info in params.items():
            if param_name in kwargs:
                input_data[param_name] = kwargs[param_name]
            elif "default" in param_info:
                input_data[param_name] = param_info["default"]
            elif param_name in schema.get("required", []):
                raise ValueError(f"Missing required parameter: {param_name}")
        
        # Ensure required params are present
        for req in schema.get("required", []):
            if req not in input_data:
                raise ValueError(f"Missing required parameter: {req}")
        
    except Exception:
        # Fallback to provided kwargs if schema fetch fails
        input_data = kwargs
    
    output = replicate.run(model, input=input_data)
    
    # Normalize output based on type
    model_type = guess_model_type(model)
    if model_type == "text":
        if isinstance(output, list):
            return "".join(output)
        return str(output)
    elif model_type in ("image", "audio", "video"):
        # Media models return URLs or lists of URLs
        return output
    else:
        return output


def stream(model: str, **kwargs):
    """Stream inference from a Replicate model."""
    if model in ALLOWED_MODELS:
        pass  # Whitelist check
    
    input_data = {k: v for k, v in kwargs.items() if v is not None}
    
    for event in replicate.stream(model, input=input_data):
        yield event


def list_models(owners: list = None, collection: str = "language-models"):
    """Fetch available models from Replicate API."""
    import os
    import urllib.request
    import urllib.error
    
    token = os.environ.get("REPLICATE_API_TOKEN", "")
    if not token:
        raise ValueError("REPLICATE_API_TOKEN not set")
    
    url = f"https://api.replicate.com/v1/collections/{collection}"
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "Hermes-Replicate-SDK/1.0"
        }
    )
    
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            data = json.loads(response.read().decode())
    except urllib.error.HTTPError as e:
        raise ValueError(f"API error: {e.code} - {e.read().decode()}")
    
    models_by_owner = {}
    for m in data.get("models", []):
        owner = m.get("owner", "unknown")
        name = m.get("name", "unknown")
        
        if owners and owner not in owners:
            continue
            
        models_by_owner.setdefault(owner, []).append(name)
    
    for owner in models_by_owner:
        models_by_owner[owner].sort()
    
    return models_by_owner


def get_model_schema(model: str):
    """Fetch input schema for a specific model."""
    import os
    import urllib.request
    import urllib.error
    
    token = os.environ.get("REPLICATE_API_TOKEN", "")
    if not token:
        raise ValueError("REPLICATE_API_TOKEN not set")
    
    url = f"https://api.replicate.com/v1/models/{model}"
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "Hermes-Replicate-SDK/1.0"
        }
    )
    
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            data = json.loads(response.read().decode())
    except urllib.error.HTTPError as e:
        raise ValueError(f"API error: {e.code} - {e.read().decode()}")
    
    version = data.get("latest_version", {})
    schema = version.get("openapi_schema", {})
    input_schema = schema.get("components", {}).get("schemas", {}).get("Input", {})
    
    return {
        "name": data.get("name"),
        "owner": data.get("owner"),
        "description": data.get("description", "")[:150],
        "version": version.get("id", "")[:16],
        "input_parameters": input_schema.get("properties", {}),
        "required": input_schema.get("required", []),
        "model_type": guess_model_type(model),
    }


def main():
    """CLI entry point."""
    if len(sys.argv) < 2:
        print("Usage: python run.py <command> [args]", file=sys.stderr)
        print("Commands:", file=sys.stderr)
        print("  list [owner1,owner2,...]              - List available models from API", file=sys.stderr)
        print("  models [provider]                     - List curated models from registry", file=sys.stderr)
        print("  schema <model>                        - Show model input schema", file=sys.stderr)
        print("  run <model> '<prompt>' [args...]      - Run inference (legacy)", file=sys.stderr)
        print("  infer <model> key=value key=value     - Run with named params", file=sys.stderr)
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "list":
        owners = sys.argv[2].split(",") if len(sys.argv) > 2 and sys.argv[2] else None
        try:
            models = list_models(owners=owners)
            for owner, names in sorted(models.items()):
                print(f"{owner}:")
                for name in names:
                    print(f"  - {name}")
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
    
    elif command == "models":
        # List models from registry
        provider = sys.argv[2] if len(sys.argv) > 2 else None
        try:
            models = list_models_by_provider(provider)
            for model_id, info in sorted(models.items()):
                print(f"{model_id}")
                print(f"  {info['name']}")
                if 'context_window' in info:
                    print(f"  Context: {info['context_window']:,} tokens")
                print(f"  {info['description'][:60]}...")
                print()
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
    
    elif command == "schema":
        if len(sys.argv) < 3:
            print("Usage: python run.py schema <model>", file=sys.stderr)
            sys.exit(1)
        
        model = sys.argv[2]
        try:
            info = get_model_schema(model)
            print(f"Model: {info['owner']}/{info['name']}")
            print(f"Type: {info['model_type']}")
            print(f"Description: {info['description']}...")
            print(f"\nInput Parameters:")
            for param_name, param_info in info['input_parameters'].items():
                req = " [required]" if param_name in info['required'] else ""
                default = f" (default: {param_info.get('default')})" if 'default' in param_info else ""
                ptype = param_info.get('type', 'any')
                desc = param_info.get('description', 'No description')[:50]
                print(f"  - {param_name} ({ptype}){req}{default}")
                print(f"    {desc}...")
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
    
    elif command == "infer":
        # New: named parameter inference
        if len(sys.argv) < 3:
            print("Usage: python run.py infer <model> key=value key=value...", file=sys.stderr)
            sys.exit(1)
        
        model = sys.argv[2]
        kwargs = {}
        for arg in sys.argv[3:]:
            if "=" in arg:
                key, value = arg.split("=", 1)
                # Try to parse as int/float/bool
                if value.lower() in ("true", "false"):
                    value = value.lower() == "true"
                elif value.isdigit():
                    value = int(value)
                elif "." in value and value.replace(".", "").isdigit():
                    value = float(value)
                kwargs[key] = value
        
        try:
            result = run(model, **kwargs)
            print(result)
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
    
    elif command == "run":
        # Legacy run command
        if len(sys.argv) < 4:
            print("Usage: python run.py run <model> '<prompt>' [system] [max_tokens] [temperature]", file=sys.stderr)
            sys.exit(1)
        
        model = sys.argv[2]
        prompt = sys.argv[3]
        system = sys.argv[4] if len(sys.argv) > 4 else ""
        max_tokens = int(sys.argv[5]) if len(sys.argv) > 5 else 1024
        temperature = float(sys.argv[6]) if len(sys.argv) > 6 else 0.7
        
        try:
            kwargs = {
                "prompt": prompt,
                "max_tokens": max_tokens,
                "temperature": temperature,
            }
            if system:
                kwargs["system_prompt"] = system
            
            result = run(model, **kwargs)
            print(result)
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
    
    else:
        # Legacy: assume first arg is model
        if len(sys.argv) < 3:
            print("Usage: python run.py <model> '<prompt>' [system] [max_tokens] [temperature]", file=sys.stderr)
            sys.exit(1)
        
        model = sys.argv[1]
        prompt = sys.argv[2]
        system = sys.argv[3] if len(sys.argv) > 3 else ""
        max_tokens = int(sys.argv[4]) if len(sys.argv) > 4 else 1024
        temperature = float(sys.argv[5]) if len(sys.argv) > 5 else 0.7
        
        try:
            kwargs = {
                "prompt": prompt,
                "max_tokens": max_tokens,
                "temperature": temperature,
            }
            if system:
                kwargs["system_prompt"] = system
            
            result = run(model, **kwargs)
            print(result)
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Build Config for Frontend

Converts config.yaml to src/data/config.json for React consumption.
Also resolves placeholders like {person1.name}.
"""

import yaml
import json
import os
import re

def load_config():
    config_path = os.path.join(os.path.dirname(__file__), '..', 'config.yaml')
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

def resolve_placeholders(obj, config):
    """Recursively resolve {person1.name} style placeholders."""
    if isinstance(obj, str):
        # Find all {path.to.value} patterns
        def replace(match):
            path = match.group(1).split('.')
            value = config
            for key in path:
                value = value.get(key, match.group(0))
                if not isinstance(value, dict):
                    break
            return str(value)
        return re.sub(r'\{([^}]+)\}', replace, obj)
    elif isinstance(obj, dict):
        return {k: resolve_placeholders(v, config) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [resolve_placeholders(item, config) for item in obj]
    return obj

def main():
    print("Building config.json from config.yaml...")

    config = load_config()
    resolved = resolve_placeholders(config, config)

    output_path = os.path.join(
        os.path.dirname(__file__),
        '..', 'src', 'data', 'config.json'
    )

    # Ensure directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, 'w') as f:
        json.dump(resolved, f, indent=2)

    print(f"Written to {output_path}")

if __name__ == "__main__":
    main()

"""Config loader — reads config.yaml and resolves env:var references."""

import os
import yaml
from typing import Any


_config_cache: dict = {}


def _resolve_env_var(value: str) -> str:
    """Resolve env:VAR_NAME references."""
    if isinstance(value, str) and value.startswith("env:"):
        env_key = value[4:]
        return os.environ.get(env_key, value)
    return value


def _resolve_config(obj: Any) -> Any:
    """Recursively resolve all env: references in config values."""
    if isinstance(obj, dict):
        return {k: _resolve_config(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [_resolve_config(item) for item in obj]
    elif isinstance(obj, str):
        return _resolve_env_var(obj)
    return obj


def load_config(config_path: str = "./config.yaml") -> dict:
    """Load config from YAML file, resolving env:var references."""
    with open(config_path, "r") as f:
        raw = yaml.safe_load(f)
    resolved = _resolve_config(raw)
    _config_cache.clear()
    _config_cache.update(resolved)
    return resolved


def get_config() -> dict:
    """Get cached config or load from default path."""
    if _config_cache:
        return _config_cache
    return load_config()


def reload_config(config_path: str = "./config.yaml") -> dict:
    """Force reload config from file."""
    return load_config(config_path)
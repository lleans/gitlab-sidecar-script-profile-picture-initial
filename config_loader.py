import os
from pathlib import Path
from typing import Optional
import yaml


def load_config(path: Optional[str] = None) -> dict:
    if path is None:
        path = str(Path.cwd() / "config.yaml")
    with open(path) as f:
        return yaml.safe_load(f)


def get_env(key: str) -> str:
    val = os.environ.get(key)
    if not val:
        raise RuntimeError(f"Required environment variable not set: {key}")
    return val

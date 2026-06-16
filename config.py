import yaml
from pathlib import Path


def _deep_merge(base: dict, override: dict) -> dict:
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            base[key] = _deep_merge(base.get(key, {}), value)
        else:
            base[key] = value
    return base


def load_config(config_path: str = "config.yaml"):
    config_path_obj = Path(config_path)
    with config_path_obj.open("r", encoding="utf-8") as f:
        config = yaml.safe_load(f) or {}

    secrets_file = config.get("secrets_file", "secrets.yaml")
    secrets_path = config_path_obj.with_name(secrets_file)
    if secrets_path.exists():
        with secrets_path.open("r", encoding="utf-8") as f:
            secrets = yaml.safe_load(f) or {}
        config = _deep_merge(config, secrets)

    return config

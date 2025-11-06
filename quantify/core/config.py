import os
from dataclasses import dataclass
from typing import Any, Dict

import yaml
from dotenv import load_dotenv


def load_settings(config_path: str) -> Dict[str, Any]:
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_env() -> None:
    load_dotenv(override=False)


@dataclass
class LLMConfig:
    provider: str
    model: str
    temperature: float


def build_llm_config(settings: Dict[str, Any]) -> LLMConfig:
    provider = os.getenv("LLM_PROVIDER", settings["llm"].get("provider", "mock"))
    model = os.getenv("LLM_MODEL", settings["llm"].get("model", "qwen-turbo"))
    temperature = float(settings["llm"].get("temperature", 0.0))
    return LLMConfig(provider=provider, model=model, temperature=temperature)


"""Global user configuration (~/.config/radian-design/config.toml)."""

from __future__ import annotations

import os
import tomllib
from pathlib import Path
from typing import Literal

import tomli_w
from pydantic import BaseModel, Field

from radian_design.storage.paths import get_config_path

AIProvider = Literal["openai", "anthropic", "gemini", "ollama"]
ThemeMode = Literal["light", "dark"]


class GlobalConfig(BaseModel):
    """Global BYOK/Ollama and UI preferences stored outside project repositories."""

    ai_provider: AIProvider = "ollama"
    ai_model: str = "qwen2.5vl"
    ollama_base_url: str = "http://127.0.0.1:11434"
    openai_base_url: str = "https://api.openai.com/v1"
    api_key: str = Field(
        default="",
        description="Optional direct BYOK key stored only in ~/.config/radian-design/config.toml.",
    )
    api_key_ref: str = Field(
        default="",
        description="Environment variable name or keyring reference; never committed to Git.",
    )
    default_theme: ThemeMode = "light"


def load_config(config_path: Path | None = None) -> GlobalConfig:
    """Load global configuration from TOML, returning defaults if missing."""
    path = config_path or get_config_path()
    if not path.exists():
        return GlobalConfig()

    with path.open("rb") as handle:
        raw = tomllib.load(handle)

    return GlobalConfig.model_validate(raw)


def save_config(config: GlobalConfig, config_path: Path | None = None) -> Path:
    """Persist global configuration to TOML with restrictive file permissions."""
    path = config_path or get_config_path()
    path.parent.mkdir(parents=True, exist_ok=True)

    payload = config.model_dump(mode="json")
    path.write_bytes(tomli_w.dumps(payload).encode("utf-8"))

    if os.name == "posix":
        path.chmod(0o600)

    return path

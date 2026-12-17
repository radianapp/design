"""Unit tests for global config.toml management and secret isolation."""

from __future__ import annotations

import os
import stat
from pathlib import Path

from radian_design.storage.config import GlobalConfig, load_config, save_config


def test_load_config_returns_defaults_when_missing(tmp_path: Path, monkeypatch) -> None:
    """Loading config from a fresh directory returns safe default values."""
    config_dir = tmp_path / "config"
    monkeypatch.setenv("RADIAN_DESIGN_CONFIG_DIR", str(config_dir))

    config = load_config()

    assert config.ai_provider == "ollama"
    assert config.ollama_base_url == "http://127.0.0.1:11434"
    assert config.default_theme == "light"
    assert config.api_key_ref == ""


def test_save_and_reload_config_roundtrip(tmp_path: Path, monkeypatch) -> None:
    """Saving config writes only to ~/.config/radian-design (never to project cwd)."""
    config_dir = tmp_path / "config"
    project_dir = tmp_path / "project"
    project_dir.mkdir()
    monkeypatch.setenv("RADIAN_DESIGN_CONFIG_DIR", str(config_dir))
    monkeypatch.chdir(project_dir)

    config = GlobalConfig(
        ai_provider="openai",
        ai_model="gpt-4o-mini",
        ollama_base_url="http://127.0.0.1:11434",
        api_key_ref="OPENAI_API_KEY",
        default_theme="dark",
    )
    saved_path = save_config(config)

    assert saved_path == config_dir / "config.toml"
    assert saved_path.exists()
    assert not (project_dir / "config.toml").exists()

    if os.name == "posix":
        mode = stat.S_IMODE(saved_path.stat().st_mode)
        assert mode == 0o600

    reloaded = load_config()
    assert reloaded == config

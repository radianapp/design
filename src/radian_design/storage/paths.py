"""Cross-platform local storage path resolution."""

from __future__ import annotations

import os
from pathlib import Path

APP_DIR_NAME = "radian-design"


def get_config_dir() -> Path:
    """Return the user-level configuration directory (~/.config/radian-design)."""
    override = os.environ.get("RADIAN_DESIGN_CONFIG_DIR")
    if override:
        return Path(override).expanduser()

    xdg_config = os.environ.get("XDG_CONFIG_HOME")
    if xdg_config:
        return Path(xdg_config).expanduser() / APP_DIR_NAME

    return Path.home() / ".config" / APP_DIR_NAME


def get_data_dir() -> Path:
    """Return the user-level data directory (~/.local/share/radian-design)."""
    override = os.environ.get("RADIAN_DESIGN_DATA_DIR")
    if override:
        return Path(override).expanduser()

    xdg_data = os.environ.get("XDG_DATA_HOME")
    if xdg_data:
        return Path(xdg_data).expanduser() / APP_DIR_NAME

    return Path.home() / ".local" / "share" / APP_DIR_NAME


def get_config_path() -> Path:
    """Return the path to the global config.toml file."""
    return get_config_dir() / "config.toml"


def get_state_db_path() -> Path:
    """Return the path to the local SQLite state.db file."""
    return get_data_dir() / "state.db"

"""Unit tests for the radian-design CLI entry point."""

from __future__ import annotations

from pathlib import Path

from radian_design import __version__
from radian_design.cli import main


def test_cli_version(capsys) -> None:
    """CLI --version prints package version and exits cleanly."""
    exit_code = main(["--version"])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert __version__ in captured.out


def test_cli_help_lists_subcommands(capsys) -> None:
    """CLI --help displays core subcommands without requiring Node.js."""
    try:
        main(["--help"])
    except SystemExit as exc:
        assert exc.code == 0

    captured = capsys.readouterr()
    for subcommand in ("studio", "lint", "export", "cache"):
        assert subcommand in captured.out


def test_cli_cache_clear_removes_local_state(tmp_path: Path, monkeypatch, capsys) -> None:
    """Running `cache clear` clears SQLite cache/history in the configured data dir."""
    data_dir = tmp_path / "data"
    config_dir = tmp_path / "config"
    monkeypatch.setenv("RADIAN_DESIGN_DATA_DIR", str(data_dir))
    monkeypatch.setenv("RADIAN_DESIGN_CONFIG_DIR", str(config_dir))

    from radian_design.storage.state_db import StateDB

    db = StateDB()
    db.upsert_recent_project(
        name="Nusantara Tech",
        root_path=str(tmp_path / "project"),
        design_md_path=str(tmp_path / "project" / "DESIGN.md"),
        lint_error_count=0,
    )
    db.upsert_extraction_cache(image_sha256="abc123", palette_json='["#086AD8"]')
    assert len(db.list_recent_projects()) == 1

    exit_code = main(["cache", "clear"])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "cleared" in captured.out.lower()
    assert db.list_recent_projects() == []
    assert db.get_extraction_cache("abc123") is None


def test_cli_studio_parser_supports_reload_flag() -> None:
    """`studio --reload` is accepted by the CLI argument parser."""
    from radian_design.cli import _build_parser

    args = _build_parser().parse_args(["studio", "--port", "9000", "--no-browser", "--reload"])
    assert args.command == "studio"
    assert args.port == 9000
    assert args.no_browser is True
    assert args.reload is True

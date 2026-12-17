"""Unit tests for SQLite state.db schema, migrations, and queries."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from radian_design.storage.state_db import CURRENT_SCHEMA_VERSION, StateDB


def test_state_db_initializes_idempotently(tmp_path: Path) -> None:
    """Initializing StateDB multiple times sets PRAGMA user_version and required tables."""
    db_path = tmp_path / "state.db"

    db1 = StateDB(db_path=db_path)
    db2 = StateDB(db_path=db_path)

    assert db1.schema_version() == CURRENT_SCHEMA_VERSION
    assert db2.schema_version() == CURRENT_SCHEMA_VERSION

    with sqlite3.connect(db_path) as conn:
        tables = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
    assert {"recent_projects", "extraction_cache"}.issubset(tables)


def test_recent_projects_ordering_and_upsert(tmp_path: Path) -> None:
    """Upserting recent projects updates existing root_path and orders by last_opened_at DESC."""
    db = StateDB(db_path=tmp_path / "state.db")
    alpha_root = tmp_path / "alpha"
    beta_root = tmp_path / "beta"

    first = db.upsert_recent_project(
        name="Alpha",
        root_path=str(alpha_root),
        design_md_path=str(alpha_root / "DESIGN.md"),
        lint_error_count=2,
    )
    second = db.upsert_recent_project(
        name="Beta",
        root_path=str(beta_root),
        design_md_path=str(beta_root / "DESIGN.md"),
        lint_error_count=0,
    )
    updated_first = db.upsert_recent_project(
        name="Alpha Renamed",
        root_path=str(alpha_root),
        design_md_path=str(alpha_root / "DESIGN.md"),
        lint_error_count=0,
    )

    assert updated_first.id == first.id
    projects = db.list_recent_projects(limit=10)
    assert [p.id for p in projects] == [first.id, second.id]
    assert projects[0].name == "Alpha Renamed"
    assert projects[0].lint_error_count == 0


def test_extraction_cache_roundtrip_and_clear(tmp_path: Path) -> None:
    """Extraction cache stores hex palette JSON by SHA-256 and clears cleanly."""
    db = StateDB(db_path=tmp_path / "state.db")

    db.upsert_extraction_cache(
        image_sha256="deadbeef",
        palette_json='[{"hex": "#086AD8", "ratio": 0.42}]',
    )
    cached = db.get_extraction_cache("deadbeef")
    assert cached is not None
    assert "#086AD8" in cached.palette_json

    db.clear_all()
    assert db.get_extraction_cache("deadbeef") is None
    assert db.list_recent_projects() == []

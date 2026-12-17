"""Lightweight SQLite state storage for recent projects and extraction cache."""

from __future__ import annotations

import sqlite3
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path

from pydantic import BaseModel

from radian_design.storage.paths import get_state_db_path

CURRENT_SCHEMA_VERSION = 2
EXTRACTION_CACHE_TTL_DAYS = 30


class RecentProject(BaseModel):
    """Represents a recently opened local DESIGN.md project."""

    id: str
    name: str
    root_path: str
    design_md_path: str
    last_opened_at: str
    lint_error_count: int = 0


class ExtractionCacheEntry(BaseModel):
    """Represents a cached Pillow hex palette extraction keyed by image SHA-256."""

    image_sha256: str
    palette_json: str
    created_at: str


class StateDB:
    """Manages local SQLite state.db with idempotent PRAGMA user_version migrations."""

    def __init__(self, db_path: Path | None = None) -> None:
        self.db_path = db_path or get_state_db_path()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_schema()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def schema_version(self) -> int:
        """Return the current SQLite PRAGMA user_version."""
        with self._connect() as conn:
            row = conn.execute("PRAGMA user_version").fetchone()
            return int(row[0]) if row else 0

    def _ensure_schema(self) -> None:
        with self._connect() as conn:
            version = int(conn.execute("PRAGMA user_version").fetchone()[0])
            if version >= CURRENT_SCHEMA_VERSION:
                return

            if version < 1:
                conn.executescript(
                    """
                    CREATE TABLE IF NOT EXISTS recent_projects (
                        id TEXT PRIMARY KEY,
                        name TEXT NOT NULL,
                        root_path TEXT UNIQUE NOT NULL,
                        design_md_path TEXT NOT NULL,
                        last_opened_at TEXT NOT NULL,
                        lint_error_count INTEGER NOT NULL DEFAULT 0
                    );

                    CREATE INDEX IF NOT EXISTS idx_recent_projects_last_opened
                        ON recent_projects (last_opened_at DESC);

                    CREATE TABLE IF NOT EXISTS extraction_cache (
                        image_sha256 TEXT PRIMARY KEY,
                        palette_json TEXT NOT NULL,
                        created_at TEXT NOT NULL
                    );

                    CREATE TABLE IF NOT EXISTS preview_cache (
                        cache_key TEXT PRIMARY KEY,
                        html TEXT NOT NULL,
                        created_at TEXT NOT NULL
                    );

                    PRAGMA user_version = 2;
                    """
                )
            elif version < 2:
                conn.executescript(
                    """
                    CREATE TABLE IF NOT EXISTS preview_cache (
                        cache_key TEXT PRIMARY KEY,
                        html TEXT NOT NULL,
                        created_at TEXT NOT NULL
                    );

                    PRAGMA user_version = 2;
                    """
                )

    def upsert_recent_project(
        self,
        *,
        name: str,
        root_path: str,
        design_md_path: str,
        lint_error_count: int = 0,
    ) -> RecentProject:
        """Insert or update a recent project entry ordered by last_opened_at."""
        now_iso = datetime.now(UTC).isoformat()
        with self._connect() as conn:
            existing = conn.execute(
                "SELECT id FROM recent_projects WHERE root_path = ?",
                (root_path,),
            ).fetchone()
            project_id = str(existing["id"]) if existing else str(uuid.uuid4())

            conn.execute(
                """
                INSERT INTO recent_projects (
                    id, name, root_path, design_md_path, last_opened_at, lint_error_count
                )
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(root_path) DO UPDATE SET
                    name = excluded.name,
                    design_md_path = excluded.design_md_path,
                    last_opened_at = excluded.last_opened_at,
                    lint_error_count = excluded.lint_error_count
                """,
                (project_id, name, root_path, design_md_path, now_iso, lint_error_count),
            )

        return RecentProject(
            id=project_id,
            name=name,
            root_path=root_path,
            design_md_path=design_md_path,
            last_opened_at=now_iso,
            lint_error_count=lint_error_count,
        )

    def list_recent_projects(self, limit: int = 10) -> list[RecentProject]:
        """Return up to `limit` most recently opened projects."""
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, name, root_path, design_md_path, last_opened_at, lint_error_count
                FROM recent_projects
                ORDER BY last_opened_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [RecentProject(**dict(row)) for row in rows]

    def upsert_extraction_cache(
        self, *, image_sha256: str, palette_json: str
    ) -> ExtractionCacheEntry:
        """Store or refresh extracted hex palette JSON for an image SHA-256."""
        now_iso = datetime.now(UTC).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO extraction_cache (image_sha256, palette_json, created_at)
                VALUES (?, ?, ?)
                ON CONFLICT(image_sha256) DO UPDATE SET
                    palette_json = excluded.palette_json,
                    created_at = excluded.created_at
                """,
                (image_sha256, palette_json, now_iso),
            )
        return ExtractionCacheEntry(
            image_sha256=image_sha256,
            palette_json=palette_json,
            created_at=now_iso,
        )

    def get_extraction_cache(self, image_sha256: str) -> ExtractionCacheEntry | None:
        """Retrieve a non-expired extraction cache entry, or None if missing/expired."""
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT image_sha256, palette_json, created_at
                FROM extraction_cache
                WHERE image_sha256 = ?
                """,
                (image_sha256,),
            ).fetchone()

            if row is None:
                return None

            created_at = datetime.fromisoformat(str(row["created_at"]))
            if datetime.now(UTC) - created_at > timedelta(days=EXTRACTION_CACHE_TTL_DAYS):
                conn.execute(
                    "DELETE FROM extraction_cache WHERE image_sha256 = ?",
                    (image_sha256,),
                )
                return None

        return ExtractionCacheEntry(**dict(row))

    def get_preview_cache(self, cache_key: str) -> str | None:
        """Retrieve cached HTML preview by key, or None if missing."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT html FROM preview_cache WHERE cache_key = ?",
                (cache_key,),
            ).fetchone()
        return str(row["html"]) if row else None

    def upsert_preview_cache(self, *, cache_key: str, html: str) -> None:
        """Store or update rendered HTML preview in local SQLite cache."""
        now_iso = datetime.now(UTC).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO preview_cache (cache_key, html, created_at)
                VALUES (?, ?, ?)
                ON CONFLICT(cache_key) DO UPDATE SET
                    html = excluded.html,
                    created_at = excluded.created_at
                """,
                (cache_key, html, now_iso),
            )

    def delete_recent_project(self, project_id: str) -> bool:
        """Delete a single project entry from recent_projects history by ID."""
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM recent_projects WHERE id = ?", (project_id,))
            return cur.rowcount > 0

    def clear_all(self) -> None:
        """Remove all recent project history and cached extractions/previews."""
        with self._connect() as conn:
            conn.execute("DELETE FROM recent_projects")
            conn.execute("DELETE FROM extraction_cache")
            conn.execute("DELETE FROM preview_cache")

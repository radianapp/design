"""Contract and rendering tests for the 5 Specimen Canvas case studies & stress-test modes."""

from __future__ import annotations

from pathlib import Path

import httpx
import pytest

from radian_design.storage.state_db import StateDB
from radian_design.studio.app import create_studio_app

STATIC_DIR = Path(__file__).resolve().parent.parent / "src" / "radian_design" / "studio" / "static"


def test_specimen_assets_define_all_case_studies_and_stress_modes() -> None:
    """TC-06 & TC-07: specimens.js and index.html define all 5 case studies and 4 stress modes."""
    index_html = (STATIC_DIR / "index.html").read_text(encoding="utf-8")
    specimens_js = (STATIC_DIR / "specimens.js").read_text(encoding="utf-8")
    studio_css = (STATIC_DIR / "studio.css").read_text(encoding="utf-8")

    assert "/static/specimens.js" in index_html

    for case_id in ("token-sheet", "saas-dashboard", "auth-form", "landing-page", "e-commerce"):
        assert case_id in index_html
        assert case_id in specimens_js

    for stress_mode in ("overflow", "empty", "error"):
        assert stress_mode in index_html
        assert stress_mode in specimens_js
    assert "normal" in index_html

    # Ensure 390px mobile containment rules exist to prevent horizontal overflow
    assert "viewport-390" in studio_css
    assert "overflow-wrap" in studio_css or "word-break" in studio_css


@pytest.mark.anyio
async def test_studio_serves_specimens_js_and_full_css_variables(tmp_path: Path) -> None:
    """Studio serves /static/specimens.js and emits all semantic CSS variables."""
    db = StateDB(db_path=tmp_path / "state.db")
    app = create_studio_app(state_db=db, config_path=tmp_path / "config.toml")
    transport = httpx.ASGITransport(app=app)

    async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8420") as client:
        js_resp = await client.get("/static/specimens.js")
        assert js_resp.status_code == 200
        assert "renderSpecimenCase" in js_resp.text

        ramp_resp = await client.post(
            "/api/tokens/oklch-ramp",
            json={"primary_hex": "#086AD8", "neutral_hex": "#64748B"},
        )
        assert ramp_resp.status_code == 200
        css_vars = ramp_resp.json()["css_variables"]
        for var_name in (
            "--color-primary",
            "--color-on-primary",
            "--color-surface",
            "--color-on-surface",
            "--color-background",
            "--color-border",
            "--color-error",
            "--radius-md",
            "--font-sans",
        ):
            assert var_name in css_vars

"""Integration tests for the Local Web Studio FastAPI server and API endpoints."""

from __future__ import annotations

import io
from pathlib import Path

import httpx
import pytest
from PIL import Image, ImageDraw

from radian_design.storage.state_db import StateDB
from radian_design.studio.app import create_studio_app


def _make_png_bytes() -> bytes:
    img = Image.new("RGB", (64, 64), (248, 250, 252))
    draw = ImageDraw.Draw(img)
    draw.rectangle([8, 8, 56, 30], fill=(8, 106, 216))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


@pytest.fixture
def studio_client(tmp_path: Path, monkeypatch):
    """Create an async httpx client bound to an isolated Studio app instance."""
    monkeypatch.setenv("RADIAN_DESIGN_CONFIG_DIR", str(tmp_path / "config"))
    monkeypatch.setenv("RADIAN_DESIGN_DATA_DIR", str(tmp_path / "data"))
    db = StateDB(db_path=tmp_path / "data" / "state.db")
    app = create_studio_app(state_db=db, config_path=tmp_path / "config" / "config.toml")
    transport = httpx.ASGITransport(app=app)
    return httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8420")


@pytest.mark.anyio
async def test_studio_serves_html_and_presets(studio_client: httpx.AsyncClient) -> None:
    """GET / serves Studio HTML and /api/projects/recent returns curated presets."""
    async with studio_client as client:
        html_resp = await client.get("/")
        assert html_resp.status_code == 200
        assert "Radian Design" in html_resp.text
        assert "SCR-01" in html_resp.text or "Start a Design System" in html_resp.text

        recent_resp = await client.get("/api/projects/recent")
        assert recent_resp.status_code == 200
        payload = recent_resp.json()
        assert len(payload["presets"]) >= 4


@pytest.mark.anyio
async def test_oklch_ramp_and_two_way_live_sync(studio_client: httpx.AsyncClient) -> None:
    """TC-08: Generating OKLCH ramp and updating Markdown syncs CSS variables."""
    async with studio_client as client:
        ramp_resp = await client.post(
            "/api/tokens/oklch-ramp",
            json={"primary_hex": "#086AD8", "neutral_hex": "#64748B", "name": "Nusantara"},
        )
        assert ramp_resp.status_code == 200
        data = ramp_resp.json()
        assert data["design"]["name"] == "Nusantara"
        assert data["lint_report"]["error_count"] == 0
        assert "--color-primary:" in data["css_variables"]

        updated_md = data["markdown"].replace("md: 8px", "md: 16px")
        sync_resp = await client.put(
            "/api/projects/current",
            json={"markdown": updated_md},
        )
        assert sync_resp.status_code == 200
        sync_data = sync_resp.json()
        assert sync_data["design"]["tokens"]["radius"]["md"] == "16px"
        assert "--radius-md: 16px;" in sync_data["css_variables"]


@pytest.mark.anyio
async def test_auto_fix_and_export_endpoint(
    studio_client: httpx.AsyncClient, tmp_path: Path
) -> None:
    """TC-05 & TC-09: Auto-fix resolves contrast error and export writes clean files."""
    export_dir = tmp_path / "exported_project"
    export_dir.mkdir()

    async with studio_client as client:
        open_resp = await client.post(
            "/api/projects/open",
            json={"preset_id": "nusantara-saas"},
        )
        assert open_resp.status_code == 200
        design = open_resp.json()["design"]
        design["colors"]["light"]["on_surface"] = "#94A3B8"
        design["colors"]["light"]["surface"] = "#FFFFFF"

        put_resp = await client.put("/api/projects/current", json={"design": design})
        assert put_resp.status_code == 200
        assert put_resp.json()["lint_report"]["error_count"] >= 1

        fix_resp = await client.post("/api/tokens/auto-fix")
        assert fix_resp.status_code == 200
        assert fix_resp.json()["lint_report"]["error_count"] == 0

        export_resp = await client.post(
            "/api/export",
            json={
                "target_dir": str(export_dir),
                "formats": ["design-md", "theme.css", "tailwind", "dasa-ui", "tokens.json"],
            },
        )
        assert export_resp.status_code == 200
        written = export_resp.json()["written_files"]
        assert len(written) == 5
        assert (export_dir / "DESIGN.md").exists()
        assert (export_dir / "dasa-ui-tokens.css").exists()


@pytest.mark.anyio
async def test_image_extract_and_settings_endpoints(studio_client: httpx.AsyncClient) -> None:
    """Settings BYOK/Ollama save cleanly and image extract returns WCAG-safe palette."""
    async with studio_client as client:
        put_cfg = await client.put(
            "/api/settings",
            json={
                "ai_provider": "ollama",
                "ai_model": "qwen2.5vl",
                "ollama_base_url": "http://127.0.0.1:9",
                "api_key_ref": "",
                "default_theme": "light",
            },
        )
        assert put_cfg.status_code == 200

        files = {"file": ("ui.png", _make_png_bytes(), "image/png")}
        ext_resp = await client.post("/api/extract/image", files=files)
        assert ext_resp.status_code == 200
        payload = ext_resp.json()
        assert payload["used_vision_ai"] is False
        assert payload["ai_error"] is not None
        assert payload["lint_report"]["error_count"] == 0

        test_resp = await client.post(
            "/api/settings/test",
            json={
                "ai_provider": "openai",
                "ai_model": "gpt-4o-mini",
                "ollama_base_url": "http://127.0.0.1:11434",
                "api_key_ref": "",
                "default_theme": "light",
            },
        )
        assert test_resp.status_code == 200
        test_data = test_resp.json()
        assert test_data["valid"] is False
        assert test_data["models"] == []

        fonts_resp = await client.get("/api/fonts/google")
        assert fonts_resp.status_code == 200
        fonts_data = fonts_resp.json()
        assert fonts_data["count"] >= 10
        assert any(f["family"] == "Inter" for f in fonts_data["fonts"])

        prompt_resp = await client.post(
            "/api/ai/generate-prompt",
            json={"case_study": "landing-page", "mode": "light"},
        )
        assert prompt_resp.status_code == 200
        prompt_data = prompt_resp.json()
        assert "DESIGN.md" in prompt_data["prompt"]

        preview_resp = await client.get("/preview?mode=light")
        assert preview_resp.status_code == 200
        assert "Live DESIGN.md Preview" in preview_resp.text

        ai_preview_resp = await client.post(
            "/api/ai/live-preview",
            json={"case_study": "landing-page", "mode": "light"},
        )
        assert ai_preview_resp.status_code == 200
        assert "<html" in ai_preview_resp.json()["html"].lower()

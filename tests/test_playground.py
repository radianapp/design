"""Smoke tests for the 100% client-side Static Web Playground."""

from __future__ import annotations

from pathlib import Path

PLAYGROUND_DIR = Path(__file__).resolve().parent.parent / "playground"


def test_playground_assets_exist_and_are_fully_client_side() -> None:
    """TC-10: playground/ works offline without backend API calls or secrets."""
    index_html = (PLAYGROUND_DIR / "index.html").read_text(encoding="utf-8")
    styles_css = (PLAYGROUND_DIR / "styles.css").read_text(encoding="utf-8")
    app_js = (PLAYGROUND_DIR / "app.js").read_text(encoding="utf-8")

    assert "uv tool install radian-design" in index_html
    assert "Copy CSS" in index_html
    assert "Download DESIGN.md" in index_html
    assert 'src="app.js"' in index_html
    assert 'href="styles.css"' in index_html

    # Zero backend API calls or secret keys
    assert "/api/" not in app_js
    assert "OPENAI_API_KEY" not in app_js

    # Client-side WCAG math, CSS & DESIGN.md generators, and 5 specimen tabs
    assert "contrastRatio" in app_js
    assert "generateDesignMd" in app_js
    assert "generateThemeCss" in app_js
    for case_id in ("token-sheet", "saas-dashboard", "auth-form", "landing-page", "e-commerce"):
        assert case_id in index_html
    assert "viewport-390" in styles_css

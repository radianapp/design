"""Smoke tests for the separated Static Landing Page and Client-Side Web Playground."""

from __future__ import annotations

from pathlib import Path

PLAYGROUND_DIR = Path(__file__).resolve().parent.parent / "playground"


def test_landing_page_and_playground_assets_exist_and_are_client_side() -> None:
    """TC-10: playground/index.html is the bilingual landing page; playground.html is the app."""
    landing_html = (PLAYGROUND_DIR / "index.html").read_text(encoding="utf-8")
    pg_html = (PLAYGROUND_DIR / "playground.html").read_text(encoding="utf-8")
    styles_css = (PLAYGROUND_DIR / "styles.css").read_text(encoding="utf-8")
    app_js = (PLAYGROUND_DIR / "app.js").read_text(encoding="utf-8")

    assert "https://github.com/radianapp/design.git" in landing_html
    assert "https://design.radian.web.id" in landing_html
    assert "playground.html" in landing_html
    assert "uv tool install ." in landing_html
    assert 'data-i18n="hero_title"' in landing_html

    assert "uv tool install radian-design" in pg_html
    assert "Copy CSS" in pg_html
    assert "Download DESIGN.md" in pg_html
    assert 'src="app.js"' in pg_html
    assert 'href="styles.css"' in pg_html

    # Zero backend API calls or secret keys
    assert "/api/" not in app_js
    assert "OPENAI_API_KEY" not in app_js

    assert "contrastRatio" in app_js
    assert "generateDesignMd" in app_js
    assert "generateThemeCss" in app_js
    for case_id in ("token-sheet", "saas-dashboard", "auth-form", "landing-page", "e-commerce"):
        assert case_id in pg_html
    assert "viewport-390" in styles_css

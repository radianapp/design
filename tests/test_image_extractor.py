"""Unit and integration tests for Image-to-DESIGN.md hybrid pipeline."""

from __future__ import annotations

import io
import json
from pathlib import Path

import httpx
from PIL import Image, ImageDraw

from radian_design.extractor.palette import extract_palette_from_bytes
from radian_design.extractor.pipeline import extract_design_from_image
from radian_design.extractor.vision_client import VisionClient
from radian_design.oklch.wcag import audit_palette_contrast
from radian_design.storage.config import GlobalConfig
from radian_design.storage.state_db import StateDB


def _make_synthetic_ui_png(primary: tuple[int, int, int] = (8, 106, 216)) -> bytes:
    img = Image.new("RGB", (120, 120), (248, 250, 252))
    draw = ImageDraw.Draw(img)
    draw.rectangle([10, 10, 110, 45], fill=primary)
    draw.rectangle([10, 55, 110, 110], fill=(15, 23, 42))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _make_monochrome_png() -> bytes:
    img = Image.new("RGB", (80, 80), (140, 140, 140))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_pillow_extraction_and_sha256_cache(tmp_path: Path) -> None:
    """Pillow extracts dominant hex swatches and caches only hex palette by SHA-256."""
    db = StateDB(db_path=tmp_path / "state.db")
    png_bytes = _make_synthetic_ui_png()

    first = extract_palette_from_bytes(png_bytes, state_db=db)
    assert not first.from_cache
    assert not first.is_monochrome
    assert len(first.swatches) >= 2
    assert sum(s.area_ratio for s in first.swatches) > 0.95

    second = extract_palette_from_bytes(png_bytes, state_db=db)
    assert second.from_cache
    assert second.image_sha256 == first.image_sha256
    assert second.primary_hex == first.primary_hex


def test_monochrome_image_triggers_warning_and_wcag_fallback(tmp_path: Path) -> None:
    """Edge case: monochrome/blurry image produces warning and WCAG-compliant fallback."""
    db = StateDB(db_path=tmp_path / "state.db")
    mono_bytes = _make_monochrome_png()

    palette = extract_palette_from_bytes(mono_bytes, state_db=db)
    assert palette.is_monochrome
    assert len(palette.warnings) >= 1

    outcome = extract_design_from_image(
        mono_bytes,
        config=GlobalConfig(ai_provider="ollama"),
        state_db=db,
        vision_client=VisionClient(
            config=GlobalConfig(ai_provider="ollama"),
            http_client=httpx.Client(
                transport=httpx.MockTransport(
                    lambda req: httpx.Response(503, json={"error": "offline"})
                )
            ),
        ),
    )
    scores = audit_palette_contrast(outcome.design.colors)
    assert all(score.passes_aa for score in scores)


def test_hybrid_pipeline_success_with_mock_ollama(tmp_path: Path) -> None:
    """TC-04: Vision AI enriches metadata while preserving Pillow-derived WCAG palette."""
    db = StateDB(db_path=tmp_path / "state.db")
    png_bytes = _make_synthetic_ui_png()

    ai_payload = {
        "name": "Nusantara Cloud",
        "atmosphere": "Crisp enterprise dashboard with high-contrast navy surfaces.",
        "font_sans": "Plus Jakarta Sans, sans-serif",
        "font_mono": "JetBrains Mono, monospace",
        "dos": ["Keep primary CTA high contrast."],
        "donts": ["Avoid low-contrast muted labels."],
    }

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/chat"
        return httpx.Response(
            200,
            json={"message": {"content": json.dumps(ai_payload)}},
        )

    config = GlobalConfig(ai_provider="ollama", ai_model="qwen2.5vl")
    client = VisionClient(
        config=config,
        http_client=httpx.Client(transport=httpx.MockTransport(handler)),
    )

    outcome = extract_design_from_image(
        png_bytes,
        config=config,
        state_db=db,
        vision_client=client,
    )

    assert outcome.used_vision_ai is True
    assert outcome.ai_error is None
    assert outcome.design.name == "Nusantara Cloud"
    assert "Crisp enterprise dashboard" in outcome.design.atmosphere
    assert outcome.design.typography.font_sans == "Plus Jakarta Sans, sans-serif"
    assert all(s.passes_aa for s in audit_palette_contrast(outcome.design.colors))


def test_hybrid_pipeline_invalid_api_key_falls_back_gracefully(
    tmp_path: Path, monkeypatch
) -> None:
    """TC-04 negative: Invalid OpenAI key returns clear error and keeps Pillow palette."""
    db = StateDB(db_path=tmp_path / "state.db")
    png_bytes = _make_synthetic_ui_png()
    monkeypatch.setenv("OPENAI_API_KEY", "sk-invalid-test")

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"error": {"message": "Incorrect API key"}})

    config = GlobalConfig(
        ai_provider="openai",
        ai_model="gpt-4o-mini",
        api_key_ref="OPENAI_API_KEY",
    )
    client = VisionClient(
        config=config,
        http_client=httpx.Client(transport=httpx.MockTransport(handler)),
    )

    outcome = extract_design_from_image(
        png_bytes,
        config=config,
        state_db=db,
        vision_client=client,
    )

    assert outcome.used_vision_ai is False
    assert outcome.ai_error is not None
    assert "401" in outcome.ai_error or "invalid" in outcome.ai_error.lower()
    assert len(outcome.palette.swatches) >= 2
    assert all(s.passes_aa for s in audit_palette_contrast(outcome.design.colors))


def test_validate_and_list_models_openai_and_missing_key(monkeypatch) -> None:
    """validate_and_list_models verifies BYOK key and returns available vision models."""
    cfg = GlobalConfig(
        ai_provider="openai",
        ai_model="gpt-4o-mini",
        api_key_ref="OPENAI_API_KEY",
    )
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    ok_missing, models_missing, msg_missing = VisionClient(config=cfg).validate_and_list_models()
    assert ok_missing is False
    assert models_missing == []
    assert "OPENAI_API_KEY" in msg_missing

    monkeypatch.setenv("OPENAI_API_KEY", "sk-valid-mock")

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/models"
        return httpx.Response(
            200,
            json={"data": [{"id": "gpt-4o"}, {"id": "gpt-4o-mini"}, {"id": "text-embedding-3"}]},
        )

    client = VisionClient(
        config=cfg,
        http_client=httpx.Client(transport=httpx.MockTransport(handler)),
    )
    ok, models, msg = client.validate_and_list_models()
    assert ok is True
    assert "gpt-4o" in models
    assert "gpt-4o-mini" in models
    assert "valid" in msg.lower()


def test_openai_compatible_custom_base_url_and_direct_api_key() -> None:
    """Custom OpenAI-compatible Base URL (e.g. Ollama /v1 or LiteLLM) works with direct key."""
    cfg = GlobalConfig(
        ai_provider="openai",
        ai_model="gemma4",
        openai_base_url="https://llm.dasa.my.id",
        api_key="sk-custom-key",
    )

    def handler(request: httpx.Request) -> httpx.Response:
        assert str(request.url) == "https://llm.dasa.my.id/v1/models"
        assert request.headers["Authorization"] == "Bearer sk-custom-key"
        return httpx.Response(200, json={"data": [{"id": "gemma4"}]})

    client = VisionClient(
        config=cfg,
        http_client=httpx.Client(transport=httpx.MockTransport(handler)),
    )
    ok, models, _ = client.validate_and_list_models()
    assert ok is True
    assert models == ["gemma4"]

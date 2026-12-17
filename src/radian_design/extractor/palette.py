"""Deterministic Pillow dominant hex & area ratio extraction with SHA-256 cache."""

from __future__ import annotations

import hashlib
import io
import json
from typing import Literal

from PIL import Image
from pydantic import BaseModel, Field

from radian_design.core.colors import rgb_to_hex, rgb_to_oklch
from radian_design.storage.state_db import StateDB

ACCENT_CHROMA_THRESHOLD = 0.04
FALLBACK_PRIMARY_HEX = "#086AD8"
FALLBACK_NEUTRAL_HEX = "#64748B"


class ExtractedSwatch(BaseModel):
    """Single quantized color swatch extracted deterministically from an image."""

    hex: str
    area_ratio: float
    role_hint: Literal["neutral", "accent"]
    chroma: float
    lightness: float


class PaletteExtractionResult(BaseModel):
    """Deterministic palette summary for an uploaded UI screenshot."""

    image_sha256: str
    swatches: list[ExtractedSwatch] = Field(default_factory=list)
    primary_hex: str
    neutral_hex: str
    is_monochrome: bool = False
    warnings: list[str] = Field(default_factory=list)
    from_cache: bool = False


def _build_result_from_swatches(
    *,
    image_sha256: str,
    swatches: list[ExtractedSwatch],
    from_cache: bool,
) -> PaletteExtractionResult:
    warnings: list[str] = []
    accents = [s for s in swatches if s.role_hint == "accent"]
    neutrals = [s for s in swatches if s.role_hint == "neutral"]

    is_monochrome = len(accents) == 0 or len(swatches) <= 1
    if is_monochrome:
        warnings.append(
            "Image appears monochrome or low-saturation; applied accessible fallback primary."
        )

    primary_hex = (
        max(accents, key=lambda s: s.area_ratio * (1.0 + s.chroma * 4.0)).hex
        if accents
        else FALLBACK_PRIMARY_HEX
    )

    mid_neutrals = [s for s in neutrals if 0.25 <= s.lightness <= 0.75]
    if mid_neutrals:
        neutral_hex = max(mid_neutrals, key=lambda s: s.area_ratio).hex
    elif neutrals:
        neutral_hex = neutrals[0].hex
    else:
        neutral_hex = FALLBACK_NEUTRAL_HEX

    return PaletteExtractionResult(
        image_sha256=image_sha256,
        swatches=swatches,
        primary_hex=primary_hex,
        neutral_hex=neutral_hex,
        is_monochrome=is_monochrome,
        warnings=warnings,
        from_cache=from_cache,
    )


def extract_palette_from_bytes(
    image_bytes: bytes,
    *,
    state_db: StateDB | None = None,
    max_colors: int = 8,
) -> PaletteExtractionResult:
    """Extract dominant hex swatches and area ratios from image bytes via Pillow."""
    if not image_bytes:
        raise ValueError("Image payload is empty.")

    image_sha256 = hashlib.sha256(image_bytes).hexdigest()

    if state_db is not None:
        cached = state_db.get_extraction_cache(image_sha256)
        if cached is not None:
            raw_list = json.loads(cached.palette_json)
            swatches = [ExtractedSwatch.model_validate(item) for item in raw_list]
            return _build_result_from_swatches(
                image_sha256=image_sha256,
                swatches=swatches,
                from_cache=True,
            )

    with Image.open(io.BytesIO(image_bytes)) as img:
        rgb_img = img.convert("RGB")
        rgb_img.thumbnail((256, 256))
        quantized = rgb_img.quantize(colors=max_colors, method=Image.Quantize.MEDIANCUT)
        raw_palette = quantized.getpalette() or []
        color_counts = quantized.getcolors() or []

    total_pixels = sum(count for count, _ in color_counts) or 1
    swatches: list[ExtractedSwatch] = []

    for count, palette_idx in sorted(color_counts, key=lambda pair: pair[0], reverse=True):
        base = int(palette_idx) * 3
        if base + 2 >= len(raw_palette):
            continue
        r, g, b = raw_palette[base], raw_palette[base + 1], raw_palette[base + 2]
        ok_l, chroma, _ = rgb_to_oklch(r, g, b)
        role_hint: Literal["neutral", "accent"] = (
            "accent" if chroma >= ACCENT_CHROMA_THRESHOLD else "neutral"
        )
        swatches.append(
            ExtractedSwatch(
                hex=rgb_to_hex(r, g, b),
                area_ratio=round(count / total_pixels, 4),
                role_hint=role_hint,
                chroma=chroma,
                lightness=ok_l,
            )
        )

    if state_db is not None and swatches:
        serialized = json.dumps([s.model_dump(mode="json") for s in swatches])
        state_db.upsert_extraction_cache(image_sha256=image_sha256, palette_json=serialized)

    return _build_result_from_swatches(
        image_sha256=image_sha256,
        swatches=swatches,
        from_cache=False,
    )

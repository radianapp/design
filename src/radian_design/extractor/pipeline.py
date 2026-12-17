"""Hybrid Image-to-DESIGN.md orchestration pipeline with WCAG-safe fallback."""

from __future__ import annotations

from pydantic import BaseModel, Field

from radian_design.core.models import CanonicalDesignSystem, DosAndDonts, TypographyScale
from radian_design.extractor.palette import PaletteExtractionResult, extract_palette_from_bytes
from radian_design.extractor.vision_client import VisionClient, VisionExtractionError
from radian_design.oklch.ramp import generate_oklch_ramp
from radian_design.storage.config import GlobalConfig, load_config
from radian_design.storage.state_db import StateDB


class ImageExtractionOutcome(BaseModel):
    """Combined result of deterministic Pillow extraction and optional Vision AI."""

    design: CanonicalDesignSystem
    palette: PaletteExtractionResult
    used_vision_ai: bool = False
    ai_error: str | None = None
    warnings: list[str] = Field(default_factory=list)


def extract_design_from_image(
    image_bytes: bytes,
    *,
    config: GlobalConfig | None = None,
    state_db: StateDB | None = None,
    vision_client: VisionClient | None = None,
) -> ImageExtractionOutcome:
    """Run Pillow hex extraction first, then enrich via Vision AI with safe fallback."""
    palette = extract_palette_from_bytes(image_bytes, state_db=state_db)
    ramp = generate_oklch_ramp(palette.primary_hex, palette.neutral_hex)

    design = CanonicalDesignSystem.default_preset(name="Extracted Design System")
    design.colors = ramp.palette
    design.atmosphere = (
        f"Extracted from UI reference (primary {palette.primary_hex}, "
        f"neutral {palette.neutral_hex})."
    )

    warnings = list(palette.warnings)
    active_config = config or load_config()
    client = vision_client or VisionClient(config=active_config)

    try:
        metadata = client.analyze(image_bytes, palette)
    except VisionExtractionError as exc:
        return ImageExtractionOutcome(
            design=design,
            palette=palette,
            used_vision_ai=False,
            ai_error=str(exc),
            warnings=warnings,
        )

    design.name = metadata.name or design.name
    if metadata.atmosphere:
        design.atmosphere = metadata.atmosphere
    design.typography = TypographyScale(
        font_sans=metadata.font_sans or design.typography.font_sans,
        font_mono=metadata.font_mono or design.typography.font_mono,
    )
    if metadata.dos or metadata.donts:
        design.guidelines = DosAndDonts(
            dos=metadata.dos or design.guidelines.dos,
            donts=metadata.donts or design.guidelines.donts,
        )

    return ImageExtractionOutcome(
        design=design,
        palette=palette,
        used_vision_ai=True,
        ai_error=None,
        warnings=warnings,
    )

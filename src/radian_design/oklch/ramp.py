"""Deterministic OKLCH semantic palette ramp generator (Light & Dark modes)."""

from __future__ import annotations

from pydantic import BaseModel

from radian_design.core.colors import hex_to_rgb_tuple, normalize_hex, rgb_to_oklch
from radian_design.core.models import ColorPalette, SemanticColorTokens
from radian_design.oklch.math import contrast_ratio, oklch_to_hex
from radian_design.oklch.wcag import (
    WCAG_AA_NORMAL,
    ContrastPairScore,
    audit_palette_contrast,
    auto_fix_lightness,
)


class RampResult(BaseModel):
    """Generated Light & Dark semantic palette alongside WCAG contrast scores."""

    palette: ColorPalette
    contrast_scores: list[ContrastPairScore]


def _pick_on_color(bg_hex: str) -> str:
    white_ratio = contrast_ratio("#FFFFFF", bg_hex)
    dark_ratio = contrast_ratio("#0F172A", bg_hex)
    if white_ratio >= dark_ratio and white_ratio >= WCAG_AA_NORMAL:
        return "#FFFFFF"
    if dark_ratio >= WCAG_AA_NORMAL:
        return "#0F172A"
    return auto_fix_lightness("#FFFFFF" if white_ratio >= dark_ratio else "#0F172A", bg_hex)


def generate_oklch_ramp(
    primary_hex: str,
    neutral_hex: str = "#64748B",
) -> RampResult:
    """Generate >= 12 accessible Light & Dark semantic tokens from 1 primary + 1 neutral hex."""
    p_norm = normalize_hex(primary_hex)
    n_norm = normalize_hex(neutral_hex)

    _, p_c, p_h = rgb_to_oklch(*hex_to_rgb_tuple(p_norm))
    _, n_c, n_h = rgb_to_oklch(*hex_to_rgb_tuple(n_norm))

    neutral_chroma = min(n_c, 0.03)
    primary_chroma = max(p_c, 0.10)

    # Light mode ramp
    light_surface = oklch_to_hex(0.99, min(neutral_chroma, 0.008), n_h)
    light_primary = auto_fix_lightness(p_norm, light_surface, target_ratio=WCAG_AA_NORMAL)
    light_secondary = auto_fix_lightness(
        oklch_to_hex(0.46, neutral_chroma, n_h),
        light_surface,
        target_ratio=WCAG_AA_NORMAL,
    )
    light_error = auto_fix_lightness("#DC2626", light_surface, target_ratio=WCAG_AA_NORMAL)

    light = SemanticColorTokens(
        primary=light_primary,
        on_primary=_pick_on_color(light_primary),
        secondary=light_secondary,
        on_secondary=_pick_on_color(light_secondary),
        surface=light_surface,
        on_surface=oklch_to_hex(0.18, min(neutral_chroma, 0.02), n_h),
        surface_variant=oklch_to_hex(0.95, min(neutral_chroma, 0.015), n_h),
        on_surface_variant=oklch_to_hex(0.36, neutral_chroma, n_h),
        background=oklch_to_hex(0.975, min(neutral_chroma, 0.01), n_h),
        on_background=oklch_to_hex(0.18, min(neutral_chroma, 0.02), n_h),
        border=oklch_to_hex(0.84, min(neutral_chroma, 0.02), n_h),
        error=light_error,
        on_error=_pick_on_color(light_error),
        success=auto_fix_lightness("#15803D", light_surface, target_ratio=WCAG_AA_NORMAL),
        warning=auto_fix_lightness("#B45309", light_surface, target_ratio=WCAG_AA_NORMAL),
        info=auto_fix_lightness("#0369A1", light_surface, target_ratio=WCAG_AA_NORMAL),
    )

    # Dark mode ramp
    dark_surface = oklch_to_hex(0.18, min(neutral_chroma, 0.02), n_h)
    dark_primary = auto_fix_lightness(
        oklch_to_hex(0.74, min(primary_chroma, 0.16), p_h),
        dark_surface,
        target_ratio=WCAG_AA_NORMAL,
    )
    dark_secondary = auto_fix_lightness(
        oklch_to_hex(0.70, neutral_chroma, n_h),
        dark_surface,
        target_ratio=WCAG_AA_NORMAL,
    )
    dark_error = auto_fix_lightness("#F87171", dark_surface, target_ratio=WCAG_AA_NORMAL)

    dark = SemanticColorTokens(
        primary=dark_primary,
        on_primary=_pick_on_color(dark_primary),
        secondary=dark_secondary,
        on_secondary=_pick_on_color(dark_secondary),
        surface=dark_surface,
        on_surface=oklch_to_hex(0.96, min(neutral_chroma, 0.01), n_h),
        surface_variant=oklch_to_hex(0.24, min(neutral_chroma, 0.02), n_h),
        on_surface_variant=oklch_to_hex(0.82, min(neutral_chroma, 0.015), n_h),
        background=oklch_to_hex(0.14, min(neutral_chroma, 0.02), n_h),
        on_background=oklch_to_hex(0.96, min(neutral_chroma, 0.01), n_h),
        border=oklch_to_hex(0.34, min(neutral_chroma, 0.02), n_h),
        error=dark_error,
        on_error=_pick_on_color(dark_error),
        success=auto_fix_lightness("#4ADE80", dark_surface, target_ratio=WCAG_AA_NORMAL),
        warning=auto_fix_lightness("#FBBF24", dark_surface, target_ratio=WCAG_AA_NORMAL),
        info=auto_fix_lightness("#38BDF8", dark_surface, target_ratio=WCAG_AA_NORMAL),
    )

    palette = ColorPalette(light=light, dark=dark)
    scores = audit_palette_contrast(palette)
    return RampResult(palette=palette, contrast_scores=scores)

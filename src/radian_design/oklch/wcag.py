"""WCAG 2.1 contrast auditing and OKLCH lightness auto-fix utilities."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel

from radian_design.core.colors import hex_to_rgb_tuple, normalize_hex, rgb_to_oklch
from radian_design.core.models import ColorPalette
from radian_design.oklch.math import contrast_ratio, oklch_to_hex, relative_luminance

WCAG_AA_NORMAL = 4.5
WCAG_AAA_NORMAL = 7.0

CONTRAST_PAIRS: tuple[tuple[str, str], ...] = (
    ("on_primary", "primary"),
    ("on_secondary", "secondary"),
    ("on_surface", "surface"),
    ("on_surface_variant", "surface_variant"),
    ("on_background", "background"),
    ("on_error", "error"),
    ("primary", "surface"),
)


class ContrastPairScore(BaseModel):
    """WCAG contrast evaluation for a semantic foreground/background token pair."""

    mode: Literal["light", "dark"]
    fg_role: str
    bg_role: str
    fg_hex: str
    bg_hex: str
    ratio: float
    passes_aa: bool
    passes_aaa: bool


def audit_palette_contrast(palette: ColorPalette) -> list[ContrastPairScore]:
    """Evaluate WCAG AA/AAA contrast for all semantic pairs in Light and Dark modes."""
    scores: list[ContrastPairScore] = []
    for mode_name, tokens in (("light", palette.light), ("dark", palette.dark)):
        dump = tokens.model_dump()
        for fg_role, bg_role in CONTRAST_PAIRS:
            fg_hex = dump[fg_role]
            bg_hex = dump[bg_role]
            ratio = contrast_ratio(fg_hex, bg_hex)
            scores.append(
                ContrastPairScore(
                    mode=mode_name,  # type: ignore[arg-type]
                    fg_role=fg_role,
                    bg_role=bg_role,
                    fg_hex=fg_hex,
                    bg_hex=bg_hex,
                    ratio=ratio,
                    passes_aa=ratio >= WCAG_AA_NORMAL,
                    passes_aaa=ratio >= WCAG_AAA_NORMAL,
                )
            )
    return scores


def auto_fix_lightness(
    fg_hex: str,
    bg_hex: str,
    target_ratio: float = WCAG_AA_NORMAL,
) -> str:
    """Adjust foreground OKLCH lightness deterministically until contrast >= `target_ratio`."""
    fg_norm = normalize_hex(fg_hex)
    bg_norm = normalize_hex(bg_hex)

    if contrast_ratio(fg_norm, bg_norm) >= target_ratio:
        return fg_norm

    r, g, b = hex_to_rgb_tuple(fg_norm)
    ok_l, chroma, hue = rgb_to_oklch(r, g, b)
    bg_lum = relative_luminance(bg_norm)

    # Prefer darkening on light backgrounds and lightening on dark backgrounds.
    directions = (0.0, 1.0) if bg_lum > 0.179 else (1.0, 0.0)

    for target_l in directions:
        extreme_hex = oklch_to_hex(target_l, chroma, hue)
        if contrast_ratio(extreme_hex, bg_norm) < target_ratio:
            continue

        low_l, high_l = (target_l, ok_l) if target_l < ok_l else (ok_l, target_l)
        best_hex = extreme_hex

        for _ in range(24):
            mid_l = (low_l + high_l) / 2.0
            candidate = oklch_to_hex(mid_l, chroma, hue)
            if contrast_ratio(candidate, bg_norm) >= target_ratio:
                best_hex = candidate
                # Move closer to original lightness while keeping >= target_ratio
                if target_l < ok_l:
                    low_l = mid_l
                else:
                    high_l = mid_l
            else:
                if target_l < ok_l:
                    high_l = mid_l
                else:
                    low_l = mid_l

        return best_hex

    # Absolute fallback if extreme chroma prevents reaching target_ratio
    return "#000000" if bg_lum > 0.179 else "#FFFFFF"

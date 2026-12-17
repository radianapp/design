"""Pure-Python OKLCH <-> sRGB conversion and WCAG 2.1 contrast mathematics."""

from __future__ import annotations

import math

from radian_design.core.colors import (
    hex_to_rgb_tuple,
    normalize_hex,
    rgb_to_hex,
    rgb_to_oklch,
)


def _linear_to_srgb_float(linear: float) -> float:
    clamped = max(0.0, min(1.0, linear))
    if clamped <= 0.0031308:
        return 12.92 * clamped
    return 1.055 * (clamped ** (1.0 / 2.4)) - 0.055


def _oklch_to_linear_srgb(ok_l: float, chroma: float, hue: float) -> tuple[float, float, float]:
    hue_rad = math.radians(hue)
    ok_a = chroma * math.cos(hue_rad)
    ok_b = chroma * math.sin(hue_rad)

    l_ = ok_l + 0.3963377774 * ok_a + 0.2158037573 * ok_b
    m_ = ok_l - 0.1055613458 * ok_a - 0.0638541728 * ok_b
    s_ = ok_l - 0.0894841775 * ok_a - 1.2914855480 * ok_b

    l_lms = l_**3
    m_lms = m_**3
    s_lms = s_**3

    lr = +4.0767416621 * l_lms - 3.3077115913 * m_lms + 0.2309699292 * s_lms
    lg = -1.2684380046 * l_lms + 2.6097574011 * m_lms - 0.3413193965 * s_lms
    lb = -0.0041960863 * l_lms - 0.7034186147 * m_lms + 1.7076147010 * s_lms
    return (lr, lg, lb)


def _in_srgb_gamut(lr: float, lg: float, lb: float) -> bool:
    eps = 1e-6
    return -eps <= lr <= 1.0 + eps and -eps <= lg <= 1.0 + eps and -eps <= lb <= 1.0 + eps


def oklch_to_rgb(ok_l: float, chroma: float, hue: float) -> tuple[int, int, int]:
    """Convert OKLCH `(L, C, H)` to sRGB `(r, g, b)` with chroma gamut mapping."""
    clamped_l = max(0.0, min(1.0, ok_l))
    clamped_c = max(0.0, chroma)

    lr, lg, lb = _oklch_to_linear_srgb(clamped_l, clamped_c, hue)
    if not _in_srgb_gamut(lr, lg, lb):
        low, high = 0.0, clamped_c
        for _ in range(24):
            mid = (low + high) / 2.0
            test_rgb = _oklch_to_linear_srgb(clamped_l, mid, hue)
            if _in_srgb_gamut(*test_rgb):
                low = mid
            else:
                high = mid
        lr, lg, lb = _oklch_to_linear_srgb(clamped_l, low, hue)

    r = round(_linear_to_srgb_float(lr) * 255)
    g = round(_linear_to_srgb_float(lg) * 255)
    b = round(_linear_to_srgb_float(lb) * 255)
    return (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)))


def oklch_to_hex(ok_l: float, chroma: float, hue: float) -> str:
    """Convert OKLCH `(L, C, H)` to uppercase `#RRGGBB`."""
    r, g, b = oklch_to_rgb(ok_l, chroma, hue)
    return rgb_to_hex(r, g, b)


def _srgb_channel_luminance(channel: int) -> float:
    c = channel / 255.0
    if c <= 0.03928:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def relative_luminance(hex_color: str) -> float:
    """Compute WCAG 2.1 relative luminance for a hex color."""
    r, g, b = hex_to_rgb_tuple(normalize_hex(hex_color))
    return (
        0.2126 * _srgb_channel_luminance(r)
        + 0.7152 * _srgb_channel_luminance(g)
        + 0.0722 * _srgb_channel_luminance(b)
    )


def contrast_ratio(fg_hex: str, bg_hex: str) -> float:
    """Compute WCAG 2.1 contrast ratio (`1.0` to `21.0`) between two hex colors."""
    l1 = relative_luminance(fg_hex)
    l2 = relative_luminance(bg_hex)
    lighter = max(l1, l2)
    darker = min(l1, l2)
    return round((lighter + 0.05) / (darker + 0.05), 2)


__all__ = [
    "contrast_ratio",
    "oklch_to_hex",
    "oklch_to_rgb",
    "relative_luminance",
    "rgb_to_oklch",
]

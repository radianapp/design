"""Pure-Python hex normalization and sRGB-to-OKLCH color space conversions."""

from __future__ import annotations

import math
import re

HEX_PATTERN = re.compile(r"^#?(?P<hex>[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


def normalize_hex(value: str) -> str:
    """Normalize a 3- or 6-digit hex color string to uppercase `#RRGGBB`."""
    match = HEX_PATTERN.match(value.strip())
    if not match:
        raise ValueError(f"Invalid hex color: {value!r}")

    raw = match.group("hex").upper()
    if len(raw) == 3:
        raw = "".join(ch * 2 for ch in raw)
    return f"#{raw}"


def hex_to_rgb_tuple(hex_color: str) -> tuple[int, int, int]:
    """Convert a hex color string to an `(r, g, b)` tuple in `0..255`."""
    normalized = normalize_hex(hex_color)
    return (
        int(normalized[1:3], 16),
        int(normalized[3:5], 16),
        int(normalized[5:7], 16),
    )


def rgb_to_hex(r: int, g: int, b: int) -> str:
    """Convert `(r, g, b)` values in `0..255` to uppercase `#RRGGBB`."""
    clamped = (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)))
    return f"#{clamped[0]:02X}{clamped[1]:02X}{clamped[2]:02X}"


def _srgb_channel_to_linear(channel: int) -> float:
    c = channel / 255.0
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def rgb_to_oklch(r: int, g: int, b: int) -> tuple[float, float, float]:
    """Convert sRGB `(r, g, b)` (`0..255`) to OKLCH `(L, C, H)`."""
    lr = _srgb_channel_to_linear(r)
    lg = _srgb_channel_to_linear(g)
    lb = _srgb_channel_to_linear(b)

    l_lms = 0.4122214708 * lr + 0.5363325363 * lg + 0.0514459929 * lb
    m_lms = 0.2119034982 * lr + 0.6806995451 * lg + 0.1073969566 * lb
    s_lms = 0.0883024619 * lr + 0.2817188376 * lg + 0.6299787005 * lb

    l_ = math.copysign(abs(l_lms) ** (1 / 3), l_lms)
    m_ = math.copysign(abs(m_lms) ** (1 / 3), m_lms)
    s_ = math.copysign(abs(s_lms) ** (1 / 3), s_lms)

    ok_l = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    ok_a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    ok_b = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_

    chroma = math.hypot(ok_a, ok_b)
    hue = math.degrees(math.atan2(ok_b, ok_a)) % 360.0 if chroma > 1e-6 else 0.0
    return (round(ok_l, 4), round(chroma, 4), round(hue, 2))


def format_oklch_css(hex_color: str) -> str:
    """Format a hex color as a CSS `oklch(L C H)` string."""
    r, g, b = hex_to_rgb_tuple(hex_color)
    ok_l, chroma, hue = rgb_to_oklch(r, g, b)
    return f"oklch({ok_l:.4f} {chroma:.4f} {hue:.2f})"

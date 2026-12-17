"""Adapter for Dasa UI v3 OKLCH CSS token output."""

from __future__ import annotations

from radian_design.core.colors import format_oklch_css
from radian_design.core.models import CanonicalDesignSystem


def export_dasa_ui_css(design: CanonicalDesignSystem) -> str:
    """Export CanonicalDesignSystem to Dasa UI v3 compatible `oklch()` CSS variables."""
    lines: list[str] = [
        f"/* Dasa UI v3 OKLCH Tokens — {design.name} */",
        ":root {",
    ]
    for role, hex_val in design.colors.light.model_dump().items():
        css_name = role.replace("_", "-")
        lines.append(f"  --color-{css_name}: {format_oklch_css(hex_val)};")

    lines.append(f"  --font-sans: {design.typography.font_sans};")
    lines.append(f"  --font-mono: {design.typography.font_mono};")
    for key, val in design.tokens.radius.items():
        lines.append(f"  --radius-{key}: {val};")
    lines.append("}")
    lines.append("")

    lines.append('[data-theme="dark"] {')
    for role, hex_val in design.colors.dark.model_dump().items():
        css_name = role.replace("_", "-")
        lines.append(f"  --color-{css_name}: {format_oklch_css(hex_val)};")
    lines.append("}")
    lines.append("")
    return "\n".join(lines)

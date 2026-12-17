"""Adapter for tailwind.theme.json export."""

from __future__ import annotations

import json

from radian_design.core.models import CanonicalDesignSystem


def export_tailwind_theme(design: CanonicalDesignSystem) -> str:
    """Export CanonicalDesignSystem to a Tailwind-compatible theme JSON string."""
    light_colors = {
        role.replace("_", "-"): val
        for role, val in design.colors.light.model_dump().items()
    }
    dark_colors = {
        f"dark-{role.replace('_', '-')}": val
        for role, val in design.colors.dark.model_dump().items()
    }
    payload = {
        "theme": {
            "extend": {
                "colors": {**light_colors, **dark_colors},
                "fontFamily": {
                    "sans": [f.strip() for f in design.typography.font_sans.split(",")],
                    "mono": [f.strip() for f in design.typography.font_mono.split(",")],
                },
                "spacing": design.tokens.spacing,
                "borderRadius": design.tokens.radius,
                "boxShadow": design.tokens.elevation,
            }
        }
    }
    return json.dumps(payload, indent=2) + "\n"

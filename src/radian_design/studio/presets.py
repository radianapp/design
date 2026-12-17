"""Curated visual starter presets for Radian Design Studio."""

from __future__ import annotations

from pydantic import BaseModel

from radian_design.core.models import CanonicalDesignSystem, TypographyScale
from radian_design.oklch.ramp import generate_oklch_ramp


class StudioPreset(BaseModel):
    """Metadata and design definition for a curated starter preset."""

    id: str
    title: str
    category: str
    tagline: str
    default_mode: str
    design: CanonicalDesignSystem


def get_curated_presets() -> list[StudioPreset]:
    """Return curated, WCAG-compliant starter design systems for SCR-01."""
    specs = [
        {
            "id": "nusantara-saas",
            "title": "Nusantara SaaS",
            "category": "SaaS Dashboard",
            "tagline": "Crisp cobalt-blue enterprise clarity with balanced 8px geometry.",
            "primary": "#086AD8",
            "neutral": "#64748B",
            "font_sans": "Inter, system-ui, sans-serif",
            "font_mono": "JetBrains Mono, ui-monospace, monospace",
            "radius_md": "8px",
            "mode": "light",
        },
        {
            "id": "editorial-serif",
            "title": "Editorial Serif",
            "category": "Editorial",
            "tagline": "Warm ink contrast, classic serif display, and calm reading rhythm.",
            "primary": "#9A3412",
            "neutral": "#78716C",
            "font_sans": "Source Sans 3, system-ui, sans-serif",
            "font_mono": "IBM Plex Mono, ui-monospace, monospace",
            "radius_md": "4px",
            "mode": "light",
        },
        {
            "id": "volta-cyber",
            "title": "Volta Dark Studio",
            "category": "Developer Tool",
            "tagline": "Electric indigo accents over deep slate surfaces for dark-first apps.",
            "primary": "#6366F1",
            "neutral": "#64748B",
            "font_sans": "Plus Jakarta Sans, Inter, sans-serif",
            "font_mono": "JetBrains Mono, ui-monospace, monospace",
            "radius_md": "12px",
            "mode": "dark",
        },
        {
            "id": "emerald-fintech",
            "title": "Emerald Fintech",
            "category": "Fintech",
            "tagline": "High-trust emerald & slate tokens built for financial clarity.",
            "primary": "#059669",
            "neutral": "#475569",
            "font_sans": "DM Sans, Inter, sans-serif",
            "font_mono": "JetBrains Mono, ui-monospace, monospace",
            "radius_md": "8px",
            "mode": "light",
        },
        {
            "id": "glass-bloom",
            "title": "Glass Bloom",
            "category": "E-Commerce",
            "tagline": "Soft rose-plum focal accent with generous 16px card curvature.",
            "primary": "#BE185D",
            "neutral": "#6B7280",
            "font_sans": "Outfit, Inter, sans-serif",
            "font_mono": "JetBrains Mono, ui-monospace, monospace",
            "radius_md": "16px",
            "mode": "light",
        },
    ]

    presets: list[StudioPreset] = []
    for item in specs:
        ramp = generate_oklch_ramp(item["primary"], item["neutral"])
        design = CanonicalDesignSystem.default_preset(name=item["title"])
        design.colors = ramp.palette
        design.atmosphere = item["tagline"]
        design.typography = TypographyScale(
            font_sans=item["font_sans"],
            font_mono=item["font_mono"],
        )
        design.tokens.radius["md"] = item["radius_md"]
        presets.append(
            StudioPreset(
                id=item["id"],
                title=item["title"],
                category=item["category"],
                tagline=item["tagline"],
                default_mode=item["mode"],
                design=design,
            )
        )
    return presets

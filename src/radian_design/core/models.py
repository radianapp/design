"""Canonical Design System Pydantic v2 models isolated from upstream spec churn."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator

from radian_design.core.colors import normalize_hex

SEMANTIC_COLOR_KEYS = (
    "primary",
    "on_primary",
    "secondary",
    "on_secondary",
    "surface",
    "on_surface",
    "surface_variant",
    "on_surface_variant",
    "background",
    "on_background",
    "border",
    "error",
    "on_error",
    "success",
    "warning",
    "info",
)


class SemanticColorTokens(BaseModel):
    """Semantic color roles for a single theme mode (light or dark)."""

    primary: str = "#086AD8"
    on_primary: str = "#FFFFFF"
    secondary: str = "#475569"
    on_secondary: str = "#FFFFFF"
    surface: str = "#FFFFFF"
    on_surface: str = "#0F172A"
    surface_variant: str = "#F1F5F9"
    on_surface_variant: str = "#334155"
    background: str = "#F8FAFC"
    on_background: str = "#0F172A"
    border: str = "#CBD5E1"
    error: str = "#DC2626"
    on_error: str = "#FFFFFF"
    success: str = "#15803D"
    warning: str = "#B45309"
    info: str = "#0369A1"

    @field_validator(*SEMANTIC_COLOR_KEYS)
    @classmethod
    def _validate_hex(cls, value: str) -> str:
        return normalize_hex(value)


class ColorPalette(BaseModel):
    """Light and dark semantic color palettes."""

    light: SemanticColorTokens = Field(default_factory=SemanticColorTokens)
    dark: SemanticColorTokens = Field(
        default_factory=lambda: SemanticColorTokens(
            primary="#60A5FA",
            on_primary="#0B1220",
            secondary="#94A3B8",
            on_secondary="#0F172A",
            surface="#111827",
            on_surface="#F8FAFC",
            surface_variant="#1E293B",
            on_surface_variant="#CBD5E1",
            background="#0B1120",
            on_background="#F8FAFC",
            border="#334155",
            error="#F87171",
            on_error="#1F0909",
            success="#4ADE80",
            warning="#FBBF24",
            info="#38BDF8",
        )
    )


class TypographyScale(BaseModel):
    """Typography families and modular scale settings."""

    font_sans: str = "Inter, system-ui, -apple-system, sans-serif"
    font_mono: str = "JetBrains Mono, ui-monospace, monospace"
    font_display: str | None = None
    base_size_px: int = Field(default=16, ge=10, le=32)
    scale_ratio: float = Field(default=1.25, ge=1.05, le=2.0)
    line_height_body: float = Field(default=1.5, ge=1.1, le=2.2)
    line_height_heading: float = Field(default=1.2, ge=1.0, le=1.8)


class SpacingRadiusElevation(BaseModel):
    """Layout rhythm tokens: spacing, border radius, and elevation shadows."""

    spacing: dict[str, str] = Field(
        default_factory=lambda: {
            "xs": "4px",
            "sm": "8px",
            "md": "16px",
            "lg": "24px",
            "xl": "32px",
        }
    )
    radius: dict[str, str] = Field(
        default_factory=lambda: {
            "sm": "4px",
            "md": "8px",
            "lg": "16px",
            "full": "9999px",
        }
    )
    elevation: dict[str, str] = Field(
        default_factory=lambda: {
            "sm": "0 1px 2px 0 rgb(15 23 42 / 0.06)",
            "md": "0 4px 12px -2px rgb(15 23 42 / 0.10)",
            "lg": "0 12px 24px -4px rgb(15 23 42 / 0.14)",
        }
    )


class ComponentGuideline(BaseModel):
    """Design rule for a UI component."""

    name: str
    description: str = ""
    variants: list[str] = Field(default_factory=list)


class DosAndDonts(BaseModel):
    """Explicit visual guardrails for AI coding agents."""

    dos: list[str] = Field(default_factory=list)
    donts: list[str] = Field(default_factory=list)


class CanonicalDesignSystem(BaseModel):
    """Internal canonical representation of a DESIGN.md specification."""

    name: str = "Untitled Design System"
    version: str = "1.0"
    atmosphere: str = ""
    colors: ColorPalette = Field(default_factory=ColorPalette)
    extra_colors: dict[str, str] = Field(default_factory=dict)
    typography: TypographyScale = Field(default_factory=TypographyScale)
    typography_styles: dict[str, dict[str, str | int | float]] = Field(default_factory=dict)
    tokens: SpacingRadiusElevation = Field(default_factory=SpacingRadiusElevation)
    motion: dict[str, str] = Field(
        default_factory=lambda: {
            "easing": "cubic-bezier(0.22, 1, 0.36, 1)",
            "fast": "160ms",
            "normal": "320ms",
            "slow": "640ms",
        }
    )
    elevation_notes: str = ""
    components: list[ComponentGuideline] = Field(default_factory=list)
    guidelines: DosAndDonts = Field(default_factory=DosAndDonts)
    raw_sections: dict[str, str] = Field(default_factory=dict)

    @classmethod
    def default_preset(cls, name: str = "Radian Default") -> CanonicalDesignSystem:
        """Return a ready-to-use, WCAG-compliant default design system."""
        return cls(
            name=name,
            atmosphere="Clean, accessible, local-first engineering interface.",
            components=[
                ComponentGuideline(
                    name="Button",
                    description=(
                        "Primary CTA uses solid primary fill; secondary uses surface-variant."
                    ),
                    variants=["primary", "secondary", "ghost"],
                ),
                ComponentGuideline(
                    name="Card",
                    description="Surface container with 1px border and md radius.",
                    variants=["default", "elevated"],
                ),
            ],
            guidelines=DosAndDonts(
                dos=["Maintain >= 4.5:1 contrast for body copy."],
                donts=["Avoid raw hex literals outside semantic tokens."],
            ),
        )


class ParseDiagnostic(BaseModel):
    """Warning or error produced during best-effort import."""

    level: Literal["warning", "error"]
    message: str
    line: int | None = None


class ImportResult(BaseModel):
    """Result returned by format adapters when importing into CanonicalDesignSystem."""

    design: CanonicalDesignSystem
    diagnostics: list[ParseDiagnostic] = Field(default_factory=list)
    source_format: str

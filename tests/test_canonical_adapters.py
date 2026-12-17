"""Unit tests for CanonicalDesignSystem, importers, and multi-stack exporters."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from radian_design.adapters.css_adapter import export_theme_css, parse_theme_css
from radian_design.adapters.dasa_ui_adapter import export_dasa_ui_css
from radian_design.adapters.dtcg_adapter import export_tokens_json, parse_tokens_json
from radian_design.adapters.exporter import PathSecurityError, export_to_directory
from radian_design.adapters.stitch_alpha import StitchAlphaAdapter
from radian_design.adapters.tailwind_adapter import export_tailwind_theme
from radian_design.core.models import CanonicalDesignSystem


def test_stitch_alpha_roundtrip_preserves_tokens_and_sections() -> None:
    """Valid DESIGN.md imports into CanonicalDesignSystem and exports cleanly."""
    design = CanonicalDesignSystem.default_preset(name="Nusantara Tech")
    design.atmosphere = "Clean, high-trust enterprise SaaS."
    design.guidelines.dos = ["Use primary color only for primary CTAs."]
    design.guidelines.donts = ["Never place low-contrast gray text on surface."]

    adapter = StitchAlphaAdapter()
    markdown = adapter.export_design_md(design)
    result = adapter.parse_design_md(markdown)

    assert result.diagnostics == []
    assert result.design.name == "Nusantara Tech"
    assert result.design.colors.light.primary == design.colors.light.primary
    assert result.design.colors.dark.surface == design.colors.dark.surface
    assert result.design.tokens.radius["md"] == "8px"
    assert "Clean, high-trust enterprise SaaS." in result.design.atmosphere
    assert result.design.guidelines.dos == ["Use primary color only for primary CTAs."]


def test_stitch_alpha_broken_yaml_reports_line_without_crashing() -> None:
    """Malformed YAML frontmatter produces line-numbered diagnostics without crashing."""
    broken_md = """---
name: Broken Theme
colors:
  light:
    primary: [unclosed
---

# Broken Theme

## Atmosphere
Minimalist editorial layout.
"""
    adapter = StitchAlphaAdapter()
    result = adapter.parse_design_md(broken_md)

    assert result.design.name == "Broken Theme"
    assert "Minimalist editorial layout." in result.design.atmosphere
    assert len(result.diagnostics) >= 1
    assert any(diag.line is not None and diag.line >= 1 for diag in result.diagnostics)


def test_theme_css_roundtrip() -> None:
    """theme.css export and import preserves light and dark semantic colors."""
    design = CanonicalDesignSystem.default_preset(name="CSS Roundtrip")
    css_text = export_theme_css(design)
    result = parse_theme_css(css_text)

    assert result.diagnostics == []
    assert result.design.colors.light.primary == design.colors.light.primary
    assert result.design.colors.dark.primary == design.colors.dark.primary
    assert result.design.tokens.radius["md"] == design.tokens.radius["md"]


def test_dtcg_tokens_json_roundtrip() -> None:
    """W3C DTCG tokens.json export and import preserves colors and typography."""
    design = CanonicalDesignSystem.default_preset(name="DTCG Test")
    tokens_json = export_tokens_json(design)
    parsed_json = json.loads(tokens_json)
    assert parsed_json["color"]["light"]["primary"]["$type"] == "color"

    result = parse_tokens_json(tokens_json)
    assert result.diagnostics == []
    assert result.design.colors.light.primary == design.colors.light.primary
    assert result.design.colors.dark.on_surface == design.colors.dark.on_surface


def test_dasa_ui_and_tailwind_exporters() -> None:
    """Dasa UI exporter emits oklch() values and Tailwind exporter emits valid JSON."""
    design = CanonicalDesignSystem.default_preset(name="Multi Stack")

    dasa_css = export_dasa_ui_css(design)
    assert "oklch(" in dasa_css
    assert "--color-primary:" in dasa_css
    assert '[data-theme="dark"]' in dasa_css

    tailwind_raw = export_tailwind_theme(design)
    tailwind_data = json.loads(tailwind_raw)
    assert tailwind_data["theme"]["extend"]["colors"]["primary"] == design.colors.light.primary
    assert "md" in tailwind_data["theme"]["extend"]["borderRadius"]


def test_export_to_directory_writes_all_formats_and_blocks_traversal(tmp_path: Path) -> None:
    """Exporter writes requested files inside target_dir and rejects path traversal."""
    design = CanonicalDesignSystem.default_preset(name="Export Safety")
    project_dir = tmp_path / "project"
    project_dir.mkdir()

    written = export_to_directory(
        design,
        target_dir=project_dir,
        formats=["design-md", "theme.css", "tailwind", "dasa-ui", "tokens.json"],
        allowed_root=project_dir,
    )

    names = {p.name for p in written}
    assert names == {
        "DESIGN.md",
        "theme.css",
        "tailwind.theme.json",
        "dasa-ui-tokens.css",
        "tokens.json",
    }
    assert all(p.exists() for p in written)

    outside_dir = tmp_path / "outside"
    outside_dir.mkdir()
    with pytest.raises(PathSecurityError):
        export_to_directory(
            design,
            target_dir=outside_dir,
            formats=["DESIGN.md"],
            allowed_root=project_dir,
        )


def test_stitch_alpha_imports_foldline_flat_design_md() -> None:
    """Foldline/Stitch DESIGN.md with flat colors, typography scales, rounded, and Do/Don't."""
    foldline_md = """---
version: alpha
name: Clearday
description: "Bright, airy system for data products."
colors:
  primary: "#1257E3"
  on-primary: "#FFFFFF"
  surface: "#FCFCFE"
  surface-tray: "#EEF2F8"
  on-surface: "#0B1220"
  hairline: "rgba(11, 18, 32, 0.08)"
typography:
  display:
    fontFamily: Figtree
    fontSize: 60px
  body:
    fontFamily: Inter
    fontSize: 16px
rounded:
  xs: 6px
  md: 14px
  pill: 999px
spacing:
  xs: 4px
  md: 12px
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    height: 48px
---

# Clearday

## Elevation & Depth
Most surfaces are flat with 1px hairline borders.

## Do's and Don'ts

**Do**

- Do open the landing page with the sky panel.

**Don't**

- Don't use emoji as icons.
"""
    result = StitchAlphaAdapter().parse_design_md(foldline_md)
    assert result.design.name == "Clearday"
    assert result.design.colors.light.primary == "#1257E3"
    assert "hairline" in result.design.extra_colors
    assert "display" in result.design.typography_styles
    assert result.design.tokens.radius["pill"] == "999px"
    assert len(result.design.components) == 1
    assert result.design.guidelines.dos == ["Do open the landing page with the sky panel."]
    assert result.design.guidelines.donts == ["Don't use emoji as icons."]

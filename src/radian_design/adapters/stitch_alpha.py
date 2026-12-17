"""Adapter for @google/design.md (alpha) YAML + Markdown format."""

from __future__ import annotations

import re
from typing import Any

import yaml
from markdown_it import MarkdownIt

from radian_design.core.models import (
    CanonicalDesignSystem,
    ColorPalette,
    ComponentGuideline,
    DosAndDonts,
    ImportResult,
    ParseDiagnostic,
    SpacingRadiusElevation,
    TypographyScale,
)

FRONTMATTER_RE = re.compile(r"^---\s*\n(?P<yaml>.*?)\n---\s*(?:\n|$)", re.DOTALL)


class StitchAlphaAdapter:
    """Bidirectional best-effort adapter between DESIGN.md and CanonicalDesignSystem."""

    def __init__(self) -> None:
        self._md = MarkdownIt("commonmark")

    def parse_design_md(self, content: str) -> ImportResult:
        """Parse DESIGN.md into CanonicalDesignSystem with line-numbered diagnostics."""
        diagnostics: list[ParseDiagnostic] = []
        yaml_data, body = self._extract_frontmatter(content, diagnostics)
        sections, title = self._parse_markdown_sections(body)

        name = str(yaml_data.get("name") or title or "Untitled Design System")
        version = str(yaml_data.get("version") or "1.0")
        atmosphere = self._first_non_empty(
            str(yaml_data.get("description") or ""),
            sections.get("atmosphere"),
            sections.get("overview"),
            str(yaml_data.get("atmosphere") or ""),
        )

        colors, extra_colors = self._parse_colors(yaml_data.get("colors"), diagnostics)
        typography, typography_styles = self._parse_typography(
            yaml_data.get("typography"), diagnostics
        )
        tokens = self._parse_tokens(yaml_data, diagnostics)
        components = self._parse_components(
            sections.get("components", ""), yaml_data.get("components")
        )
        guidelines = self._parse_dos_and_donts(
            sections.get("do's & don'ts")
            or sections.get("do's and don'ts")
            or sections.get("dos and donts")
            or sections.get("guidelines")
            or ""
        )

        design = CanonicalDesignSystem(
            name=name,
            version=version,
            atmosphere=atmosphere.strip(),
            colors=colors,
            extra_colors=extra_colors,
            typography=typography,
            typography_styles=typography_styles,
            tokens=tokens,
            elevation_notes=sections.get("elevation & depth", "").strip(),
            components=components,
            guidelines=guidelines,
            raw_sections=sections,
        )
        return ImportResult(design=design, diagnostics=diagnostics, source_format="design-md")

    def export_design_md(self, design: CanonicalDesignSystem) -> str:
        """Render CanonicalDesignSystem to a Stitch-compatible DESIGN.md string."""
        frontmatter = {
            "name": design.name,
            "version": design.version,
            "colors": design.colors.model_dump(mode="json"),
            "typography": design.typography.model_dump(mode="json"),
            "spacing": design.tokens.spacing,
            "radius": design.tokens.radius,
            "elevation": design.tokens.elevation,
        }
        yaml_block = yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True).strip()

        lines: list[str] = [
            "---",
            yaml_block,
            "---",
            "",
            f"# {design.name}",
            "",
            "## Atmosphere",
            design.atmosphere or "Clean, accessible visual design system.",
            "",
            "## Color Palette",
            "| Role | Light | Dark |",
            "| --- | --- | --- |",
        ]
        light_dump = design.colors.light.model_dump()
        dark_dump = design.colors.dark.model_dump()
        for role in light_dump:
            lines.append(f"| `{role}` | `{light_dump[role]}` | `{dark_dump[role]}` |")

        lines.extend(
            [
                "",
                "## Typography",
                f"- **Sans:** `{design.typography.font_sans}`",
                f"- **Mono:** `{design.typography.font_mono}`",
                f"- **Base Size:** `{design.typography.base_size_px}px` "
                f"(ratio `{design.typography.scale_ratio}`)",
                "",
                "## Components",
            ]
        )
        if design.components:
            for comp in design.components:
                variants = ", ".join(comp.variants) if comp.variants else "default"
                lines.append(f"- **{comp.name}** ({variants}): {comp.description}")
        else:
            lines.append("- **Surface & Controls**: Follow semantic color and radius tokens.")

        lines.extend(["", "## Do's & Don'ts", "### Do"])
        for item in design.guidelines.dos or ["Use semantic tokens consistently."]:
            lines.append(f"- {item}")

        lines.extend(["", "### Don't"])
        for item in design.guidelines.donts or ["Do not hardcode arbitrary hex colors."]:
            lines.append(f"- {item}")

        lines.append("")
        return "\n".join(lines)

    def _extract_frontmatter(
        self, content: str, diagnostics: list[ParseDiagnostic]
    ) -> tuple[dict[str, Any], str]:
        match = FRONTMATTER_RE.match(content)
        if not match:
            return {}, content

        yaml_text = match.group("yaml")
        body = content[match.end() :]
        try:
            parsed = yaml.safe_load(yaml_text)
        except yaml.YAMLError as exc:
            mark = getattr(exc, "problem_mark", None)
            line_num = (mark.line + 2) if mark is not None else 1
            diagnostics.append(
                ParseDiagnostic(
                    level="error",
                    line=line_num,
                    message=f"Invalid YAML frontmatter: {exc}",
                )
            )
            return {}, body

        if parsed is None:
            return {}, body
        if not isinstance(parsed, dict):
            diagnostics.append(
                ParseDiagnostic(
                    level="warning",
                    line=1,
                    message="YAML frontmatter must be a mapping; falling back to defaults.",
                )
            )
            return {}, body
        return parsed, body

    def _parse_markdown_sections(self, body: str) -> tuple[dict[str, str], str]:
        tokens = self._md.parse(body)
        lines = body.splitlines()
        title = ""
        sections: dict[str, str] = {}

        headings: list[tuple[int, str, int]] = []
        for idx, token in enumerate(tokens):
            if token.type == "heading_open":
                level = int(token.tag[1])
                inline_tok = tokens[idx + 1] if idx + 1 < len(tokens) else None
                heading_text = inline_tok.content.strip() if inline_tok else ""
                start_line = token.map[1] if token.map else 0
                if level == 1 and not title:
                    title = heading_text
                elif level == 2:
                    headings.append((level, heading_text.lower(), start_line))

        for i, (_, key, start_line) in enumerate(headings):
            end_line = headings[i + 1][2] - 1 if i + 1 < len(headings) else len(lines)
            section_body = "\n".join(lines[start_line:end_line]).strip()
            sections[key] = section_body

        return sections, title

    def _parse_colors(
        self, raw_colors: Any, diagnostics: list[ParseDiagnostic]
    ) -> tuple[ColorPalette, dict[str, str]]:
        if not raw_colors or not isinstance(raw_colors, dict):
            return ColorPalette(), {}
        if "light" in raw_colors or "dark" in raw_colors:
            try:
                return ColorPalette.model_validate(raw_colors), {}
            except Exception as exc:
                diagnostics.append(
                    ParseDiagnostic(
                        level="warning",
                        message=f"Partial color palette fallback applied: {exc}",
                    )
                )
                return ColorPalette(), {}

        # Flat Foldline / Stitch color map (e.g. primary, surface, surface-tray, etc.)
        extra = {str(k): str(v) for k, v in raw_colors.items()}
        defaults = ColorPalette().light.model_dump()
        flat_map = {
            "primary": "primary",
            "on-primary": "on_primary",
            "secondary": "secondary",
            "on-secondary": "on_secondary",
            "surface": "surface",
            "on-surface": "on_surface",
            "surface-tray": "surface_variant",
            "surface-variant": "surface_variant",
            "on-surface-variant": "on_surface_variant",
            "surface-card": "background",
            "background": "background",
            "on-background": "on_background",
            "outline": "border",
            "border": "border",
            "error": "error",
            "on-error": "on_error",
            "success": "success",
            "warning": "warning",
            "info": "info",
        }
        for src_key, dst_key in flat_map.items():
            val = extra.get(src_key)
            if val and val.startswith("#"):
                defaults[dst_key] = val
        try:
            palette = ColorPalette(light=ColorPalette().light.model_validate(defaults))
        except Exception as exc:
            diagnostics.append(
                ParseDiagnostic(level="warning", message=f"Flat color fallback: {exc}")
            )
            palette = ColorPalette()
        return palette, extra

    def _parse_typography(
        self, raw_typo: Any, diagnostics: list[ParseDiagnostic]
    ) -> tuple[TypographyScale, dict[str, dict[str, str | int | float]]]:
        if not raw_typo or not isinstance(raw_typo, dict):
            return TypographyScale(), {}
        if "font_sans" in raw_typo or "font_mono" in raw_typo:
            try:
                return TypographyScale.model_validate(raw_typo), {}
            except Exception as exc:
                diagnostics.append(
                    ParseDiagnostic(
                        level="warning",
                        message=f"Partial typography fallback applied: {exc}",
                    )
                )
                return TypographyScale(), {}

        # Foldline / Stitch style scale dict (display, headline, body, etc.)
        styles: dict[str, dict[str, str | int | float]] = {}
        families: list[str] = []
        for role, spec in raw_typo.items():
            if isinstance(spec, dict):
                styles[str(role)] = {str(k): v for k, v in spec.items()}
                fam = spec.get("fontFamily")
                if isinstance(fam, str) and fam not in families:
                    families.append(fam)
        typo = TypographyScale(
            font_sans=", ".join(families) + ", system-ui, sans-serif"
            if families
            else TypographyScale().font_sans,
            font_display=families[0] if families else None,
        )
        return typo, styles

    def _parse_tokens(
        self, yaml_data: dict[str, Any], diagnostics: list[ParseDiagnostic]
    ) -> SpacingRadiusElevation:
        defaults = SpacingRadiusElevation()
        raw_spacing = yaml_data.get("spacing")
        raw_radius = yaml_data.get("radius") or yaml_data.get("rounded")
        payload = {
            "spacing": (
                {str(k): str(v) for k, v in raw_spacing.items()}
                if isinstance(raw_spacing, dict)
                else defaults.spacing
            ),
            "radius": (
                {str(k): str(v) for k, v in raw_radius.items()}
                if isinstance(raw_radius, dict)
                else defaults.radius
            ),
            "elevation": yaml_data.get("elevation") or defaults.elevation,
        }
        try:
            return SpacingRadiusElevation.model_validate(payload)
        except Exception as exc:
            diagnostics.append(
                ParseDiagnostic(
                    level="warning",
                    message=f"Spacing/radius/elevation fallback applied: {exc}",
                )
            )
            return defaults

    def _parse_components(
        self, section_text: str, raw_components: Any = None
    ) -> list[ComponentGuideline]:
        components: list[ComponentGuideline] = []
        if isinstance(raw_components, dict):
            for comp_name, comp_spec in raw_components.items():
                desc = (
                    ", ".join(f"{k}: {v}" for k, v in comp_spec.items())
                    if isinstance(comp_spec, dict)
                    else str(comp_spec)
                )
                components.append(ComponentGuideline(name=str(comp_name), description=desc))
            return components

        pattern = re.compile(
            r"^-\s+\*\*(?P<name>[^*]+)\*\*(?:\s*\((?P<vars>[^)]+)\))?:\s*(?P<desc>.*)$"
        )
        for line in section_text.splitlines():
            match = pattern.match(line.strip())
            if not match:
                continue
            variants = (
                [v.strip() for v in match.group("vars").split(",") if v.strip()]
                if match.group("vars")
                else []
            )
            components.append(
                ComponentGuideline(
                    name=match.group("name").strip(),
                    description=match.group("desc").strip(),
                    variants=variants,
                )
            )
        return components

    def _parse_dos_and_donts(self, section_text: str) -> DosAndDonts:
        dos: list[str] = []
        donts: list[str] = []
        mode = "dos"
        for raw_line in section_text.splitlines():
            line = raw_line.strip()
            lower = line.lower()
            if (lower.startswith("### do") or lower == "**do**") and "don" not in lower:
                mode = "dos"
                continue
            if lower.startswith("### don") or lower.startswith("**don"):
                mode = "donts"
                continue
            if line.startswith("- "):
                item = line[2:].strip()
                if mode == "dos":
                    dos.append(item)
                else:
                    donts.append(item)
        return DosAndDonts(dos=dos, donts=donts)

    @staticmethod
    def _first_non_empty(*values: str | None) -> str:
        for val in values:
            if val and val.strip():
                return val.strip()
        return ""

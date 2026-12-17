"""Adapter for W3C Design Tokens Community Group (DTCG) tokens.json."""

from __future__ import annotations

import json
from typing import Any

from radian_design.core.colors import normalize_hex
from radian_design.core.models import (
    SEMANTIC_COLOR_KEYS,
    CanonicalDesignSystem,
    ImportResult,
    ParseDiagnostic,
)


def export_tokens_json(design: CanonicalDesignSystem) -> str:
    """Export CanonicalDesignSystem to W3C DTCG `tokens.json` format."""
    payload = {
        "$schema": "https://tr.designtokens.org/format/",
        "color": {
            "light": {
                role: {"$type": "color", "$value": val}
                for role, val in design.colors.light.model_dump().items()
            },
            "dark": {
                role: {"$type": "color", "$value": val}
                for role, val in design.colors.dark.model_dump().items()
            },
        },
        "typography": {
            "font_sans": {"$type": "fontFamily", "$value": design.typography.font_sans},
            "font_mono": {"$type": "fontFamily", "$value": design.typography.font_mono},
            "base_size_px": {"$type": "dimension", "$value": f"{design.typography.base_size_px}px"},
        },
        "spacing": {
            k: {"$type": "dimension", "$value": v} for k, v in design.tokens.spacing.items()
        },
        "radius": {
            k: {"$type": "dimension", "$value": v} for k, v in design.tokens.radius.items()
        },
    }
    return json.dumps(payload, indent=2) + "\n"


def _extract_dtcg_colors(
    group: Any,
    target: dict[str, str],
    diagnostics: list[ParseDiagnostic],
    mode_label: str,
) -> None:
    if not isinstance(group, dict):
        return
    for key, token_obj in group.items():
        role = str(key).replace("-", "_")
        if role not in SEMANTIC_COLOR_KEYS:
            continue
        raw_val = token_obj.get("$value") if isinstance(token_obj, dict) else token_obj
        if not isinstance(raw_val, str):
            continue
        try:
            target[role] = normalize_hex(raw_val)
        except ValueError:
            diagnostics.append(
                ParseDiagnostic(
                    level="warning",
                    message=f"Invalid hex in DTCG color.{mode_label}.{key}: {raw_val!r}",
                )
            )


def parse_tokens_json(content: str) -> ImportResult:
    """Import W3C DTCG `tokens.json` into CanonicalDesignSystem."""
    design = CanonicalDesignSystem()
    diagnostics: list[ParseDiagnostic] = []

    try:
        data = json.loads(content)
    except json.JSONDecodeError as exc:
        diagnostics.append(
            ParseDiagnostic(
                level="error",
                line=exc.lineno,
                message=f"Invalid JSON in tokens.json: {exc.msg}",
            )
        )
        return ImportResult(design=design, diagnostics=diagnostics, source_format="tokens-json")

    if not isinstance(data, dict):
        diagnostics.append(
            ParseDiagnostic(level="error", line=1, message="Root JSON must be an object.")
        )
        return ImportResult(design=design, diagnostics=diagnostics, source_format="tokens-json")

    color_group = data.get("color", {})
    if isinstance(color_group, dict):
        light = design.colors.light.model_dump()
        dark = design.colors.dark.model_dump()
        _extract_dtcg_colors(color_group.get("light"), light, diagnostics, "light")
        _extract_dtcg_colors(color_group.get("dark"), dark, diagnostics, "dark")
        design.colors.light = design.colors.light.model_validate(light)
        design.colors.dark = design.colors.dark.model_validate(dark)

    typo = data.get("typography", {})
    if isinstance(typo, dict):
        sans = typo.get("font_sans", {})
        mono = typo.get("font_mono", {})
        if isinstance(sans, dict) and isinstance(sans.get("$value"), str):
            design.typography.font_sans = sans["$value"]
        if isinstance(mono, dict) and isinstance(mono.get("$value"), str):
            design.typography.font_mono = mono["$value"]

    for group_name, attr_name in (("spacing", "spacing"), ("radius", "radius")):
        group = data.get(group_name, {})
        if isinstance(group, dict):
            target = getattr(design.tokens, attr_name)
            for k, token_obj in group.items():
                val = token_obj.get("$value") if isinstance(token_obj, dict) else token_obj
                if isinstance(val, str):
                    target[str(k)] = val

    return ImportResult(design=design, diagnostics=diagnostics, source_format="tokens-json")

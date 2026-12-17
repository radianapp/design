"""Safe multi-stack disk exporter with path traversal protection."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from radian_design.adapters.css_adapter import export_theme_css
from radian_design.adapters.dasa_ui_adapter import export_dasa_ui_css
from radian_design.adapters.dtcg_adapter import export_tokens_json
from radian_design.adapters.stitch_alpha import StitchAlphaAdapter
from radian_design.adapters.tailwind_adapter import export_tailwind_theme
from radian_design.core.models import CanonicalDesignSystem


class PathSecurityError(ValueError):
    """Raised when an export path escapes the allowed project directory."""


_STITCH_ADAPTER = StitchAlphaAdapter()

FORMAT_REGISTRY: dict[str, tuple[str, Callable[[CanonicalDesignSystem], str]]] = {
    "design-md": ("DESIGN.md", _STITCH_ADAPTER.export_design_md),
    "DESIGN.md": ("DESIGN.md", _STITCH_ADAPTER.export_design_md),
    "theme.css": ("theme.css", export_theme_css),
    "tailwind": ("tailwind.theme.json", export_tailwind_theme),
    "tailwind.theme.json": ("tailwind.theme.json", export_tailwind_theme),
    "dasa-ui": ("dasa-ui-tokens.css", export_dasa_ui_css),
    "dasa-ui-tokens.css": ("dasa-ui-tokens.css", export_dasa_ui_css),
    "tokens.json": ("tokens.json", export_tokens_json),
}


def export_to_directory(
    design: CanonicalDesignSystem,
    *,
    target_dir: Path,
    formats: list[str],
    allowed_root: Path | None = None,
) -> list[Path]:
    """Export selected formats to `target_dir`, ensuring writes stay within `allowed_root`."""
    resolved_dir = target_dir.resolve()
    if allowed_root is not None:
        resolved_root = allowed_root.resolve()
        if not resolved_dir.is_relative_to(resolved_root):
            raise PathSecurityError(
                f"Export directory {resolved_dir} is outside allowed root {resolved_root}."
            )

    resolved_dir.mkdir(parents=True, exist_ok=True)
    written_paths: list[Path] = []

    for fmt in formats:
        entry = FORMAT_REGISTRY.get(fmt)
        if entry is None:
            raise ValueError(f"Unsupported export format: {fmt!r}")
        filename, renderer = entry
        out_path = (resolved_dir / filename).resolve()
        if not out_path.is_relative_to(resolved_dir):
            raise PathSecurityError(f"Unsafe output path {out_path}.")
        out_path.write_text(renderer(design), encoding="utf-8")
        written_paths.append(out_path)

    return written_paths

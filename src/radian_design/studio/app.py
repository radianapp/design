"""FastAPI Local Studio server bound strictly to 127.0.0.1."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Annotated, Any

import httpx
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from radian_design.adapters.css_adapter import export_theme_css, parse_theme_css
from radian_design.adapters.dasa_ui_adapter import export_dasa_ui_css
from radian_design.adapters.dtcg_adapter import export_tokens_json, parse_tokens_json
from radian_design.adapters.exporter import FORMAT_REGISTRY, PathSecurityError, export_to_directory
from radian_design.adapters.stitch_alpha import StitchAlphaAdapter
from radian_design.adapters.tailwind_adapter import export_tailwind_theme
from radian_design.core.models import CanonicalDesignSystem, ParseDiagnostic
from radian_design.extractor.pipeline import extract_design_from_image
from radian_design.extractor.vision_client import VisionClient, VisionExtractionError
from radian_design.linter.auditor import auto_fix_design_contrast, lint_design
from radian_design.oklch.ramp import generate_oklch_ramp
from radian_design.storage.config import GlobalConfig, load_config, save_config
from radian_design.storage.state_db import StateDB
from radian_design.studio.presets import get_curated_presets

STATIC_DIR = Path(__file__).resolve().parent / "static"
_STITCH_ADAPTER = StitchAlphaAdapter()
_FALLBACK_GOOGLE_FONTS: list[dict[str, str]] = [
    {"family": "Figtree", "category": "SANS_SERIF"},
    {"family": "Inter", "category": "SANS_SERIF"},
    {"family": "Plus Jakarta Sans", "category": "SANS_SERIF"},
    {"family": "DM Sans", "category": "SANS_SERIF"},
    {"family": "Space Grotesk", "category": "SANS_SERIF"},
    {"family": "Manrope", "category": "SANS_SERIF"},
    {"family": "Outfit", "category": "SANS_SERIF"},
    {"family": "Source Sans 3", "category": "SANS_SERIF"},
    {"family": "Work Sans", "category": "SANS_SERIF"},
    {"family": "Rubik", "category": "SANS_SERIF"},
    {"family": "Geist", "category": "SANS_SERIF"},
    {"family": "Playfair Display", "category": "SERIF"},
    {"family": "Merriweather", "category": "SERIF"},
    {"family": "Lora", "category": "SERIF"},
    {"family": "Newsreader", "category": "SERIF"},
    {"family": "JetBrains Mono", "category": "MONOSPACE"},
    {"family": "IBM Plex Mono", "category": "MONOSPACE"},
    {"family": "Space Mono", "category": "MONOSPACE"},
]
_GOOGLE_FONTS_CACHE: list[dict[str, str]] = []


class OpenProjectRequest(BaseModel):
    """Payload for opening a preset, local file, or pasted DESIGN.md/CSS/JSON."""

    preset_id: str | None = None
    path: str | None = None
    content: str | None = None
    source_format: str = "design-md"


class OklchRampRequest(BaseModel):
    """Payload for generating a deterministic Light/Dark OKLCH ramp."""

    primary_hex: str
    neutral_hex: str = "#64748B"
    name: str | None = None


class UpdateCurrentRequest(BaseModel):
    """Payload for 2-way live sync from either visual tokens or Markdown/YAML."""

    design: CanonicalDesignSystem | None = None
    markdown: str | None = None


class ExportRequest(BaseModel):
    """Payload for previewing or writing multi-stack export files to disk."""

    target_dir: str = "."
    formats: list[str] = Field(default_factory=lambda: ["design-md", "theme.css"])
    preview_only: bool = False


class GeneratePromptRequest(BaseModel):
    """Payload for AI-assisted Master Prompt or Live Preview generation."""

    case_study: str = "landing-page"
    mode: str = "light"
    force_regenerate: bool = False


def _serialize_workspace(
    design: CanonicalDesignSystem,
    *,
    diagnostics: list[ParseDiagnostic] | None = None,
) -> dict[str, Any]:
    report = lint_design(design)
    return {
        "design": design.model_dump(mode="json"),
        "markdown": _STITCH_ADAPTER.export_design_md(design),
        "css_variables": export_theme_css(design),
        "dasa_ui_css": export_dasa_ui_css(design),
        "tailwind_json": export_tailwind_theme(design),
        "tokens_json": export_tokens_json(design),
        "lint_report": report.model_dump(mode="json"),
        "diagnostics": [d.model_dump(mode="json") for d in (diagnostics or [])],
    }


def create_studio_app(
    *,
    state_db: StateDB | None = None,
    config_path: Path | None = None,
) -> FastAPI:
    """Create and configure the local-first FastAPI Studio application."""
    app = FastAPI(title="Radian Design Local Studio", docs_url=None, redoc_url=None)
    db = state_db or StateDB()
    presets = {preset.id: preset for preset in get_curated_presets()}
    session_state: dict[str, Any] = {
        "design": presets["nusantara-saas"].design.model_copy(deep=True),
        "project_root": None,
    }

    if STATIC_DIR.exists():
        app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    @app.get("/", response_class=HTMLResponse)
    async def studio_index() -> HTMLResponse:
        index_file = STATIC_DIR / "index.html"
        if not index_file.exists():
            return HTMLResponse("<h1>Radian Design Studio</h1>", status_code=200)
        return HTMLResponse(index_file.read_text(encoding="utf-8"))

    @app.get("/preview", response_class=HTMLResponse)
    async def live_website_preview(mode: str = "light") -> HTMLResponse:
        """Render a full-bleed standalone live website preview of the active DESIGN.md."""
        design: CanonicalDesignSystem = session_state["design"]
        theme_mode = "dark" if mode == "dark" else "light"
        return HTMLResponse(_render_standalone_live_preview(design, theme_mode))

    @app.get("/api/health")
    async def health() -> dict[str, str]:
        return {"status": "ok", "host": "127.0.0.1"}

    @app.post("/api/system/pick-folder")
    async def pick_local_folder() -> dict[str, Any]:
        """Open a native OS folder picker dialog on the local machine."""
        import asyncio

        def _open_dialog() -> dict[str, Any]:
            try:
                import tkinter as tk
                from tkinter import filedialog

                root = tk.Tk()
                root.withdraw()
                root.attributes("-topmost", True)
                selected = filedialog.askdirectory(title="Select Export Target Folder")
                root.destroy()
                return {"available": True, "path": selected or "", "cancelled": not bool(selected)}
            except Exception as exc:
                return {"available": False, "path": "", "cancelled": True, "error": str(exc)}

        return await asyncio.to_thread(_open_dialog)

    @app.get("/api/fonts/google")
    async def list_google_fonts() -> dict[str, Any]:
        if _GOOGLE_FONTS_CACHE:
            return {
                "source": "cache",
                "count": len(_GOOGLE_FONTS_CACHE),
                "fonts": _GOOGLE_FONTS_CACHE,
            }
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                resp = await client.get("https://fonts.google.com/metadata/fonts")
                resp.raise_for_status()
                raw = resp.text.lstrip()
                if raw.startswith(")]}'"):
                    raw = raw.split("\n", 1)[1] if "\n" in raw else raw[4:]
                import json

                data = json.loads(raw)
                items = [
                    {
                        "family": str(item["family"]),
                        "category": str(item.get("category", "SANS_SERIF")),
                    }
                    for item in data.get("familyMetadataList", [])
                    if isinstance(item, dict) and "family" in item
                ]
                if items:
                    _GOOGLE_FONTS_CACHE.extend(items)
                    return {"source": "google_live", "count": len(items), "fonts": items}
        except (httpx.HTTPError, ValueError):
            return {
                "source": "offline_fallback",
                "count": len(_FALLBACK_GOOGLE_FONTS),
                "fonts": _FALLBACK_GOOGLE_FONTS,
            }
        return {
            "source": "offline_fallback",
            "count": len(_FALLBACK_GOOGLE_FONTS),
            "fonts": _FALLBACK_GOOGLE_FONTS,
        }

    @app.get("/api/projects/recent")
    async def list_recent() -> dict[str, Any]:
        recent = [p.model_dump(mode="json") for p in db.list_recent_projects(limit=10)]
        preset_cards = [
            {
                "id": p.id,
                "title": p.title,
                "category": p.category,
                "tagline": p.tagline,
                "default_mode": p.default_mode,
                "colors": p.design.colors.model_dump(mode="json"),
                "typography": p.design.typography.model_dump(mode="json"),
                "radius_md": p.design.tokens.radius.get("md", "8px"),
            }
            for p in presets.values()
        ]
        return {
            "recent_projects": recent,
            "presets": preset_cards,
            "current": _serialize_workspace(session_state["design"]),
        }

    @app.delete("/api/projects/recent/{project_id}")
    async def remove_recent_project(project_id: str) -> dict[str, bool]:
        deleted = db.delete_recent_project(project_id)
        return {"deleted": deleted}

    @app.post("/api/projects/open")
    async def open_project(req: OpenProjectRequest) -> dict[str, Any]:
        diagnostics: list[ParseDiagnostic] = []
        if req.preset_id:
            preset = presets.get(req.preset_id)
            if preset is None:
                raise HTTPException(status_code=404, detail=f"Unknown preset: {req.preset_id}")
            design = preset.design.model_copy(deep=True)
            session_state["design"] = design
            session_state["project_root"] = None
            return _serialize_workspace(design)

        if req.path:
            target = Path(req.path).expanduser().resolve()
            if not target.exists():
                raise HTTPException(status_code=404, detail=f"File not found: {target}")
            raw_text = target.read_text(encoding="utf-8")
            fmt = req.source_format
            if target.suffix == ".css":
                fmt = "theme-css"
            elif target.suffix == ".json":
                fmt = "tokens-json"
            imported = _parse_by_format(raw_text, fmt)
            design = imported.design
            diagnostics = imported.diagnostics
            session_state["design"] = design
            session_state["project_root"] = target.parent
            report = lint_design(design)
            db.upsert_recent_project(
                name=design.name,
                root_path=str(target.parent),
                design_md_path=str(target),
                lint_error_count=report.error_count,
            )
            return _serialize_workspace(design, diagnostics=diagnostics)

        if req.content is not None:
            imported = _parse_by_format(req.content, req.source_format)
            session_state["design"] = imported.design
            session_state["project_root"] = None
            return _serialize_workspace(imported.design, diagnostics=imported.diagnostics)

        raise HTTPException(status_code=400, detail="Provide preset_id, path, or content.")

    @app.post("/api/tokens/oklch-ramp")
    async def compute_oklch_ramp(req: OklchRampRequest) -> dict[str, Any]:
        try:
            ramp = generate_oklch_ramp(req.primary_hex, req.neutral_hex)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

        design: CanonicalDesignSystem = session_state["design"].model_copy(deep=True)
        if req.name:
            design.name = req.name
        design.colors = ramp.palette
        session_state["design"] = design
        payload = _serialize_workspace(design)
        payload["contrast_scores"] = [s.model_dump(mode="json") for s in ramp.contrast_scores]
        return payload

    @app.post("/api/tokens/auto-fix")
    async def auto_fix_tokens() -> dict[str, Any]:
        fixed = auto_fix_design_contrast(session_state["design"])
        session_state["design"] = fixed
        return _serialize_workspace(fixed)

    @app.post("/api/extract/image")
    async def extract_image(file: Annotated[UploadFile, File()]) -> dict[str, Any]:
        image_bytes = await file.read()
        if not image_bytes:
            raise HTTPException(status_code=400, detail="Uploaded image file is empty.")

        cfg = load_config(config_path)
        outcome = extract_design_from_image(
            image_bytes,
            config=cfg,
            state_db=db,
        )
        session_state["design"] = outcome.design
        payload = _serialize_workspace(outcome.design)
        payload["palette"] = outcome.palette.model_dump(mode="json")
        payload["used_vision_ai"] = outcome.used_vision_ai
        payload["ai_error"] = outcome.ai_error
        payload["warnings"] = outcome.warnings
        return payload

    @app.put("/api/projects/current")
    async def update_current(req: UpdateCurrentRequest) -> dict[str, Any]:
        diagnostics: list[ParseDiagnostic] = []
        if req.design is not None:
            design = req.design
        elif req.markdown is not None:
            imported = _STITCH_ADAPTER.parse_design_md(req.markdown)
            design = imported.design
            diagnostics = imported.diagnostics
        else:
            raise HTTPException(status_code=400, detail="Provide design or markdown payload.")

        session_state["design"] = design
        return _serialize_workspace(design, diagnostics=diagnostics)

    @app.post("/api/export")
    async def export_project(req: ExportRequest) -> dict[str, Any]:
        design: CanonicalDesignSystem = session_state["design"]
        previews: dict[str, str] = {}
        for fmt in req.formats:
            entry = FORMAT_REGISTRY.get(fmt)
            if entry is None:
                raise HTTPException(status_code=400, detail=f"Unsupported export format: {fmt}")
            filename, renderer = entry
            previews[filename] = renderer(design)

        if req.preview_only:
            return {"written_files": [], "previews": previews}

        target_dir = Path(req.target_dir).expanduser()
        allowed_root = session_state.get("project_root")
        try:
            written = export_to_directory(
                design,
                target_dir=target_dir,
                formats=req.formats,
                allowed_root=allowed_root,
            )
        except (PathSecurityError, OSError, ValueError) as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

        if written:
            resolved_dir = target_dir.resolve()
            design_md_candidate = resolved_dir / "DESIGN.md"
            recorded_path = (
                design_md_candidate if design_md_candidate.exists() else written[0]
            )
            report = lint_design(design)
            db.upsert_recent_project(
                name=design.name,
                root_path=str(resolved_dir),
                design_md_path=str(recorded_path),
                lint_error_count=report.error_count,
            )

        return {
            "written_files": [str(p) for p in written],
            "previews": previews,
        }

    @app.get("/api/settings")
    async def get_settings() -> dict[str, Any]:
        return load_config(config_path).model_dump(mode="json")

    @app.put("/api/settings")
    async def update_settings(cfg: GlobalConfig) -> dict[str, Any]:
        saved_path = save_config(cfg, config_path=config_path)
        return {"saved_to": str(saved_path), "config": cfg.model_dump(mode="json")}

    @app.post("/api/settings/test")
    async def test_settings(cfg: GlobalConfig) -> dict[str, Any]:
        valid, models, message = VisionClient(config=cfg).validate_and_list_models()
        return {"valid": valid, "models": models, "message": message}

    @app.post("/api/ai/generate-prompt")
    async def generate_ai_prompt(req: GeneratePromptRequest) -> dict[str, Any]:
        design: CanonicalDesignSystem = session_state["design"]
        cfg = load_config(config_path)
        fallback_prompt = _build_deterministic_prompt(design, req.case_study, req.mode)
        try:
            ai_prompt = VisionClient(config=cfg).generate_master_prompt(
                design, case_study=req.case_study, mode=req.mode
            )
            if ai_prompt:
                return {"used_ai": True, "prompt": ai_prompt, "ai_error": None}
        except VisionExtractionError as exc:
            return {"used_ai": False, "prompt": fallback_prompt, "ai_error": str(exc)}
        return {"used_ai": False, "prompt": fallback_prompt, "ai_error": None}

    @app.post("/api/ai/live-preview")
    async def generate_ai_live_preview(req: GeneratePromptRequest) -> dict[str, Any]:
        design: CanonicalDesignSystem = session_state["design"]
        cfg = load_config(config_path)
        theme_mode = "dark" if req.mode == "dark" else "light"
        cache_key = hashlib.sha256(
            f"{design.model_dump_json()}|{req.case_study}|{theme_mode}".encode()
        ).hexdigest()

        if not req.force_regenerate:
            cached_html = db.get_preview_cache(cache_key)
            if cached_html:
                return {"used_ai": True, "cached": True, "html": cached_html, "ai_error": None}
            fallback_html = _render_standalone_live_preview(design, theme_mode)
            return {"used_ai": False, "cached": False, "html": fallback_html, "ai_error": None}

        fallback_html = _render_standalone_live_preview(design, theme_mode)
        try:
            ai_html = VisionClient(config=cfg).generate_live_preview_html(
                design, case_study=req.case_study, mode=theme_mode
            )
            if "<html" in ai_html.lower() or "<body" in ai_html.lower():
                db.upsert_preview_cache(cache_key=cache_key, html=ai_html)
                return {"used_ai": True, "cached": False, "html": ai_html, "ai_error": None}
        except VisionExtractionError as exc:
            return {"used_ai": False, "cached": False, "html": fallback_html, "ai_error": str(exc)}
        return {"used_ai": False, "cached": False, "html": fallback_html, "ai_error": None}

    return app


def _parse_by_format(content: str, fmt: str):
    if fmt == "theme-css":
        return parse_theme_css(content)
    if fmt == "tokens-json":
        return parse_tokens_json(content)
    return _STITCH_ADAPTER.parse_design_md(content)


def _build_deterministic_prompt(
    design: CanonicalDesignSystem, case_study: str, mode: str
) -> str:
    colors = design.colors.dark if mode == "dark" else design.colors.light
    dos = "\n".join(f"- DO: {item}" for item in design.guidelines.dos)
    donts = "\n".join(f"- DON'T: {item}" for item in design.guidelines.donts)
    md = _STITCH_ADAPTER.export_design_md(design)
    return (
        f"Build a complete, responsive {case_study.replace('-', ' ')} web page for "
        f'"{design.name}" ({mode} mode).\n\n'
        f"## Atmosphere\n{design.atmosphere}\n\n"
        f"## Core Tokens\n"
        f"- Primary: {colors.primary} / On-Primary: {colors.on_primary}\n"
        f"- Surface: {colors.surface} / On-Surface: {colors.on_surface}\n"
        f"- Background: {colors.background} / Border: {colors.border}\n"
        f"- Display Font: {design.typography.font_display or design.typography.font_sans}\n"
        f"- Body Font: {design.typography.font_sans}\n"
        f"- Radius (md): {design.tokens.radius.get('md', '8px')}\n\n"
        f"## Guardrails\n{dos}\n{donts}\n\n"
        f"## DESIGN.md\n{md}"
    )


def _render_standalone_live_preview(design: CanonicalDesignSystem, mode: str) -> str:
    c = design.colors.dark if mode == "dark" else design.colors.light
    radius = design.tokens.radius.get("md", "8px")
    display_font = (design.typography.font_display or design.typography.font_sans).split(",")[0]
    body_font = design.typography.font_sans.split(",")[0]
    fonts_query = f"family={display_font.replace(' ', '+')}:wght@500;600;700"
    if body_font != display_font:
        fonts_query += f"&family={body_font.replace(' ', '+')}:wght@400;500;600"
    atmosphere = (
        design.atmosphere
        or "Accessible, high-craft product experience powered by your DESIGN.md tokens."
    )
    comp_pills = (
        "".join(f'<span class="pill">{comp.name}</span>' for comp in design.components[:6])
        or '<span class="pill">Button</span><span class="pill">Card</span>'
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{design.name} — Live Preview</title>
  <link rel="icon" type="image/svg+xml" href="/static/favicon.svg">
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?{fonts_query}&display=swap">
  <style>
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      margin: 0; background: {c.background}; color: {c.on_background};
      font-family: '{body_font}', system-ui, sans-serif; line-height: 1.55;
    }}
    .wrap {{ max-width: 1140px; margin: 0 auto; padding: 0 24px; }}
    header {{
      position: sticky; top: 0; z-index: 10;
      background: color-mix(in srgb, {c.surface} 88%, transparent);
      backdrop-filter: blur(12px); border-bottom: 1px solid {c.border};
    }}
    .nav-inner {{
      display: flex; justify-content: space-between; align-items: center; padding: 14px 0;
    }}
    .brand {{ font-family: '{display_font}', sans-serif; font-weight: 700; font-size: 20px; }}
    .nav {{ display: flex; gap: 22px; align-items: center; font-size: 14px; font-weight: 500; }}
    .nav a:not(.btn) {{ color: {c.on_surface_variant}; text-decoration: none; }}
    .nav a:not(.btn):hover, .nav a.active-link {{ color: {c.primary}; font-weight: 600; }}
    .btn {{
      display: inline-block; padding: 10px 20px; border-radius: {radius};
      font-weight: 600; text-decoration: none; border: 1px solid transparent; cursor: pointer;
      font-size: 14px;
    }}
    .btn-primary {{ background: {c.primary}; color: {c.on_primary}; }}
    .btn-secondary {{ background: {c.surface}; color: {c.on_surface}; border-color: {c.border}; }}
    .page-view {{ display: none; animation: page-fade 0.22s ease; }}
    .page-view.active {{ display: block; }}
    @keyframes page-fade {{
      from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; }}
    }}
    @keyframes float-a {{
      0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-6px); }}
    }}
    @keyframes float-b {{
      0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(5px); }}
    }}
    @keyframes pulse-orb {{
      0%, 100% {{ transform: scale(1); opacity: 0.9; }}
      50% {{ transform: scale(1.08); opacity: 1; }}
    }}
    @keyframes draw-line {{
      from {{ stroke-dashoffset: 260; }} to {{ stroke-dashoffset: 0; }}
    }}
    .svg-float-a {{ animation: float-a 4.5s ease-in-out infinite; }}
    .svg-float-b {{ animation: float-b 5.2s ease-in-out infinite; }}
    .svg-orb {{ transform-origin: 315px 76px; animation: pulse-orb 4s ease-in-out infinite; }}
    .svg-line {{ stroke-dasharray: 260; animation: draw-line 1.6s ease-out forwards; }}
    .hero {{
      padding: 64px 0 48px; display: grid;
      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
      gap: 32px; align-items: center;
    }}
    .pill {{
      display: inline-block; padding: 4px 12px; border-radius: 999px; font-size: 12px;
      font-weight: 700; background: {c.surface_variant}; color: {c.primary};
    }}
    h1 {{
      font-family: '{display_font}', sans-serif; font-size: clamp(34px, 4.4vw, 54px);
      line-height: 1.08; margin: 14px 0;
    }}
    h2 {{ font-family: '{display_font}', sans-serif; font-size: 32px; margin: 0 0 10px; }}
    h3 {{ font-family: '{display_font}', sans-serif; margin: 0 0 8px; font-size: 19px; }}
    .sub {{ color: {c.on_surface_variant}; font-size: 17px; margin: 0 0 24px; }}
    .cta-row {{ display: flex; gap: 12px; flex-wrap: wrap; }}
    .hero-visual {{
      background: linear-gradient(135deg, {c.primary}, {c.secondary});
      border-radius: {radius}; padding: 24px; color: {c.on_primary};
      box-shadow: 0 20px 40px -12px rgb(15 23 42 / 0.25);
    }}
    .swatch-strip {{
      display: grid; grid-template-columns: repeat(auto-fill, minmax(110px, 1fr)); gap: 12px;
    }}
    .sw-box {{
      height: 58px; border-radius: {radius}; border: 1px solid {c.border}; margin-bottom: 6px;
    }}
    .sw-name {{ font-size: 13px; font-weight: 600; }}
    .sw-hex {{ font-size: 12px; color: {c.on_surface_variant}; font-family: monospace; }}
    .grad-bar {{
      height: 22px; border-radius: {radius}; border: 1px solid {c.border}; margin-top: 14px;
      background: linear-gradient(90deg, {c.surface}, {c.primary}, {c.secondary}, {c.on_surface});
    }}
    .grad-labels {{
      display: flex; justify-content: space-between; font-size: 11px;
      color: {c.on_surface_variant}; margin-top: 6px; font-family: monospace;
    }}
    .comp-row {{ display: flex; gap: 10px; flex-wrap: wrap; align-items: center; }}
    .input-demo {{
      width: 100%; padding: 9px 12px; border-radius: {radius};
      border: 1px solid {c.border}; background: {c.surface}; color: {c.on_surface};
      font-size: 13px;
    }}
    .section {{ padding: 56px 0; border-top: 1px solid {c.border}; }}
    .section-head {{ text-align: center; max-width: 620px; margin: 0 auto 36px; }}
    .grid-3 {{
      display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 20px;
    }}
    .card {{
      background: {c.surface}; color: {c.on_surface}; border: 1px solid {c.border};
      border-radius: {radius}; padding: 24px;
    }}
    .card.featured {{ border: 2px solid {c.primary}; }}
    .step-num {{
      width: 32px; height: 32px; border-radius: 999px; background: {c.primary};
      color: {c.on_primary}; display: inline-flex; align-items: center; justify-content: center;
      font-weight: 700; font-size: 13px; margin-bottom: 12px;
    }}
    .price {{ font-size: 36px; font-weight: 700; margin: 8px 0; }}
    .list {{
      list-style: none; padding: 0; margin: 16px 0; display: grid; gap: 8px; font-size: 14px;
    }}
    details {{
      background: {c.surface}; border: 1px solid {c.border}; border-radius: {radius};
      padding: 14px 18px; margin-bottom: 10px;
    }}
    summary {{ font-weight: 600; cursor: pointer; }}
    footer {{
      border-top: 1px solid {c.border}; padding: 40px 0; margin-top: 32px;
      color: {c.on_surface_variant}; font-size: 13px;
    }}
    .ft-grid {{
      display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 24px;
    }}
  </style>
</head>
<body>
  <header>
    <div class="wrap nav-inner">
      <a class="brand" href="#home" data-nav="home"
         style="color:inherit;text-decoration:none;">{design.name}</a>
      <nav class="nav">
        <a href="#home" data-nav="home" class="active-link">Home</a>
        <a href="#how" data-nav="how">How it Works</a>
        <a href="#pricing" data-nav="pricing">Paket</a>
        <a href="#about" data-nav="about">About</a>
        <a href="#faq" data-nav="faq">FAQ</a>
        <a class="btn btn-primary" href="#pricing" data-nav="pricing">Mulai Sekarang</a>
      </nav>
    </div>
  </header>

  <main class="wrap">
    <div id="page-home" class="page-view active">
    <section class="hero">
      <div>
        <span class="pill">Live DESIGN.md Preview • {mode.upper()}</span>
        <h1>{design.name}</h1>
        <p class="sub">{atmosphere}</p>
        <div class="cta-row">
          <a class="btn btn-primary" href="#pricing" data-nav="pricing">Lihat Paket</a>
          <a class="btn btn-secondary" href="#how" data-nav="how">Pelajari Alurnya</a>
        </div>
      </div>
      <div class="hero-visual" style="position:relative;overflow:hidden;">
        <svg viewBox="0 0 420 230" width="100%"
             style="display:block;border-radius:{radius};" aria-hidden="true">
          <defs>
            <linearGradient id="hero-bg-grad" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stop-color="{c.primary}"/>
              <stop offset="100%" stop-color="{c.secondary}"/>
            </linearGradient>
            <radialGradient id="hero-glow" cx="72%" cy="32%" r="55%">
              <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.38"/>
              <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
            </radialGradient>
          </defs>
          <rect width="420" height="230" rx="12" fill="url(#hero-bg-grad)"/>
          <rect width="420" height="230" rx="12" fill="url(#hero-glow)"/>
          <g stroke="#FFFFFF" stroke-opacity="0.14" stroke-width="1">
            <line x1="0" y1="58" x2="420" y2="58"/><line x1="0" y1="115" x2="420" y2="115"/>
            <line x1="0" y1="172" x2="420" y2="172"/><line x1="105" y1="0" x2="105" y2="230"/>
            <line x1="210" y1="0" x2="210" y2="230"/><line x1="315" y1="0" x2="315" y2="230"/>
          </g>
          <g class="svg-orb">
            <circle cx="315" cy="76" r="54" fill="#FFFFFF" fill-opacity="0.12"/>
            <circle cx="315" cy="76" r="34" fill="#FFFFFF" fill-opacity="0.18"/>
          </g>
          <g class="svg-float-a">
            <rect x="24" y="26" width="210" height="118" rx="12"
                  fill="{c.surface}" stroke="{c.border}"/>
            <circle cx="46" cy="48" r="7" fill="{c.primary}"/>
            <rect x="62" y="42" width="96" height="11" rx="5"
                  fill="{c.on_surface}" fill-opacity="0.85"/>
            <rect x="40" y="72" width="174" height="8" rx="4"
                  fill="{c.on_surface}" fill-opacity="0.18"/>
            <rect x="40" y="88" width="138" height="8" rx="4"
                  fill="{c.on_surface}" fill-opacity="0.14"/>
            <rect x="40" y="108" width="68" height="22" rx="11" fill="{c.primary}"/>
            <rect x="116" y="108" width="68" height="22" rx="11" fill="{c.surface_variant}"/>
          </g>
          <g class="svg-float-b">
            <rect x="168" y="124" width="224" height="84" rx="12"
                  fill="{c.surface}" stroke="{c.border}"/>
            <path class="svg-line"
                  d="M 186 188 L 222 168 L 258 176 L 298 148 L 340 156 L 374 138"
                  fill="none" stroke="{c.primary}" stroke-width="3" stroke-linecap="round"/>
            <circle cx="374" cy="138" r="5" fill="{c.primary}"/>
          </g>
        </svg>
        <div class="card" style="margin-top:12px;padding:16px;">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <strong>Active Design Tokens</strong>
            <span class="pill">{radius}</span>
          </div>
          <p style="margin:6px 0 0;font-size:13px;color:{c.on_surface_variant};">
            Primary <code>{c.primary}</code> • Display <strong>{display_font}</strong>
          </p>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="section-head" style="text-align:left;margin:0 0 22px;">
        <span class="pill">Warna</span>
        <h2 style="margin-top:8px;">Palet Warna Aktif ({mode.upper()})</h2>
        <p class="sub" style="margin:0;">{atmosphere}</p>
      </div>
      <div class="swatch-strip">
        <div><div class="sw-box" style="background:{c.primary};"></div>
          <div class="sw-name">Primary</div><div class="sw-hex">{c.primary}</div></div>
        <div><div class="sw-box" style="background:{c.secondary};"></div>
          <div class="sw-name">Secondary</div><div class="sw-hex">{c.secondary}</div></div>
        <div><div class="sw-box" style="background:{c.surface};"></div>
          <div class="sw-name">Surface</div><div class="sw-hex">{c.surface}</div></div>
        <div><div class="sw-box" style="background:{c.surface_variant};"></div>
          <div class="sw-name">Surface Tray</div><div class="sw-hex">{c.surface_variant}</div></div>
        <div><div class="sw-box" style="background:{c.background};"></div>
          <div class="sw-name">Background</div><div class="sw-hex">{c.background}</div></div>
        <div><div class="sw-box" style="background:{c.on_surface};"></div>
          <div class="sw-name">On Surface</div><div class="sw-hex">{c.on_surface}</div></div>
        <div><div class="sw-box" style="background:{c.success};"></div>
          <div class="sw-name">Success</div><div class="sw-hex">{c.success}</div></div>
        <div><div class="sw-box" style="background:{c.error};"></div>
          <div class="sw-name">Error</div><div class="sw-hex">{c.error}</div></div>
      </div>
      <div class="grad-bar"></div>
      <div class="grad-labels">
        <span>Surface</span><span>Primary</span><span>Secondary</span><span>On Surface</span>
      </div>
    </section>

    <section class="section">
      <div class="section-head" style="text-align:left;margin:0 0 22px;">
        <span class="pill">Komponen DESIGN.md</span>
        <h2 style="margin-top:8px;">Komponen Kustom Sistem Desain Anda</h2>
        <p class="sub" style="margin:0;">
          Seluruh tombol, badge, input, dan kartu di bawah dirender dari {design.name}.
        </p>
      </div>
      <div class="grid-3">
        <div class="card">
          <h3>Buttons &amp; Chips</h3>
          <div class="comp-row" style="margin-top:12px;">
            <span class="btn btn-primary">Primary</span>
            <span class="btn btn-secondary">Secondary</span>
            <span class="pill">Pill Tag</span>
          </div>
        </div>
        <div class="card">
          <h3>Form Field &amp; Status</h3>
          <div style="display:grid;gap:8px;margin-top:12px;">
            <input class="input-demo" type="text" value="dina@nusantara.dev" readonly>
            <div class="comp-row">
              <span class="pill" style="color:{c.success};">✓ Valid</span>
              <span class="pill" style="color:{c.error};">✕ Error</span>
            </div>
          </div>
        </div>
        <div class="card">
          <h3>Komponen Terdaftar ({len(design.components)})</h3>
          <div class="comp-row" style="margin-top:12px;">
            {comp_pills}
          </div>
        </div>
      </div>
    </section>
    </div>

    <section id="page-how" class="page-view section" style="border-top:none;">
      <div class="section-head">
        <span class="pill">How It Works</span>
        <h2>Tiga langkah dari ide ke antarmuka konsisten</h2>
        <p class="sub">Alur kerja terstruktur agar desain dan kode selalu sinkron.</p>
      </div>
      <div class="grid-3">
        <div class="card">
          <span class="step-num">01</span>
          <h3>Definisikan Token</h3>
          <p>Bangun palet OKLCH Light &amp; Dark yang langsung teruji kontras WCAG.</p>
        </div>
        <div class="card">
          <span class="step-num">02</span>
          <h3>Uji di Specimen Nyata</h3>
          <p>Lihat hasil pada Dashboard, Form, Landing Page, dan E-Commerce seketika.</p>
        </div>
        <div class="card">
          <span class="step-num">03</span>
          <h3>Ekspor &amp; Pakai</h3>
          <p>Unduh <code>DESIGN.md</code>, CSS Variables, Tailwind, atau Dasa UI tokens.</p>
        </div>
      </div>
    </section>

    <section id="page-pricing" class="page-view section" style="border-top:none;">
      <div class="section-head">
        <span class="pill">Paket</span>
        <h2>Pilih paket yang sesuai skala tim Anda</h2>
        <p class="sub">Transparan, tanpa biaya tersembunyi, dan siap ditingkatkan kapan saja.</p>
      </div>
      <div class="grid-3">
        <div class="card">
          <h3>Starter</h3>
          <div class="price">Rp0</div>
          <p style="color:{c.on_surface_variant};font-size:14px;">
            Untuk proyek solo &amp; open source.
          </p>
          <ul class="list">
            <li>✓ OKLCH Ramp Generator</li>
            <li>✓ WCAG AA Auditor</li>
            <li>✓ Ekspor DESIGN.md &amp; CSS</li>
          </ul>
          <a class="btn btn-secondary" href="#faq" data-nav="faq"
             style="width:100%;text-align:center;">
            Pilih Starter
          </a>
        </div>
        <div class="card featured">
          <span class="pill">Populer</span>
          <h3 style="margin-top:8px;">Pro Studio</h3>
          <div class="price">Rp199k</div>
          <p style="color:{c.on_surface_variant};font-size:14px;">Untuk tim produk &amp; agensi.</p>
          <ul class="list">
            <li>✓ Semua fitur Starter</li>
            <li>✓ Vision AI BYOK &amp; Ollama</li>
            <li>✓ Multi-Stack Token Sync</li>
          </ul>
          <a class="btn btn-primary" href="#faq" data-nav="faq"
             style="width:100%;text-align:center;">Mulai Pro</a>
        </div>
        <div class="card">
          <h3>Enterprise</h3>
          <div class="price">Custom</div>
          <p style="color:{c.on_surface_variant};font-size:14px;">
            Untuk sistem desain lintas divisi.
          </p>
          <ul class="list">
            <li>✓ Audit Drift Codebase</li>
            <li>✓ Integrasi CI/CD &amp; MCP</li>
            <li>✓ Dukungan Prioritas</li>
          </ul>
          <a class="btn btn-secondary" href="#faq" data-nav="faq"
             style="width:100%;text-align:center;">
            Hubungi Kami
          </a>
        </div>
      </div>
    </section>

    <section id="page-about" class="page-view section" style="border-top:none;">
      <div class="section-head">
        <span class="pill">About</span>
        <h2>Tentang {design.name}</h2>
        <p class="sub">{atmosphere}</p>
      </div>
      <div class="grid-3">
        <div class="card">
          <h3>Prinsip Desain</h3>
          <p>Konsistensi visual, kontras aksesibel WCAG AA+, dan tipografi yang mudah dipindai.</p>
        </div>
        <div class="card">
          <h3>Kecepatan &amp; Deterministik</h3>
          <p>Setiap komponen menggunakan token semantik sehingga perubahan tema terjadi instan.</p>
        </div>
        <div class="card">
          <h3>Siap Produksi</h3>
          <p>Dirancang agar mudah diimplementasikan oleh manusia maupun AI coding agent.</p>
        </div>
      </div>
    </section>

    <section id="page-faq" class="page-view section" style="border-top:none;">
      <div class="section-head">
        <span class="pill">FAQ</span>
        <h2>Pertanyaan Umum</h2>
        <p class="sub">Jawaban cepat seputar penggunaan sistem desain {design.name}.</p>
      </div>
      <details open>
        <summary>Apakah semua komponen ini mengikuti token DESIGN.md aktif?</summary>
        <p style="margin:8px 0 0;color:{c.on_surface_variant};">
          Ya, seluruh warna, tipografi, dan radius di halaman ini dirender dari sistem desain Anda.
        </p>
      </details>
      <details>
        <summary>Bagaimana mengganti ke mode {'Light' if mode == 'dark' else 'Dark'}?</summary>
        <p style="margin:8px 0 0;color:{c.on_surface_variant};">
          Gunakan toggle Light/Dark di Studio atau klik tautan mode di footer.
        </p>
      </details>
    </section>
  </main>

  <footer>
    <div class="wrap ft-grid">
      <div><strong>{design.name}</strong><p>{atmosphere}</p></div>
      <div>
        <strong>Halaman</strong><br>
        <a href="#home" data-nav="home" style="color:inherit;">Home</a> ·
        <a href="#how" data-nav="how" style="color:inherit;">How it Works</a> ·
        <a href="#pricing" data-nav="pricing" style="color:inherit;">Paket</a> ·
        <a href="#about" data-nav="about" style="color:inherit;">About</a> ·
        <a href="#faq" data-nav="faq" style="color:inherit;">FAQ</a>
      </div>
      <div>
        <strong>Mode</strong><br>
        <a href="/preview?mode={'light' if mode == 'dark' else 'dark'}" style="color:{c.primary};">
          Switch to {'Light' if mode == 'dark' else 'Dark'} Mode
        </a>
      </div>
    </div>
  </footer>
  <script>
    document.querySelectorAll("[data-nav]").forEach((el) => {{
      el.addEventListener("click", (e) => {{
        e.preventDefault();
        const page = el.getAttribute("data-nav");
        document.querySelectorAll(".page-view").forEach((v) => v.classList.remove("active"));
        const target = document.getElementById("page-" + page);
        if (target) target.classList.add("active");
        document.querySelectorAll(".nav a[data-nav]").forEach((a) => {{
          a.classList.toggle("active-link", a.getAttribute("data-nav") === page);
        }});
        window.scrollTo({{ top: 0, behavior: "smooth" }});
      }});
    }});
  </script>
</body>
</html>"""

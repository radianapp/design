"""CLI entry point for Radian Design."""

from __future__ import annotations

import argparse
import sys
import threading
import webbrowser
from collections.abc import Sequence
from pathlib import Path

import uvicorn

from radian_design import __version__
from radian_design.adapters.exporter import export_to_directory
from radian_design.adapters.stitch_alpha import StitchAlphaAdapter
from radian_design.linter.auditor import auto_fix_design_contrast, lint_design
from radian_design.storage.state_db import StateDB
from radian_design.studio.app import create_studio_app


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="radian-design",
        description=(
            "Local-first visual DESIGN.md studio, OKLCH token compiler, and WCAG validator."
        ),
    )
    parser.add_argument(
        "--version",
        action="store_true",
        help="Show the installed radian-design version and exit.",
    )

    subparsers = parser.add_subparsers(dest="command")

    studio_parser = subparsers.add_parser(
        "studio",
        help="Launch the local visual DESIGN.md studio on 127.0.0.1.",
    )
    studio_parser.add_argument(
        "--port",
        type=int,
        default=8420,
        help="Local port for the Studio server (default: 8420).",
    )
    studio_parser.add_argument(
        "--no-browser",
        action="store_true",
        help="Start the local server without opening a browser tab.",
    )
    studio_parser.add_argument(
        "--reload",
        action="store_true",
        help="Enable auto-reload when Python source files change.",
    )

    lint_parser = subparsers.add_parser(
        "lint",
        help="Validate DESIGN.md schema and WCAG contrast ratios offline.",
    )
    lint_parser.add_argument(
        "path",
        nargs="?",
        default="DESIGN.md",
        help="Path to DESIGN.md (default: ./DESIGN.md).",
    )
    lint_parser.add_argument(
        "--fix",
        action="store_true",
        help="Auto-fix failing WCAG AA contrast pairs in OKLCH and overwrite the file.",
    )

    export_parser = subparsers.add_parser(
        "export",
        help="Export DESIGN.md to CSS, Tailwind, Dasa UI oklch, or W3C tokens.json.",
    )
    export_parser.add_argument(
        "path",
        nargs="?",
        default="DESIGN.md",
        help="Path to source DESIGN.md (default: ./DESIGN.md).",
    )
    export_parser.add_argument(
        "--target",
        default="theme.css",
        help="Export target format (design-md, theme.css, tailwind, dasa-ui, tokens.json).",
    )
    export_parser.add_argument(
        "--out-dir",
        default=".",
        help="Output directory for exported files (default: current directory).",
    )

    cache_parser = subparsers.add_parser(
        "cache",
        help="Manage local Radian Design state and extraction cache.",
    )
    cache_subparsers = cache_parser.add_subparsers(dest="cache_action")
    cache_subparsers.add_parser(
        "clear",
        help="Clear local recent project history and image extraction cache.",
    )

    return parser


def _handle_cache(action: str | None) -> int:
    if action != "clear":
        print("Usage: radian-design cache clear", file=sys.stderr)
        return 2

    db = StateDB()
    db.clear_all()
    print(f"Cleared local Radian Design state and extraction cache at {db.db_path}.")
    return 0


def _handle_lint(file_path: str, *, auto_fix: bool = False) -> int:
    target = Path(file_path)
    if not target.exists():
        print(f"File not found: {target}", file=sys.stderr)
        return 1

    adapter = StitchAlphaAdapter()
    imported = adapter.parse_design_md(target.read_text(encoding="utf-8"))
    design = imported.design

    if auto_fix:
        design = auto_fix_design_contrast(design)
        target.write_text(adapter.export_design_md(design), encoding="utf-8")

    report = lint_design(design)
    print(f"Lint {target}: {report.error_count} error(s), {report.warning_count} warning(s)")
    for diag in imported.diagnostics:
        loc = f" (line {diag.line})" if diag.line else ""
        print(f"  [{diag.level.upper()}]{loc} {diag.message}")
    for issue in report.issues:
        print(f"  [{issue.severity.upper()}] {issue.code}: {issue.message}")

    return 0 if report.error_count == 0 else 1


def _handle_studio(port: int, *, no_browser: bool, reload: bool = False) -> int:
    url = f"http://127.0.0.1:{port}"
    print(f"Starting Radian Design Local Studio at {url}")
    if not no_browser:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    if reload:
        uvicorn.run(
            "radian_design.studio.app:create_studio_app",
            factory=True,
            host="127.0.0.1",
            port=port,
            reload=True,
            log_level="warning",
        )
    else:
        app = create_studio_app()
        uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")
    return 0


def _handle_export(file_path: str, *, target_fmt: str, out_dir: str) -> int:
    source = Path(file_path)
    if not source.exists():
        print(f"File not found: {source}", file=sys.stderr)
        return 1

    imported = StitchAlphaAdapter().parse_design_md(source.read_text(encoding="utf-8"))
    written = export_to_directory(
        imported.design,
        target_dir=Path(out_dir),
        formats=[target_fmt],
    )
    for out_path in written:
        print(f"Exported: {out_path}")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Run the radian-design CLI and return a POSIX exit code."""
    parser = _build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.version:
        print(f"radian-design {__version__}")
        return 0

    if args.command is None:
        parser.print_help()
        return 0

    if args.command == "cache":
        return _handle_cache(args.cache_action)

    if args.command == "lint":
        return _handle_lint(args.path, auto_fix=args.fix)

    if args.command == "studio":
        return _handle_studio(args.port, no_browser=args.no_browser, reload=args.reload)

    if args.command == "export":
        return _handle_export(args.path, target_fmt=args.target, out_dir=args.out_dir)

    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

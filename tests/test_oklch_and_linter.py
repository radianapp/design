"""Unit tests for OKLCH math, ramp generator, WCAG auditor, auto-fix, and CLI lint."""

from __future__ import annotations

import time
from pathlib import Path

from radian_design.adapters.stitch_alpha import StitchAlphaAdapter
from radian_design.cli import main
from radian_design.core.models import CanonicalDesignSystem
from radian_design.linter.auditor import auto_fix_design_contrast, lint_design
from radian_design.oklch.math import contrast_ratio, oklch_to_hex, rgb_to_oklch
from radian_design.oklch.ramp import generate_oklch_ramp
from radian_design.oklch.wcag import auto_fix_lightness


def test_oklch_roundtrip_and_wcag_contrast_math() -> None:
    """sRGB -> OKLCH -> sRGB round-trip preserves color and WCAG contrast is accurate."""
    ok_l, chroma, hue = rgb_to_oklch(8, 106, 216)  # #086AD8
    reconstructed = oklch_to_hex(ok_l, chroma, hue)
    assert reconstructed == "#086AD8"

    # Black on white is 21.0:1; #94A3B8 on #FFFFFF fails AA (< 4.5:1)
    assert contrast_ratio("#000000", "#FFFFFF") == 21.0
    low_contrast = contrast_ratio("#94A3B8", "#FFFFFF")
    assert low_contrast < 4.5


def test_generate_oklch_ramp_produces_accessible_light_and_dark_tokens() -> None:
    """TC-02: Ramp generator creates >= 12 tokens for Light & Dark passing WCAG AA."""
    start = time.perf_counter()
    result = generate_oklch_ramp("#086AD8", "#64748B")
    elapsed_ms = (time.perf_counter() - start) * 1000

    assert elapsed_ms < 100.0
    light_dump = result.palette.light.model_dump()
    dark_dump = result.palette.dark.model_dump()
    assert len(light_dump) >= 12
    assert len(dark_dump) >= 12

    for score in result.contrast_scores:
        assert score.passes_aa, (
            f"Expected {score.mode} {score.fg_role} on {score.bg_role} "
            f"({score.fg_hex} on {score.bg_hex}) >= 4.5, got {score.ratio}"
        )


def test_auto_fix_lightness_fixes_low_contrast_pair() -> None:
    """TC-05: #94A3B8 on #FFFFFF fails AA and auto_fix_lightness raises it >= 4.5:1."""
    fixed = auto_fix_lightness("#94A3B8", "#FFFFFF", target_ratio=4.5)
    assert contrast_ratio(fixed, "#FFFFFF") >= 4.5


def test_linter_flags_wcag_failure_and_auto_fix_resolves_it() -> None:
    """Linter detects WCAG AA failure and auto_fix_design_contrast fixes all contrast errors."""
    design = CanonicalDesignSystem.default_preset(name="Low Contrast Test")
    design.colors.light.on_surface = "#94A3B8"
    design.colors.light.surface = "#FFFFFF"

    report = lint_design(design)
    assert report.error_count >= 1
    assert any(issue.code == "WCAG_AA_FAIL" and issue.auto_fixable for issue in report.issues)

    fixed_design = auto_fix_design_contrast(design)
    fixed_report = lint_design(fixed_design)
    assert fixed_report.error_count == 0


def test_cli_lint_command_returns_nonzero_on_errors_and_zero_on_valid(
    tmp_path: Path, capsys
) -> None:
    """`radian-design lint` exits 0 on valid DESIGN.md and 1 when WCAG errors exist."""
    adapter = StitchAlphaAdapter()
    valid_design = CanonicalDesignSystem.default_preset(name="Valid CLI Lint")
    valid_path = tmp_path / "valid.md"
    valid_path.write_text(adapter.export_design_md(valid_design), encoding="utf-8")

    assert main(["lint", str(valid_path)]) == 0
    out_ok = capsys.readouterr().out
    assert "0 error" in out_ok.lower()

    bad_design = CanonicalDesignSystem.default_preset(name="Bad CLI Lint")
    bad_design.colors.light.on_surface = "#94A3B8"
    bad_path = tmp_path / "bad.md"
    bad_path.write_text(adapter.export_design_md(bad_design), encoding="utf-8")

    assert main(["lint", str(bad_path)]) == 1
    out_bad = capsys.readouterr().out
    assert "WCAG_AA_FAIL" in out_bad

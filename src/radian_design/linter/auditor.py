"""Schema completeness linter and WCAG 2.1 contrast auditor."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from radian_design.core.models import CanonicalDesignSystem
from radian_design.oklch.wcag import (
    CONTRAST_PAIRS,
    WCAG_AA_NORMAL,
    ContrastPairScore,
    audit_palette_contrast,
    auto_fix_lightness,
)


class LintIssue(BaseModel):
    """Single schema or accessibility issue detected in a design system."""

    code: str
    severity: Literal["error", "warning"]
    message: str
    mode: Literal["light", "dark"] | None = None
    fg_role: str | None = None
    bg_role: str | None = None
    contrast_ratio: float | None = None
    auto_fixable: bool = False


class LintReport(BaseModel):
    """Aggregated lint and WCAG contrast report."""

    error_count: int = 0
    warning_count: int = 0
    issues: list[LintIssue] = Field(default_factory=list)
    contrast_scores: list[ContrastPairScore] = Field(default_factory=list)


def lint_design(design: CanonicalDesignSystem) -> LintReport:
    """Validate required DESIGN.md sections and audit Light/Dark WCAG AA contrast."""
    issues: list[LintIssue] = []

    if not design.name.strip() or design.name == "Untitled Design System":
        issues.append(
            LintIssue(
                code="MISSING_NAME",
                severity="warning",
                message="Design system name is missing or still set to default.",
            )
        )

    if not design.atmosphere.strip():
        issues.append(
            LintIssue(
                code="MISSING_ATMOSPHERE",
                severity="warning",
                message="Atmosphere / Overview section is empty.",
            )
        )

    if not design.components:
        issues.append(
            LintIssue(
                code="EMPTY_COMPONENTS",
                severity="warning",
                message="Components section is empty; Studio will use default specimen rules.",
            )
        )

    if not design.guidelines.dos and not design.guidelines.donts:
        issues.append(
            LintIssue(
                code="EMPTY_GUIDELINES",
                severity="warning",
                message="Do's & Don'ts section is empty.",
            )
        )

    scores = audit_palette_contrast(design.colors)
    for score in scores:
        if not score.passes_aa:
            issues.append(
                LintIssue(
                    code="WCAG_AA_FAIL",
                    severity="error",
                    message=(
                        f"[{score.mode}] {score.fg_role} ({score.fg_hex}) on "
                        f"{score.bg_role} ({score.bg_hex}) has contrast {score.ratio}:1 (< 4.5:1)."
                    ),
                    mode=score.mode,
                    fg_role=score.fg_role,
                    bg_role=score.bg_role,
                    contrast_ratio=score.ratio,
                    auto_fixable=True,
                )
            )

    error_count = sum(1 for item in issues if item.severity == "error")
    warning_count = sum(1 for item in issues if item.severity == "warning")
    return LintReport(
        error_count=error_count,
        warning_count=warning_count,
        issues=issues,
        contrast_scores=scores,
    )


def auto_fix_design_contrast(
    design: CanonicalDesignSystem,
    target_ratio: float = WCAG_AA_NORMAL,
) -> CanonicalDesignSystem:
    """Return a copy of `design` with all failing WCAG pairs auto-fixed in OKLCH."""
    updated = design.model_copy(deep=True)
    for mode_tokens in (updated.colors.light, updated.colors.dark):
        dump = mode_tokens.model_dump()
        for fg_role, bg_role in CONTRAST_PAIRS:
            dump[fg_role] = auto_fix_lightness(
                dump[fg_role],
                dump[bg_role],
                target_ratio=target_ratio,
            )
        validated = mode_tokens.model_validate(dump)
        for key, val in validated.model_dump().items():
            setattr(mode_tokens, key, val)
    return updated

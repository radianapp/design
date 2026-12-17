"""Schema linter and WCAG contrast auditor for DESIGN.md."""

from radian_design.linter.auditor import (
    LintIssue,
    LintReport,
    auto_fix_design_contrast,
    lint_design,
)

__all__ = [
    "LintIssue",
    "LintReport",
    "auto_fix_design_contrast",
    "lint_design",
]

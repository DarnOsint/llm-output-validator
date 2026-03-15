"""Validation report data structure."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class ValidationReport:
    """
    Holds the complete result of a validation run.

    Attributes
    ----------
    passed:
        Names of rules that passed.
    failed:
        Names of rules that failed.
    errors:
        Human-readable error messages for each failed rule.
    warnings:
        Non-fatal advisory messages produced during validation.
    auto_fixed:
        Names of fixes that were applied by the OutputFixer.
    """

    passed: List[str] = field(default_factory=list)
    failed: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    auto_fixed: List[str] = field(default_factory=list)

    # --------------------------------------------------------------------------
    # Derived properties
    # --------------------------------------------------------------------------

    @property
    def is_valid(self) -> bool:
        """Return True when no rules failed."""
        return len(self.failed) == 0

    @property
    def total_rules(self) -> int:
        return len(self.passed) + len(self.failed)

    # --------------------------------------------------------------------------
    # Serialisation helpers
    # --------------------------------------------------------------------------

    def to_dict(self) -> Dict[str, Any]:
        """Return a plain-dict representation of the report."""
        return {
            "is_valid": self.is_valid,
            "total_rules": self.total_rules,
            "passed": self.passed,
            "failed": self.failed,
            "errors": self.errors,
            "warnings": self.warnings,
            "auto_fixed": self.auto_fixed,
        }

    def to_markdown(self) -> str:
        """Return a Markdown-formatted summary of the report."""
        lines: List[str] = [
            "# Validation Report",
            "",
            f"**Status:** {'PASSED' if self.is_valid else 'FAILED'}  ",
            f"**Rules checked:** {self.total_rules}  ",
            f"**Passed:** {len(self.passed)}  ",
            f"**Failed:** {len(self.failed)}  ",
            "",
        ]

        if self.passed:
            lines.append("## Passed Rules")
            for name in self.passed:
                lines.append(f"- {name}")
            lines.append("")

        if self.failed:
            lines.append("## Failed Rules")
            for name in self.failed:
                lines.append(f"- {name}")
            lines.append("")

        if self.errors:
            lines.append("## Errors")
            for err in self.errors:
                lines.append(f"- {err}")
            lines.append("")

        if self.warnings:
            lines.append("## Warnings")
            for warn in self.warnings:
                lines.append(f"- {warn}")
            lines.append("")

        if self.auto_fixed:
            lines.append("## Auto-fixes Applied")
            for fix in self.auto_fixed:
                lines.append(f"- {fix}")
            lines.append("")

        return "\n".join(lines)

    # --------------------------------------------------------------------------
    # Dunder helpers
    # --------------------------------------------------------------------------

    def __repr__(self) -> str:  # pragma: no cover
        status = "PASSED" if self.is_valid else "FAILED"
        return (
            f"<ValidationReport status={status} "
            f"passed={len(self.passed)} failed={len(self.failed)}>"
        )

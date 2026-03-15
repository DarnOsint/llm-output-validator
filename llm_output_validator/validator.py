"""Core OutputValidator class."""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Tuple

from llm_output_validator.reporter import ValidationReport


# A rule is a callable that receives the output string and returns (bool, str)
# where the bool is pass/fail and the str is an error message on failure.
RuleCallable = Callable[[str], Tuple[bool, str]]


class OutputValidator:
    """
    Central validator that aggregates rules and runs them against LLM output.

    Usage
    -----
    >>> from llm_output_validator import OutputValidator
    >>> from llm_output_validator.rules import ContentRules
    >>>
    >>> v = OutputValidator()
    >>> v.add_rule("min_length_100", lambda o: (ContentRules.min_length(o, 100), "Output too short"))
    >>> report = v.validate("Hello")
    >>> report.is_valid
    False
    """

    def __init__(self) -> None:
        # Ordered list of (name, callable) tuples
        self._rules: List[Tuple[str, RuleCallable]] = []
        # Optional fixer callable: (output) -> fixed_output
        self._fixer: Optional[Callable[[str], str]] = None

    # ------------------------------------------------------------------
    # Rule management
    # ------------------------------------------------------------------

    def add_rule(self, name: str, rule: RuleCallable) -> "OutputValidator":
        """
        Register a validation rule.

        Parameters
        ----------
        name:
            A unique human-readable identifier for the rule (used in reports).
        rule:
            A callable ``(output: str) -> (passed: bool, error_message: str)``.
            When ``passed`` is True the ``error_message`` is ignored.

        Returns self to support method chaining.
        """
        if not callable(rule):
            raise TypeError(f"Rule '{name}' must be callable.")
        self._rules.append((name, rule))
        return self

    def remove_rule(self, name: str) -> "OutputValidator":
        """Remove a previously registered rule by name. No-op if not found."""
        self._rules = [(n, r) for n, r in self._rules if n != name]
        return self

    def set_fixer(self, fixer: Callable[[str], str]) -> "OutputValidator":
        """
        Set an auto-fix callable invoked by :meth:`auto_fix`.

        The callable receives the raw output and must return a (possibly
        modified) string.
        """
        self._fixer = fixer
        return self

    @property
    def rule_names(self) -> List[str]:
        """Return the names of all registered rules in registration order."""
        return [name for name, _ in self._rules]

    # ------------------------------------------------------------------
    # Validation interface
    # ------------------------------------------------------------------

    def validate(self, output: Any, *, strict: bool = False) -> ValidationReport:
        """
        Run all registered rules against ``output`` and return a report.

        Parameters
        ----------
        output:
            The LLM-generated string to validate. Non-string values will
            cause every rule to fail with a type error message.
        strict:
            When True, stop evaluation on the first failed rule.

        Returns
        -------
        ValidationReport
        """
        report = ValidationReport()

        if not isinstance(output, str):
            type_err = f"Expected str, got {type(output).__name__}."
            report.errors.append(type_err)
            for name, _ in self._rules:
                report.failed.append(name)
                report.errors.append(f"[{name}] {type_err}")
            return report

        for name, rule in self._rules:
            try:
                passed, message = rule(output)
            except Exception as exc:  # noqa: BLE001
                passed = False
                message = f"Rule raised an exception: {exc}"

            if passed:
                report.passed.append(name)
            else:
                report.failed.append(name)
                report.errors.append(f"[{name}] {message}")
                if strict:
                    break

        return report

    def is_valid(self, output: Any) -> bool:
        """Return True if all registered rules pass for the given output."""
        return self.validate(output).is_valid

    def get_errors(self, output: Any) -> List[str]:
        """Return a list of error messages for all failing rules."""
        return self.validate(output).errors

    def auto_fix(self, output: str) -> Tuple[str, ValidationReport]:
        """
        Attempt to fix ``output`` using the registered fixer, then re-validate.

        If no fixer has been set via :meth:`set_fixer` the output is returned
        unchanged along with its validation report.

        Returns
        -------
        (fixed_output, report)
            ``fixed_output`` is the (possibly repaired) string.
            ``report`` reflects the state *after* the fix attempt.
        """
        if self._fixer is not None:
            try:
                output = self._fixer(output)
            except Exception as exc:  # noqa: BLE001
                # Fixer failed — proceed with original and add a warning
                report = self.validate(output)
                report.warnings.append(f"Auto-fixer raised an exception: {exc}")
                return output, report

        report = self.validate(output)
        return output, report

    # ------------------------------------------------------------------
    # Convenience factory helpers
    # ------------------------------------------------------------------

    @classmethod
    def from_rules(
        cls, rules: Dict[str, RuleCallable]
    ) -> "OutputValidator":
        """
        Build an OutputValidator from a name-to-callable mapping.

        >>> v = OutputValidator.from_rules({
        ...     "is_json": lambda o: (FormatRules.is_json(o), "Not valid JSON"),
        ... })
        """
        instance = cls()
        for name, rule in rules.items():
            instance.add_rule(name, rule)
        return instance

    # ------------------------------------------------------------------
    # Dunder helpers
    # ------------------------------------------------------------------

    def __repr__(self) -> str:  # pragma: no cover
        return f"<OutputValidator rules={self.rule_names}>"

    def __len__(self) -> int:
        return len(self._rules)

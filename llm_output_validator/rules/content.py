"""Content validation rules for LLM outputs."""

from __future__ import annotations

from typing import List


class ContentRules:
    """Rules that validate the textual content of an LLM output string."""

    @staticmethod
    def min_length(output: str, n: int) -> bool:
        """Return True if output has at least n characters."""
        if not isinstance(output, str):
            return False
        return len(output) >= n

    @staticmethod
    def max_length(output: str, n: int) -> bool:
        """Return True if output has at most n characters."""
        if not isinstance(output, str):
            return False
        return len(output) <= n

    @staticmethod
    def contains_all(output: str, keywords: List[str]) -> bool:
        """
        Return True if output contains every keyword in the list.

        Matching is case-insensitive.
        """
        if not isinstance(output, str) or not keywords:
            return True  # vacuously true for empty keyword list
        output_lower = output.lower()
        return all(kw.lower() in output_lower for kw in keywords)

    @staticmethod
    def not_contains(output: str, banned: List[str]) -> bool:
        """
        Return True if output contains none of the banned strings.

        Matching is case-insensitive.
        """
        if not isinstance(output, str) or not banned:
            return True
        output_lower = output.lower()
        return not any(b.lower() in output_lower for b in banned)

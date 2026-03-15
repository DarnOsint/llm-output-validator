"""Format validation rules for LLM outputs."""

from __future__ import annotations

import json
import re
from typing import List


class FormatRules:
    """Rules that validate the structural format of an LLM output string."""

    @staticmethod
    def is_json(output: str) -> bool:
        """Return True if output is valid JSON."""
        if not isinstance(output, str):
            return False
        try:
            json.loads(output)
            return True
        except (json.JSONDecodeError, ValueError):
            return False

    @staticmethod
    def is_yaml(output: str) -> bool:
        """Return True if output is valid YAML."""
        if not isinstance(output, str):
            return False
        try:
            import yaml  # optional dependency

            yaml.safe_load(output)
            return True
        except Exception:
            return False

    @staticmethod
    def is_markdown(output: str) -> bool:
        """
        Return True if output contains at least one Markdown structural element.

        Checks for headings, bold/italic text, code fences, bullet lists,
        numbered lists, blockquotes, or horizontal rules.
        """
        if not isinstance(output, str) or not output.strip():
            return False

        markdown_patterns = [
            r"^#{1,6}\s+\S",          # ATX headings
            r"^\*{3}|^-{3}|^_{3}",   # Horizontal rules
            r"\*\*[^*]+\*\*",         # Bold **text**
            r"\*[^*]+\*",             # Italic *text*
            r"__[^_]+__",             # Bold __text__
            r"_[^_]+_",               # Italic _text_
            r"```",                   # Code fence
            r"`[^`]+`",               # Inline code
            r"^\s*[-*+]\s+\S",        # Unordered list
            r"^\s*\d+\.\s+\S",        # Ordered list
            r"^\s*>",                  # Blockquote
            r"\[.+\]\(.+\)",          # Link
        ]

        for pattern in markdown_patterns:
            if re.search(pattern, output, re.MULTILINE):
                return True
        return False

    @staticmethod
    def has_required_sections(output: str, sections: List[str]) -> bool:
        """
        Return True if output contains all required section headings.

        Sections are matched case-insensitively against Markdown headings
        (# Heading) or plain-text lines that equal the section name.
        """
        if not isinstance(output, str) or not sections:
            return False

        output_lower = output.lower()
        for section in sections:
            section_lower = section.lower()
            # Match as a Markdown heading or as a standalone line
            heading_pattern = rf"^#{1,6}\s+{re.escape(section_lower)}"
            plain_pattern = rf"^{re.escape(section_lower)}\s*$"
            if not (
                re.search(heading_pattern, output_lower, re.MULTILINE)
                or re.search(plain_pattern, output_lower, re.MULTILINE)
            ):
                return False
        return True

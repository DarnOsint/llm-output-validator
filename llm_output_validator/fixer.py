"""Automatic output fixer utilities."""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Optional


class OutputFixer:
    """
    Best-effort automatic fixer for common LLM output problems.

    All methods return the (possibly modified) string and do not raise
    exceptions — if a fix cannot be applied the original string is returned
    unchanged so the caller can always chain calls safely.
    """

    # ------------------------------------------------------------------
    # JSON fixers
    # ------------------------------------------------------------------

    @staticmethod
    def fix_json(output: str) -> str:
        """
        Attempt to repair malformed JSON in output.

        Strategies applied in order:
        1. Strip leading/trailing whitespace and try direct parse.
        2. Extract the first JSON object or array using a regex heuristic.
        3. Strip Markdown code fences (```json ... ```) and retry.
        4. Remove trailing commas before ``}`` or ``]``.
        5. Replace single-quoted strings with double-quoted strings.

        Returns the canonical re-serialised JSON string on success, or the
        original output when all strategies fail.
        """
        if not isinstance(output, str):
            return output

        candidate = output.strip()

        # Strategy 1 — already valid
        try:
            return json.dumps(json.loads(candidate))
        except (json.JSONDecodeError, ValueError):
            pass

        # Strategy 2 — strip markdown code fences
        fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", candidate, re.IGNORECASE)
        if fence_match:
            inner = fence_match.group(1).strip()
            try:
                return json.dumps(json.loads(inner))
            except (json.JSONDecodeError, ValueError):
                candidate = inner

        # Strategy 3 — extract first {...} or [...]
        brace_match = re.search(r"(\{[\s\S]*\}|\[[\s\S]*\])", candidate)
        if brace_match:
            try:
                return json.dumps(json.loads(brace_match.group(1)))
            except (json.JSONDecodeError, ValueError):
                candidate = brace_match.group(1)

        # Strategy 4 — remove trailing commas
        no_trailing = re.sub(r",\s*([}\]])", r"\1", candidate)
        try:
            return json.dumps(json.loads(no_trailing))
        except (json.JSONDecodeError, ValueError):
            pass

        # Strategy 5 — naive single-quote to double-quote replacement
        try:
            single_to_double = re.sub(r"(?<![\\])'", '"', no_trailing)
            return json.dumps(json.loads(single_to_double))
        except (json.JSONDecodeError, ValueError):
            pass

        # All strategies failed — return original
        return output

    # ------------------------------------------------------------------
    # Markdown fixers
    # ------------------------------------------------------------------

    @staticmethod
    def fix_markdown(output: str) -> str:
        """
        Apply lightweight Markdown normalisations.

        - Ensure ATX headings have a space after the ``#`` characters.
        - Ensure unordered list items have a space after the bullet.
        - Normalise Windows line endings to Unix.
        - Strip trailing whitespace from every line.
        - Ensure the string ends with a single newline.
        """
        if not isinstance(output, str):
            return output

        # Normalise line endings
        text = output.replace("\r\n", "\n").replace("\r", "\n")

        lines: List[str] = []
        for line in text.split("\n"):
            # Fix ATX headings missing space: "#Title" -> "# Title"
            line = re.sub(r"^(#{1,6})([^#\s])", r"\1 \2", line)
            # Fix bullet list items missing space: "-item" -> "- item"
            line = re.sub(r"^(\s*[-*+])([^\s])", r"\1 \2", line)
            lines.append(line.rstrip())

        result = "\n".join(lines)
        if not result.endswith("\n"):
            result += "\n"
        return result

    # ------------------------------------------------------------------
    # General fixers
    # ------------------------------------------------------------------

    @staticmethod
    def truncate(output: str, max_len: int) -> str:
        """
        Return output truncated to max_len characters.

        If truncation occurs a ``…`` ellipsis character is appended so the
        caller can detect that content was removed.
        """
        if not isinstance(output, str):
            return output
        if len(output) <= max_len:
            return output
        # Reserve one character for the ellipsis
        return output[: max(0, max_len - 1)] + "\u2026"

    @staticmethod
    def add_missing_fields(
        output: str,
        schema: Dict[str, Any],
        default_value: Optional[Any] = None,
    ) -> str:
        """
        Parse output as JSON and inject any keys declared in schema that are absent.

        ``schema`` is expected to follow JSON Schema conventions:
        ``{"properties": {"field": {...}}, "required": ["field"]}``

        Missing required fields are filled with the field's ``"default"`` value
        from the schema if present, otherwise with ``default_value`` (which
        defaults to ``None`` → JSON ``null``).

        Returns the updated JSON string, or the original output if it cannot
        be parsed as a JSON object.
        """
        if not isinstance(output, str):
            return output

        try:
            data: Dict[str, Any] = json.loads(output)
        except (json.JSONDecodeError, ValueError):
            return output

        if not isinstance(data, dict):
            return output

        required: List[str] = schema.get("required", [])
        properties: Dict[str, Any] = schema.get("properties", {})

        changed = False
        for key in required:
            if key not in data:
                prop = properties.get(key, {})
                data[key] = prop.get("default", default_value)
                changed = True

        if not changed:
            return output
        return json.dumps(data)

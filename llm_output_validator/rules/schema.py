"""Schema validation rules for LLM outputs."""

from __future__ import annotations

import json
from typing import Any, Dict, List, Type

from pydantic import BaseModel, ValidationError


class SchemaRules:
    """Rules that validate whether an LLM output conforms to a data schema."""

    @staticmethod
    def matches_pydantic(output: str | dict, model: Type[BaseModel]) -> bool:
        """
        Return True if output can be parsed into the given Pydantic model.

        Accepts either a JSON string or a pre-parsed dict.
        """
        try:
            data = json.loads(output) if isinstance(output, str) else output
            model.model_validate(data)
            return True
        except (ValidationError, json.JSONDecodeError, TypeError, ValueError):
            return False

    @staticmethod
    def matches_json_schema(output: str | dict, schema: Dict[str, Any]) -> bool:
        """
        Return True if output validates against the given JSON Schema dict.

        Requires the ``jsonschema`` package (optional dependency).
        Raises ImportError with a helpful message if not installed.
        """
        try:
            import jsonschema
        except ImportError as exc:
            raise ImportError(
                "jsonschema is required for matches_json_schema. "
                "Install it with: pip install jsonschema"
            ) from exc

        try:
            data = json.loads(output) if isinstance(output, str) else output
            jsonschema.validate(instance=data, schema=schema)
            return True
        except (jsonschema.ValidationError, json.JSONDecodeError, TypeError, ValueError):
            return False

    @staticmethod
    def has_required_keys(output: str | dict, keys: List[str]) -> bool:
        """
        Return True if the parsed output dict contains all required top-level keys.

        Accepts either a JSON string or a pre-parsed dict.
        """
        try:
            data = json.loads(output) if isinstance(output, str) else output
            if not isinstance(data, dict):
                return False
            return all(k in data for k in keys)
        except (json.JSONDecodeError, TypeError, ValueError):
            return False

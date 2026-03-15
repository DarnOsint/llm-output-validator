"""
examples/schema_enforcement.py
================================

Demonstrates Pydantic model validation, JSON Schema enforcement,
auto-fixing malformed JSON, and adding missing fields automatically.
"""

import json
from typing import List, Optional

from pydantic import BaseModel, Field

from llm_output_validator import OutputFixer, OutputValidator
from llm_output_validator.rules import SchemaRules

# ---------------------------------------------------------------------------
# 1. Define a Pydantic model representing the expected LLM output shape
# ---------------------------------------------------------------------------


class SentimentResult(BaseModel):
    """Expected structure of a sentiment-analysis LLM response."""

    text: str = Field(..., description="The original input text.")
    sentiment: str = Field(..., description="'positive', 'negative', or 'neutral'.")
    confidence: float = Field(..., ge=0.0, le=1.0)
    keywords: List[str] = Field(default_factory=list)
    explanation: Optional[str] = None


# ---------------------------------------------------------------------------
# 2. Pydantic schema enforcement via OutputValidator
# ---------------------------------------------------------------------------

validator = OutputValidator()
validator.add_rule(
    "matches_pydantic_SentimentResult",
    lambda o: (
        SchemaRules.matches_pydantic(o, SentimentResult),
        f"Output does not conform to SentimentResult schema.",
    ),
)

good_json = json.dumps(
    {
        "text": "I love this product!",
        "sentiment": "positive",
        "confidence": 0.97,
        "keywords": ["love", "product"],
        "explanation": "Strong positive language detected.",
    }
)

bad_json = json.dumps(
    {
        "text": "Meh.",
        "sentiment": "neutral",
        # Missing required 'confidence'
        "keywords": [],
    }
)

print("=" * 60)
print("PYDANTIC SCHEMA — GOOD OUTPUT")
print("=" * 60)
print(validator.validate(good_json).to_markdown())

print("=" * 60)
print("PYDANTIC SCHEMA — BAD OUTPUT (missing 'confidence')")
print("=" * 60)
print(validator.validate(bad_json).to_markdown())

# ---------------------------------------------------------------------------
# 3. JSON Schema (dict) enforcement
# ---------------------------------------------------------------------------

json_schema = {
    "type": "object",
    "required": ["answer", "sources"],
    "properties": {
        "answer": {"type": "string"},
        "sources": {"type": "array", "items": {"type": "string"}},
        "confidence": {"type": "number", "minimum": 0, "maximum": 1},
    },
    "additionalProperties": False,
}

schema_validator = OutputValidator()
schema_validator.add_rule(
    "matches_json_schema",
    lambda o: (
        SchemaRules.matches_json_schema(o, json_schema),
        "Output does not conform to the required JSON Schema.",
    ),
)

conformant = json.dumps({"answer": "42", "sources": ["wiki", "arxiv"], "confidence": 0.85})
nonconformant = json.dumps({"answer": "42", "extra_field": True})  # additionalProperties not allowed + missing sources

print("=" * 60)
print("JSON SCHEMA — CONFORMANT OUTPUT")
print("=" * 60)
print(schema_validator.validate(conformant).to_markdown())

print("=" * 60)
print("JSON SCHEMA — NON-CONFORMANT OUTPUT")
print("=" * 60)
print(schema_validator.validate(nonconformant).to_markdown())

# ---------------------------------------------------------------------------
# 4. Auto-fixing malformed JSON with OutputFixer
# ---------------------------------------------------------------------------

fixer = OutputFixer()

malformed_cases = [
    ("Trailing comma",       '{"answer": "yes", "confidence": 0.9,}'),
    ("Markdown code fence",  '```json\n{"answer": "yes", "confidence": 0.9}\n```'),
    ("Single-quoted keys",   "{'answer': 'yes', 'confidence': 0.9}"),
    ("Embedded in prose",    'The result is: {"answer": "yes", "confidence": 0.9} — done.'),
]

print("=" * 60)
print("AUTO-FIX MALFORMED JSON")
print("=" * 60)
for label, raw in malformed_cases:
    fixed = fixer.fix_json(raw)
    status = "OK" if fixed != raw else "UNCHANGED"
    print(f"[{status}] {label}")
    print(f"  Input : {raw[:60]}")
    print(f"  Fixed : {fixed[:60]}")
    print()

# ---------------------------------------------------------------------------
# 5. Add missing fields to a JSON output
# ---------------------------------------------------------------------------

schema_with_defaults = {
    "required": ["answer", "confidence", "model"],
    "properties": {
        "answer":     {"type": "string"},
        "confidence": {"type": "number", "default": 0.0},
        "model":      {"type": "string", "default": "unknown"},
    },
}

incomplete = json.dumps({"answer": "Paris"})

print("=" * 60)
print("ADD MISSING FIELDS")
print("=" * 60)
print("Before:", incomplete)
completed = fixer.add_missing_fields(incomplete, schema_with_defaults)
print("After :", completed)

# ---------------------------------------------------------------------------
# 6. Truncation
# ---------------------------------------------------------------------------

long_output = "A" * 500
truncated = fixer.truncate(long_output, max_len=100)
print("\n" + "=" * 60)
print("TRUNCATION")
print("=" * 60)
print(f"Original length : {len(long_output)}")
print(f"Truncated length: {len(truncated)}")
print(f"Ends with '…'  : {truncated.endswith('…')}")

# ---------------------------------------------------------------------------
# 7. auto_fix on the validator
# ---------------------------------------------------------------------------

auto_validator = OutputValidator()
auto_validator.add_rule(
    "is_valid_json",
    lambda o: (
        SchemaRules.has_required_keys(o, ["answer", "confidence"]),
        "Missing required keys.",
    ),
)
auto_validator.set_fixer(fixer.fix_json)

raw_broken = '```json\n{"answer": "42", "confidence": 0.5}\n```'

print("\n" + "=" * 60)
print("AUTO-FIX + RE-VALIDATE")
print("=" * 60)
fixed_output, final_report = auto_validator.auto_fix(raw_broken)
print("Fixed output:", fixed_output)
print(final_report.to_markdown())

"""
examples/validate_output.py
============================

Demonstrates format, content, and basic schema validation using
OutputValidator, FormatRules, ContentRules, and SchemaRules.
"""

from llm_output_validator import OutputValidator
from llm_output_validator.rules import ContentRules, FormatRules, SchemaRules

# ---------------------------------------------------------------------------
# 1. Build a validator with multiple rule types
# ---------------------------------------------------------------------------

validator = OutputValidator()

validator.add_rule(
    "is_json",
    lambda o: (FormatRules.is_json(o), "Output must be valid JSON."),
)
validator.add_rule(
    "min_length",
    lambda o: (ContentRules.min_length(o, 10), "Output must be at least 10 characters."),
)
validator.add_rule(
    "max_length",
    lambda o: (ContentRules.max_length(o, 1000), "Output must not exceed 1000 characters."),
)
validator.add_rule(
    "no_profanity",
    lambda o: (ContentRules.not_contains(o, ["badword1", "badword2"]), "Output contains banned content."),
)
validator.add_rule(
    "has_required_keys",
    lambda o: (SchemaRules.has_required_keys(o, ["answer", "confidence"]), "Missing required keys: 'answer', 'confidence'."),
)

# ---------------------------------------------------------------------------
# 2. Test with a good output
# ---------------------------------------------------------------------------

good_output = '{"answer": "The capital of France is Paris.", "confidence": 0.99}'

print("=" * 60)
print("GOOD OUTPUT")
print("=" * 60)
report = validator.validate(good_output)
print(report.to_markdown())

# ---------------------------------------------------------------------------
# 3. Test with a bad output
# ---------------------------------------------------------------------------

bad_output = "idk lol"

print("=" * 60)
print("BAD OUTPUT")
print("=" * 60)
report = validator.validate(bad_output)
print(report.to_markdown())

# ---------------------------------------------------------------------------
# 4. Quick helpers
# ---------------------------------------------------------------------------

print("is_valid(good):", validator.is_valid(good_output))
print("is_valid(bad) :", validator.is_valid(bad_output))
print("errors(bad)   :", validator.get_errors(bad_output))

# ---------------------------------------------------------------------------
# 5. Markdown output validation
# ---------------------------------------------------------------------------

md_validator = OutputValidator()
md_validator.add_rule(
    "is_markdown",
    lambda o: (FormatRules.is_markdown(o), "Output does not appear to be Markdown."),
)
md_validator.add_rule(
    "has_sections",
    lambda o: (
        FormatRules.has_required_sections(o, ["Introduction", "Conclusion"]),
        "Output is missing required sections: Introduction, Conclusion.",
    ),
)
md_validator.add_rule(
    "contains_keywords",
    lambda o: (ContentRules.contains_all(o, ["python", "example"]), "Output missing required keywords."),
)

md_output = """
# Introduction

This is a Python example showing how to use the library.

# Conclusion

We hope this example was helpful.
"""

print("\n" + "=" * 60)
print("MARKDOWN OUTPUT")
print("=" * 60)
md_report = md_validator.validate(md_output)
print(md_report.to_markdown())
print("to_dict:", md_report.to_dict())

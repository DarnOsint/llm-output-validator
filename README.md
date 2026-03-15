## 💖 Support This Project — Donations Keep It Free!

Built for the developer and AI agent community. If this saved you hours of work, please consider donating:

- **Bitcoin (BTC):** `bc1pzwa89e05x3ym25729tdduc0t77ktpe2xf24mwlw6ryamx3dz6v9q478eul`
- **Solana (SOL):** `DScse4Skd1JpW3sc7RrdMeJdZVkUpXw6X98B28Uv9Gmp`

Every contribution keeps this project free and actively maintained. Thank you! 🙏

---

# llm-output-validator

A validation library for LLM outputs — enforce schemas, check formats, validate content rules, and reject bad outputs automatically.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![Pydantic v2](https://img.shields.io/badge/pydantic-v2-green.svg)](https://docs.pydantic.dev/)

---

## Features

- **Format validation** — check whether output is valid JSON, YAML, or Markdown; verify required section headings are present
- **Content validation** — enforce minimum/maximum lengths, require specific keywords, block banned strings
- **Schema validation** — validate against Pydantic models, raw JSON Schema dicts, or key-presence checks
- **Auto-fixing** — repair malformed JSON (trailing commas, code fences, single quotes, embedded prose), normalise Markdown, truncate oversized outputs, and inject missing fields
- **Structured reporting** — `ValidationReport` with pass/fail/error/warning/auto-fix lists, exportable to dict or Markdown
- **Composable rule pipeline** — add, remove, and chain rules with a fluent API; stop-on-first-failure `strict` mode
- **Zero mandatory deps beyond Pydantic** — YAML and JSON Schema support are optional extras

---

## Installation

```bash
pip install pydantic>=2.0
pip install llm-output-validator          # once published to PyPI
```

Clone and install locally right now:

```bash
git clone https://github.com/DarnOsint/llm-output-validator.git
cd llm-output-validator
pip install -r requirements.txt
pip install -e .
```

Optional extras:

```bash
pip install pyyaml       # for is_yaml()
pip install jsonschema   # for matches_json_schema()
```

---

## Quick Start

```python
from llm_output_validator import OutputValidator
from llm_output_validator.rules import ContentRules, FormatRules, SchemaRules

validator = OutputValidator()

validator.add_rule(
    "is_json",
    lambda o: (FormatRules.is_json(o), "Output must be valid JSON."),
)
validator.add_rule(
    "min_length",
    lambda o: (ContentRules.min_length(o, 20), "Output is too short."),
)
validator.add_rule(
    "has_required_keys",
    lambda o: (SchemaRules.has_required_keys(o, ["answer", "confidence"]),
               "Missing required keys."),
)

output = '{"answer": "The capital of France is Paris.", "confidence": 0.99}'

report = validator.validate(output)
print(report.is_valid)        # True
print(report.to_markdown())
```

---

## API Reference

### `OutputValidator`

The central orchestrator. All methods return `self` for chaining.

| Method | Description |
|---|---|
| `add_rule(name, rule)` | Register a `(output) -> (bool, str)` callable |
| `remove_rule(name)` | Deregister a rule by name |
| `set_fixer(fixer)` | Set the auto-fix callable |
| `validate(output, strict=False)` | Run all rules; return `ValidationReport` |
| `is_valid(output)` | Return `True` when all rules pass |
| `get_errors(output)` | Return list of error strings |
| `auto_fix(output)` | Fix then re-validate; return `(fixed_str, report)` |
| `from_rules(dict)` | Class method — build from `{name: callable}` mapping |

---

### `FormatRules`

All methods are static and return `bool`.

| Method | Description |
|---|---|
| `is_json(output)` | True if output is valid JSON |
| `is_yaml(output)` | True if output is valid YAML (requires `pyyaml`) |
| `is_markdown(output)` | True if output contains at least one Markdown element |
| `has_required_sections(output, sections)` | True if all section headings are present |

---

### `ContentRules`

All methods are static and return `bool`.

| Method | Description |
|---|---|
| `min_length(output, n)` | True if `len(output) >= n` |
| `max_length(output, n)` | True if `len(output) <= n` |
| `contains_all(output, keywords)` | True if every keyword appears (case-insensitive) |
| `not_contains(output, banned)` | True if no banned string appears (case-insensitive) |

---

### `SchemaRules`

All methods are static and return `bool`.

| Method | Description |
|---|---|
| `matches_pydantic(output, model)` | True if output parses into the Pydantic model |
| `matches_json_schema(output, schema)` | True if output validates against a JSON Schema dict (requires `jsonschema`) |
| `has_required_keys(output, keys)` | True if all keys are present at the top level |

---

### `OutputFixer`

All methods are static and return a string.

| Method | Description |
|---|---|
| `fix_json(output)` | Repair malformed JSON (5 strategies) |
| `fix_markdown(output)` | Normalise headings, bullets, line endings |
| `truncate(output, max_len)` | Hard-truncate to `max_len` chars (appends `…`) |
| `add_missing_fields(output, schema)` | Inject missing required fields using schema defaults |

---

### `ValidationReport`

A dataclass with these fields:

| Field | Type | Description |
|---|---|---|
| `passed` | `List[str]` | Names of rules that passed |
| `failed` | `List[str]` | Names of rules that failed |
| `errors` | `List[str]` | Human-readable error messages |
| `warnings` | `List[str]` | Non-fatal advisory messages |
| `auto_fixed` | `List[str]` | Names of fixes applied |
| `is_valid` | `bool` (property) | `True` when `failed` is empty |

Methods: `to_dict()` → plain dict, `to_markdown()` → formatted string.

---

## Examples

### Pydantic Schema Enforcement

```python
from pydantic import BaseModel
from llm_output_validator import OutputValidator
from llm_output_validator.rules import SchemaRules

class Answer(BaseModel):
    answer: str
    confidence: float

v = OutputValidator()
v.add_rule(
    "pydantic_schema",
    lambda o: (SchemaRules.matches_pydantic(o, Answer), "Schema mismatch."),
)

print(v.is_valid('{"answer": "yes", "confidence": 0.9}'))   # True
print(v.is_valid('{"answer": "yes"}'))                       # False — missing confidence
```

### Auto-Fix Malformed JSON

```python
from llm_output_validator import OutputFixer

fixer = OutputFixer()

# Strips markdown code fences the LLM often wraps JSON in
raw = '```json\n{"key": "value",}\n```'
print(fixer.fix_json(raw))
# {"key": "value"}
```

### Chained Validator with Auto-Fix

```python
from llm_output_validator import OutputFixer, OutputValidator
from llm_output_validator.rules import SchemaRules

fixer = OutputFixer()
v = OutputValidator()
v.add_rule("has_keys", lambda o: (SchemaRules.has_required_keys(o, ["result"]), "Missing 'result'."))
v.set_fixer(fixer.fix_json)

fixed, report = v.auto_fix('```json\n{"result": "done"}\n```')
print(fixed)          # {"result": "done"}
print(report.is_valid)  # True
```

### Content Moderation

```python
from llm_output_validator import OutputValidator
from llm_output_validator.rules import ContentRules

v = OutputValidator()
v.add_rule("no_banned", lambda o: (ContentRules.not_contains(o, ["hate", "violence"]), "Banned content found."))
v.add_rule("min_len",   lambda o: (ContentRules.min_length(o, 50), "Too short."))
v.add_rule("max_len",   lambda o: (ContentRules.max_length(o, 2000), "Too long."))

print(v.is_valid("This is a clean, helpful response of sufficient length. " * 2))  # True
```

Run the bundled examples:

```bash
python examples/validate_output.py
python examples/schema_enforcement.py
```

---

## Project Structure

```
llm-output-validator/
├── llm_output_validator/
│   ├── __init__.py          # Public API re-exports
│   ├── validator.py         # OutputValidator
│   ├── fixer.py             # OutputFixer
│   ├── reporter.py          # ValidationReport
│   └── rules/
│       ├── __init__.py
│       ├── format.py        # FormatRules
│       ├── content.py       # ContentRules
│       └── schema.py        # SchemaRules
├── examples/
│   ├── validate_output.py
│   └── schema_enforcement.py
├── requirements.txt
├── LICENSE
└── README.md
```

---

## Contributing

Pull requests are welcome. For major changes please open an issue first.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-rule`)
3. Add tests alongside your code
4. Open a pull request

---

## License

[MIT](LICENSE) © 2025 DarnOsint

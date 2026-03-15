"""
llm-output-validator
====================

A validation library for LLM outputs.

Enforce schemas, check formats, validate content rules, and reject bad
outputs automatically.

Quick start
-----------
>>> from llm_output_validator import OutputValidator
>>> from llm_output_validator.rules import ContentRules, FormatRules
>>>
>>> v = OutputValidator()
>>> v.add_rule("is_json",      lambda o: (FormatRules.is_json(o),          "Output is not valid JSON"))
>>> v.add_rule("min_length",   lambda o: (ContentRules.min_length(o, 10),  "Output is too short"))
>>>
>>> report = v.validate('{"answer": "42"}')
>>> report.is_valid
True
"""

from llm_output_validator.fixer import OutputFixer
from llm_output_validator.reporter import ValidationReport
from llm_output_validator.rules import ContentRules, FormatRules, SchemaRules
from llm_output_validator.validator import OutputValidator

__all__ = [
    "OutputValidator",
    "OutputFixer",
    "ValidationReport",
    "FormatRules",
    "ContentRules",
    "SchemaRules",
]

__version__ = "0.1.0"
__author__ = "DarnOsint"
__license__ = "MIT"

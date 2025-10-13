"""
FuzzyInfer: Unix-Compliant Fuzzy Inference System

A composable fuzzy logic inference system designed for Unix pipelines.
Stream-first architecture with JSONL serialization.
"""

from fuzzy_infer.core import FuzzyInfer, InferenceResult
from fuzzy_infer.exceptions import (
    FactValidationError,
    FuzzyInferError,
    InferenceError,
    RuleValidationError,
)
from fuzzy_infer.models import Action, Condition, Fact, Rule, RuleBuilder
from fuzzy_infer.jsonl import JSONLStream, KnowledgeBaseIO, FactItem, RuleItem

# Import fluent API components
from fuzzy_infer.fluent import (
    FluentKB,
    FuzzySession,
    Pipeline,
    PatternMatcher,
    FluentRule,
    FluentQueryResult,
    fuzzy,
    when,
    then,
    stream_session,
    FuzzyExpr,
)

__version__ = "2.0.0"
__author__ = "FuzzyInfer Contributors"
__license__ = "MIT"

__all__ = [
    # Core
    "FuzzyInfer",
    "InferenceResult",
    # Models
    "Fact",
    "Rule",
    "Condition",
    "Action",
    "RuleBuilder",
    # Fluent API
    "FluentKB",
    "FuzzySession",
    "Pipeline",
    "PatternMatcher",
    "FluentRule",
    "FluentQueryResult",
    "fuzzy",
    "when",
    "then",
    "stream_session",
    "FuzzyExpr",
    # JSONL
    "JSONLStream",
    "KnowledgeBaseIO",
    "FactItem",
    "RuleItem",
    # Exceptions
    "FuzzyInferError",
    "InferenceError",
    "FactValidationError",
    "RuleValidationError",
]

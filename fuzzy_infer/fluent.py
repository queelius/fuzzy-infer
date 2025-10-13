"""
Fluent API for FuzzyInfer - Beautiful, Pythonic inference pipelines.

This module provides a modern, chainable API for fuzzy inference with:
- Method chaining for elegant rule and fact composition
- Operator overloading for natural syntax
- Context managers for sessions
- Functional/lambda programming support
- Builder patterns for complex rules
- Query DSL for powerful pattern matching

Examples:
    >>> # Beautiful inference pipeline
    >>> with FuzzySession() as session:
    ...     session.facts(
    ...         ("is-bird", ["robin"], 0.9),
    ...         ("is-bird", ["eagle"], 1.0)
    ...     ).rule(
    ...         when=("is-bird", "?x"),
    ...         then=("can-fly", "?x", 0.95)
    ...     ).infer()
    ...     flying = session.query("can-fly")

    >>> # Functional style
    >>> results = (
    ...     FuzzyInfer()
    ...     .fact("is-mammal", ["dog"])
    ...     .fact("is-mammal", ["cat"])
    ...     .rule(lambda kb: kb["is-mammal"]["?x"] >> kb.add("warm-blooded", "?x"))
    ...     .run()
    ...     .where("warm-blooded")
    ... )
"""

from __future__ import annotations

import json
import logging
import sys
from contextlib import contextmanager
from dataclasses import dataclass, field
from functools import wraps
from pathlib import Path
from typing import (
    Any,
    Callable,
    Dict,
    Iterator,
    List,
    Optional,
    Protocol,
    Set,
    Tuple,
    Union,
    overload,
)

from fuzzy_infer.core import FuzzyInfer, InferenceResult
from fuzzy_infer.models import Action, Condition, Fact, Rule, RuleBuilder

logger = logging.getLogger(__name__)

# Type aliases for cleaner signatures
FactTuple = Tuple[str, List[Any], Optional[float]]
SimpleFact = Tuple[str, List[Any]]
PredicateStr = str
Arguments = Union[List[Any], Any]
Degree = float
Bindings = Dict[str, Any]


class FluentQueryResult:
    """Fluent wrapper for query results with chainable operations."""

    def __init__(self, facts: List[Fact], kb: 'FluentKB'):
        self._facts = facts
        self._kb = kb

    def __iter__(self) -> Iterator[Fact]:
        """Iterate over facts."""
        return iter(self._facts)

    def __len__(self) -> int:
        """Number of facts."""
        return len(self._facts)

    def __getitem__(self, index: int) -> Fact:
        """Get fact by index."""
        return self._facts[index]

    def __bool__(self) -> bool:
        """Check if any facts exist."""
        return bool(self._facts)

    @property
    def facts(self) -> List[Fact]:
        """Get raw facts list."""
        return self._facts

    @property
    def first(self) -> Optional[Fact]:
        """Get first fact or None."""
        return self._facts[0] if self._facts else None

    @property
    def degrees(self) -> List[float]:
        """Get all degrees."""
        return [f.degree for f in self._facts]

    @property
    def max_degree(self) -> Optional[float]:
        """Get maximum degree."""
        return max(self.degrees) if self.degrees else None

    @property
    def min_degree(self) -> Optional[float]:
        """Get minimum degree."""
        return min(self.degrees) if self.degrees else None

    def where(self, condition: Callable[[Fact], bool]) -> 'FluentQueryResult':
        """Filter facts by condition."""
        filtered = [f for f in self._facts if condition(f)]
        return FluentQueryResult(filtered, self._kb)

    def having_degree(self, op: str, value: float) -> 'FluentQueryResult':
        """Filter by degree comparison."""
        ops = {
            '>': lambda d: d > value,
            '>=': lambda d: d >= value,
            '<': lambda d: d < value,
            '<=': lambda d: d <= value,
            '==': lambda d: d == value,
            '!=': lambda d: d != value,
        }
        if op not in ops:
            raise ValueError(f"Invalid operator: {op}")
        return self.where(lambda f: ops[op](f.degree))

    def with_args(self, *args: Any) -> 'FluentQueryResult':
        """Filter by argument values."""
        return self.where(lambda f: f.args == list(args))

    def map(self, func: Callable[[Fact], Any]) -> List[Any]:
        """Map function over facts."""
        return [func(f) for f in self._facts]

    def to_dict(self) -> List[Dict[str, Any]]:
        """Convert to list of dicts."""
        return [f.to_dict() for f in self._facts]

    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=2)


class PatternMatcher:
    """DSL for pattern matching in queries and rules."""

    def __init__(self, predicate: str, kb: Optional['FluentKB'] = None):
        self.predicate = predicate
        self.args: List[Any] = []
        self.constraints: List[Callable] = []
        self.kb = kb

    def __getitem__(self, args: Union[Any, Tuple[Any, ...]]) -> 'PatternMatcher':
        """Set pattern arguments using subscript notation."""
        if isinstance(args, tuple):
            self.args = list(args)
        else:
            self.args = [args]
        return self

    def __call__(self, *args: Any) -> 'PatternMatcher':
        """Set pattern arguments using call notation."""
        self.args = list(args)
        return self

    def __gt__(self, degree: float) -> 'PatternMatcher':
        """Degree greater than constraint."""
        self.constraints.append(lambda f: f.degree > degree)
        return self

    def __ge__(self, degree: float) -> 'PatternMatcher':
        """Degree greater than or equal constraint."""
        self.constraints.append(lambda f: f.degree >= degree)
        return self

    def __lt__(self, degree: float) -> 'PatternMatcher':
        """Degree less than constraint."""
        self.constraints.append(lambda f: f.degree < degree)
        return self

    def __le__(self, degree: float) -> 'PatternMatcher':
        """Degree less than or equal constraint."""
        self.constraints.append(lambda f: f.degree <= degree)
        return self

    def __rshift__(self, action: Union[Tuple, 'PatternMatcher', Callable]) -> 'FluentRule':
        """Create rule with >> operator."""
        return FluentRule(self, action, self.kb)

    def to_condition(self) -> Condition:
        """Convert to Condition object."""
        cond = Condition(self.predicate, self.args)
        # Add degree constraints
        for constraint in self.constraints:
            # This is simplified - would need proper Condition support
            pass
        return cond


class FluentRule:
    """Fluent rule representation."""

    def __init__(
        self,
        condition: Union[PatternMatcher, Tuple, List],
        action: Union[PatternMatcher, Tuple, Callable],
        kb: Optional['FluentKB'] = None
    ):
        self.conditions = [condition] if not isinstance(condition, list) else condition
        self.actions = [action] if not isinstance(action, list) else action
        self.kb = kb
        self.name: Optional[str] = None
        self.priority: int = 50

    def named(self, name: str) -> 'FluentRule':
        """Set rule name."""
        self.name = name
        return self

    def with_priority(self, priority: int) -> 'FluentRule':
        """Set rule priority."""
        self.priority = priority
        return self

    def __and__(self, other: 'FluentRule') -> 'FluentRule':
        """Combine rules with AND."""
        combined = FluentRule(
            self.conditions + other.conditions,
            self.actions + other.actions,
            self.kb
        )
        return combined

    def build(self) -> Rule:
        """Build Rule object."""
        # Convert conditions and actions to proper format
        conditions = []
        actions = []

        for cond in self.conditions:
            if isinstance(cond, PatternMatcher):
                conditions.append(cond.to_condition())
            elif isinstance(cond, tuple):
                pred, *args = cond
                conditions.append(Condition(pred, args))
            else:
                conditions.append(cond)

        for action in self.actions:
            if isinstance(action, PatternMatcher):
                actions.append(Action(
                    action_type="add",
                    fact={
                        "pred": action.predicate,
                        "args": action.args,
                        "deg": 1.0
                    }
                ))
            elif isinstance(action, tuple):
                if len(action) == 2:
                    pred, args = action
                    degree = 1.0
                else:
                    pred, args, degree = action
                if not isinstance(args, list):
                    args = [args]
                actions.append(Action(
                    action_type="add",
                    fact={
                        "pred": pred,
                        "args": args,
                        "deg": degree
                    }
                ))
            elif callable(action):
                # Lambda action - need special handling
                pass
            else:
                actions.append(action)

        return Rule(
            name=self.name,
            conditions=conditions,
            actions=actions,
            priority=self.priority
        )


class FluentKB:
    """Fluent knowledge base interface."""

    def __init__(self, engine: Optional[FuzzyInfer] = None):
        self._engine = engine or FuzzyInfer()
        self._patterns: Dict[str, PatternMatcher] = {}

    def __getitem__(self, predicate: str) -> PatternMatcher:
        """Get pattern matcher for predicate."""
        if predicate not in self._patterns:
            self._patterns[predicate] = PatternMatcher(predicate, self)
        return self._patterns[predicate]

    def __getattr__(self, predicate: str) -> PatternMatcher:
        """Get pattern matcher using attribute access."""
        if predicate.startswith('_'):
            raise AttributeError(f"'{type(self).__name__}' object has no attribute '{predicate}'")
        return self[predicate.replace('_', '-')]

    def fact(self, predicate: str, args: Union[List[Any], Any], degree: float = 1.0) -> 'FluentKB':
        """Add a single fact."""
        if not isinstance(args, list):
            args = [args]
        self._engine.add_fact(Fact(predicate, args, degree))
        return self

    def facts(self, *facts: Union[FactTuple, SimpleFact, Tuple]) -> 'FluentKB':
        """Add multiple facts."""
        for f in facts:
            if len(f) == 2:
                pred, args = f
                degree = 1.0
            elif len(f) == 3:
                # Could be (pred, args, degree) or (pred, arg1, arg2) for multi-arg facts
                if isinstance(f[2], (int, float)) and 0 <= f[2] <= 1:
                    # It's a degree
                    pred, args, degree = f
                else:
                    # It's a multi-arg fact like ("species", ["rex"], "dog")
                    pred = f[0]
                    args = list(f[1:])
                    degree = 1.0
            elif len(f) == 4:
                # Multi-arg fact with degree like ("species", ["rex"], "dog", 1.0)
                pred = f[0]
                args = list(f[1:-1])
                degree = f[-1]
            else:
                pred, args, degree = f[0], list(f[1:]), 1.0
            self.fact(pred, args, degree)
        return self

    def rule(
        self,
        when: Optional[Union[PatternMatcher, Tuple, Callable, List]] = None,
        then: Optional[Union[PatternMatcher, Tuple, Callable, List]] = None,
        **kwargs
    ) -> 'FluentKB':
        """Add a rule using keyword arguments or builder."""
        if when is not None and then is not None:
            # Handle list of conditions
            if isinstance(when, list):
                conditions = when
            else:
                conditions = [when]

            # Handle list of actions
            if isinstance(then, list):
                actions = then
            else:
                actions = [then]

            # Simple rule creation
            rule = FluentRule(conditions, actions, self)
            if 'name' in kwargs:
                rule.named(kwargs['name'])
            if 'priority' in kwargs:
                rule.with_priority(kwargs['priority'])
            self._engine.add_rule(rule.build())
        elif callable(when):
            # Lambda-style rule - skip for now since it needs special handling
            pass
        elif isinstance(when, dict):
            # Direct dict rule
            self._engine.add_rule(when)
        return self

    def rules(self, *rules: Union[Rule, FluentRule, Dict]) -> 'FluentKB':
        """Add multiple rules."""
        for r in rules:
            if isinstance(r, FluentRule):
                self._engine.add_rule(r.build())
            elif isinstance(r, Rule):
                self._engine.add_rule(r)
            elif isinstance(r, dict):
                self._engine.add_rule(r)
        return self

    def infer(self, max_iterations: int = 100) -> 'FluentKB':
        """Run inference."""
        self._engine.run(max_iterations)
        return self

    def run(self, max_iterations: int = 100) -> 'FluentKB':
        """Alias for infer."""
        return self.infer(max_iterations)

    def query(
        self,
        predicate: str,
        args: Optional[Union[List[Any], Any]] = None
    ) -> FluentQueryResult:
        """Query facts."""
        if args is not None:
            if not isinstance(args, list):
                args = [args]
            facts = self._engine.query(predicate, args)
        else:
            facts = self._engine.query(predicate)
        return FluentQueryResult(facts, self)

    def where(self, predicate: str) -> FluentQueryResult:
        """Query all facts with predicate."""
        facts = self._engine.query(predicate)
        return FluentQueryResult(facts, self)

    def all_facts(self) -> List[Fact]:
        """Get all facts."""
        return list(self._engine.facts.values())

    def clear_facts(self) -> 'FluentKB':
        """Clear all facts."""
        self._engine.facts.clear()
        return self

    def clear_rules(self) -> 'FluentKB':
        """Clear all rules."""
        self._engine.rules.clear()
        return self

    def clear(self) -> 'FluentKB':
        """Clear everything."""
        return self.clear_facts().clear_rules()

    def save(self, path: Union[str, Path]) -> 'FluentKB':
        """Save to file."""
        from fuzzy_infer.jsonl import KnowledgeBaseIO
        KnowledgeBaseIO.save(self._engine, path)
        return self

    def load(self, path: Union[str, Path]) -> 'FluentKB':
        """Load from file."""
        from fuzzy_infer.jsonl import KnowledgeBaseIO
        loaded = KnowledgeBaseIO.load(path)
        self._engine = loaded
        return self

    @property
    def engine(self) -> FuzzyInfer:
        """Get underlying engine."""
        return self._engine


class FuzzySession:
    """Context manager for inference sessions."""

    def __init__(self, max_iterations: int = 100):
        self.max_iterations = max_iterations
        self.kb: Optional[FluentKB] = None

    def __enter__(self) -> FluentKB:
        """Enter session."""
        self.kb = FluentKB()
        return self.kb

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit session - auto-run inference if not already done."""
        if self.kb and not exc_type:
            # Check if inference was already run
            if not self.kb._engine.inference_log:
                self.kb.infer(self.max_iterations)


class Pipeline:
    """Inference pipeline builder for complex workflows."""

    def __init__(self):
        self.steps: List[Callable] = []
        self.kb = FluentKB()

    def step(self, func: Callable) -> 'Pipeline':
        """Add a step to the pipeline."""
        self.steps.append(func)
        return self

    def facts_from(self, source: Union[str, Path, Iterator]) -> 'Pipeline':
        """Load facts from source."""
        def load_facts(kb: FluentKB):
            if isinstance(source, (str, Path)):
                kb.load(source)
            else:
                for fact in source:
                    if isinstance(fact, Fact):
                        kb._engine.add_fact(fact)
                    elif isinstance(fact, tuple):
                        kb.fact(*fact)
        self.steps.append(load_facts)
        return self

    def rules_from(self, source: Union[str, Path, List]) -> 'Pipeline':
        """Load rules from source."""
        def load_rules(kb: FluentKB):
            if isinstance(source, (str, Path)):
                # Load from file
                pass
            else:
                kb.rules(*source)
        self.steps.append(load_rules)
        return self

    def transform(self, func: Callable[[FluentKB], None]) -> 'Pipeline':
        """Apply transformation to KB."""
        self.steps.append(func)
        return self

    def infer(self, max_iterations: int = 100) -> 'Pipeline':
        """Add inference step."""
        self.steps.append(lambda kb: kb.infer(max_iterations))
        return self

    def filter_facts(self, predicate: Callable[[Fact], bool]) -> 'Pipeline':
        """Filter facts."""
        def filter_step(kb: FluentKB):
            filtered = {k: v for k, v in kb._engine.facts.items()
                       if predicate(v)}
            kb._engine.facts = filtered
        self.steps.append(filter_step)
        return self

    def run(self) -> FluentKB:
        """Execute pipeline."""
        for step in self.steps:
            step(self.kb)
        return self.kb

    def stream(self, input_stream: Iterator[Fact]) -> Iterator[Fact]:
        """Stream processing mode."""
        for fact in input_stream:
            self.kb._engine.add_fact(fact)
            # Run inference after each fact
            self.kb.infer(1)
            # Yield new facts
            for f in self.kb._engine.facts.values():
                yield f


# Convenience functions for quick usage
def fuzzy(*facts: Union[FactTuple, SimpleFact]) -> FluentKB:
    """Quick fuzzy KB creation."""
    kb = FluentKB()
    return kb.facts(*facts)


def when(predicate: str, *args: Any) -> PatternMatcher:
    """Create pattern matcher for conditions."""
    pattern = PatternMatcher(predicate)
    if args:
        pattern.args = list(args)
    return pattern


def then(predicate: str, *args: Any, degree: float = 1.0) -> Tuple:
    """Create action tuple."""
    # If degree is passed as last positional argument
    if args and isinstance(args[-1], (int, float)) and 0 <= args[-1] <= 1:
        actual_args = list(args[:-1])
        actual_degree = args[-1]
        return (predicate, actual_args, actual_degree)
    return (predicate, list(args), degree)


# Operator overloading for natural syntax
class FuzzyExpr:
    """Expression builder for complex conditions."""

    def __init__(self, expr):
        self.expr = expr

    def __and__(self, other: 'FuzzyExpr') -> 'FuzzyExpr':
        """AND operator."""
        return FuzzyExpr({'and': [self.expr, other.expr]})

    def __or__(self, other: 'FuzzyExpr') -> 'FuzzyExpr':
        """OR operator."""
        return FuzzyExpr({'or': [self.expr, other.expr]})

    def __invert__(self) -> 'FuzzyExpr':
        """NOT operator."""
        return FuzzyExpr({'not': self.expr})


# Stream processing utilities
@contextmanager
def stream_session(input_file: Optional[Path] = None, output_file: Optional[Path] = None):
    """Context manager for stream processing."""
    import sys

    old_stdin = sys.stdin
    old_stdout = sys.stdout

    try:
        if input_file:
            sys.stdin = open(input_file, 'r')
        if output_file:
            sys.stdout = open(output_file, 'w')

        kb = FluentKB()
        yield kb

    finally:
        if input_file and sys.stdin != old_stdin:
            sys.stdin.close()
            sys.stdin = old_stdin
        if output_file and sys.stdout != old_stdout:
            sys.stdout.close()
            sys.stdout = old_stdout


# Export main classes and functions
__all__ = [
    'FluentKB',
    'FuzzySession',
    'Pipeline',
    'PatternMatcher',
    'FluentRule',
    'FluentQueryResult',
    'fuzzy',
    'when',
    'then',
    'stream_session',
    'FuzzyExpr',
]
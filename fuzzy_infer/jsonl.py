#!/usr/bin/env python3
"""
JSONL-based serialization for FuzzyInfer.

Pure JSONL format - one JSON object per line.
No backwards compatibility with old JSON/YAML formats.
"""

import json
import sys
from pathlib import Path
from typing import Iterator, TextIO, Dict, Any, Optional, Union
from dataclasses import dataclass, asdict
import logging

from fuzzy_infer.models import Fact, Rule

logger = logging.getLogger(__name__)


@dataclass
class JSONLItem:
    """Base class for JSONL items."""
    type: str

    def to_jsonl(self) -> str:
        """Convert to JSONL string."""
        return json.dumps(asdict(self), separators=(',', ':'))


@dataclass
class FactItem(JSONLItem):
    """JSONL representation of a fact."""
    type: str = "fact"
    pred: str = ""
    args: list = None
    deg: float = 1.0
    _inferred: Optional[bool] = None  # Extra field for metadata

    def __post_init__(self):
        if self.args is None:
            self.args = []
        self.deg = max(0.0, min(1.0, self.deg))

    @classmethod
    def from_fact(cls, fact: Fact) -> 'FactItem':
        """Create from Fact object."""
        return cls(
            pred=fact.predicate,
            args=list(fact.args),
            deg=fact.degree
        )

    def to_fact(self) -> Fact:
        """Convert to Fact object."""
        return Fact(self.pred, self.args, self.deg)


@dataclass
class RuleItem(JSONLItem):
    """JSONL representation of a rule."""
    type: str = "rule"
    name: Optional[str] = None
    cond: list = None
    actions: list = None
    priority: int = 50

    def __post_init__(self):
        if self.cond is None:
            self.cond = []
        if self.actions is None:
            self.actions = []

    @classmethod
    def from_rule(cls, rule: Rule) -> 'RuleItem':
        """Create from Rule object."""
        # Convert Condition and Action objects to dicts
        conditions = []
        for cond in rule.conditions:
            if hasattr(cond, 'to_dict'):
                conditions.append(cond.to_dict())
            else:
                conditions.append(cond)

        actions = []
        for action in rule.actions:
            if hasattr(action, 'to_dict'):
                actions.append(action.to_dict())
            else:
                actions.append(action)

        return cls(
            name=rule.name,
            cond=conditions,
            actions=actions,
            priority=rule.priority or 50
        )

    def to_rule(self) -> Rule:
        """Convert to Rule object."""
        from fuzzy_infer.models import Condition, Action

        # Convert conditions to Condition objects
        conditions = []
        for cond in self.cond:
            if isinstance(cond, dict):
                conditions.append(Condition.from_dict(cond))
            else:
                conditions.append(cond)

        # Convert actions to Action objects
        actions = []
        for action in self.actions:
            if isinstance(action, dict):
                actions.append(Action.from_dict(action))
            else:
                actions.append(action)

        return Rule(
            name=self.name,
            conditions=conditions,
            actions=actions,
            priority=self.priority
        )


class JSONLStream:
    """Stream processor for JSONL data."""

    def __init__(self, input_stream: Optional[TextIO] = None):
        """Initialize with optional input stream."""
        self.input_stream = input_stream or sys.stdin

    def read(self) -> Iterator[Dict[str, Any]]:
        """Read JSONL items from stream."""
        for line_num, line in enumerate(self.input_stream, 1):
            line = line.strip()

            # Skip empty lines and comments
            if not line or line.startswith('#'):
                continue

            try:
                yield json.loads(line)
            except json.JSONDecodeError as e:
                logger.error(f"Line {line_num}: Invalid JSON - {e}")
                continue

    def write(self, items: Iterator[Dict[str, Any]],
             output: Optional[TextIO] = None) -> None:
        """Write items as JSONL."""
        output = output or sys.stdout

        for item in items:
            json.dump(item, output, separators=(',', ':'))
            output.write('\n')
            output.flush()

    def parse(self) -> Iterator[Union[Fact, Rule, Dict]]:
        """Parse stream into Fact/Rule objects."""
        for item in self.read():
            item_type = item.get('type', 'fact')

            try:
                if item_type == 'fact':
                    # Filter out extra fields
                    fact_fields = {'type', 'pred', 'args', 'deg', '_inferred'}
                    filtered = {k: v for k, v in item.items() if k in fact_fields}
                    yield FactItem(**filtered).to_fact()
                elif item_type == 'rule':
                    yield RuleItem(**item).to_rule()
                else:
                    # Pass through unknown types
                    yield item
            except Exception as e:
                logger.error(f"Failed to parse {item_type}: {e}")
                continue


class KnowledgeBaseIO:
    """I/O operations for knowledge bases in JSONL format."""

    @staticmethod
    def save(kb: 'FuzzyInfer', path: Union[str, Path]) -> None:
        """Save knowledge base to JSONL file."""
        path = Path(path)

        with open(path, 'w') as f:
            # Write facts
            for fact in kb.get_facts():
                item = FactItem.from_fact(fact)
                f.write(item.to_jsonl() + '\n')

            # Write rules
            for rule in kb.get_rules():
                item = RuleItem.from_rule(rule)
                f.write(item.to_jsonl() + '\n')

    @staticmethod
    def load(path: Union[str, Path]) -> 'FuzzyInfer':
        """Load knowledge base from JSONL file."""
        from fuzzy_infer.core import FuzzyInfer

        path = Path(path)
        kb = FuzzyInfer()

        with open(path) as f:
            stream = JSONLStream(f)
            for obj in stream.parse():
                if isinstance(obj, Fact):
                    kb.add_fact(obj)
                elif isinstance(obj, Rule):
                    kb.add_rule(obj)

        return kb

    @staticmethod
    def append(kb: 'FuzzyInfer', path: Union[str, Path]) -> None:
        """Append knowledge base to existing JSONL file."""
        path = Path(path)

        with open(path, 'a') as f:
            for fact in kb.get_facts():
                item = FactItem.from_fact(fact)
                f.write(item.to_jsonl() + '\n')

            for rule in kb.get_rules():
                item = RuleItem.from_rule(rule)
                f.write(item.to_jsonl() + '\n')


def validate_jsonl(path: Union[str, Path], strict: bool = False) -> tuple[int, list[str]]:
    """
    Validate a JSONL file.

    Returns:
        (valid_count, errors)
    """
    path = Path(path)
    errors = []
    valid_count = 0

    with open(path) as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()

            if not line or line.startswith('#'):
                continue

            try:
                item = json.loads(line)

                # Basic validation
                if 'type' not in item:
                    if strict:
                        errors.append(f"Line {line_num}: Missing 'type' field")
                        continue
                    item['type'] = 'fact'

                if item['type'] == 'fact':
                    if 'pred' not in item:
                        errors.append(f"Line {line_num}: Fact missing predicate")
                        continue
                    if 'args' not in item:
                        errors.append(f"Line {line_num}: Fact missing arguments")
                        continue

                elif item['type'] == 'rule':
                    if 'cond' not in item:
                        errors.append(f"Line {line_num}: Rule missing conditions")
                        continue
                    if 'actions' not in item:
                        errors.append(f"Line {line_num}: Rule missing actions")
                        continue

                valid_count += 1

            except json.JSONDecodeError as e:
                errors.append(f"Line {line_num}: Invalid JSON - {e}")

    return valid_count, errors
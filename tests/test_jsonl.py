#!/usr/bin/env python3
"""Comprehensive tests for the JSONL module."""

import json
import tempfile
from pathlib import Path
from io import StringIO
import pytest

from fuzzy_infer.jsonl import (
    JSONLItem, FactItem, RuleItem, JSONLStream,
    KnowledgeBaseIO, validate_jsonl
)
from fuzzy_infer.models import Fact, Rule, Condition, Action
from fuzzy_infer.core import FuzzyInfer


class TestJSONLItem:
    """Test the base JSONLItem class."""

    def test_to_jsonl(self):
        """Test conversion to JSONL string."""
        item = JSONLItem(type="test")
        result = item.to_jsonl()
        assert result == '{"type":"test"}'

        # Verify it's valid JSON
        parsed = json.loads(result)
        assert parsed["type"] == "test"


class TestFactItem:
    """Test the FactItem dataclass."""

    def test_init_defaults(self):
        """Test FactItem initialization with defaults."""
        fact = FactItem()
        assert fact.type == "fact"
        assert fact.pred == ""
        assert fact.args == []
        assert fact.deg == 1.0
        assert fact._inferred is None

    def test_init_with_values(self):
        """Test FactItem initialization with values."""
        fact = FactItem(pred="is-animal", args=["cat"], deg=0.8)
        assert fact.pred == "is-animal"
        assert fact.args == ["cat"]
        assert fact.deg == 0.8

    def test_degree_clamping(self):
        """Test that degrees are clamped to [0, 1]."""
        fact1 = FactItem(deg=1.5)
        assert fact1.deg == 1.0

        fact2 = FactItem(deg=-0.5)
        assert fact2.deg == 0.0

        fact3 = FactItem(deg=0.7)
        assert fact3.deg == 0.7

    def test_from_fact(self):
        """Test creating FactItem from Fact object."""
        fact = Fact("is-person", ["alice"], 0.9)
        item = FactItem.from_fact(fact)

        assert item.pred == "is-person"
        assert item.args == ["alice"]
        assert item.deg == 0.9

    def test_to_fact(self):
        """Test converting FactItem to Fact object."""
        item = FactItem(pred="is-tall", args=["bob"], deg=0.7)
        fact = item.to_fact()

        assert isinstance(fact, Fact)
        assert fact.predicate == "is-tall"
        assert fact.args == ["bob"]  # args are stored as list
        assert fact.degree == 0.7

    def test_to_jsonl_fact(self):
        """Test JSONL serialization of FactItem."""
        item = FactItem(pred="is-animal", args=["dog", "mammal"], deg=0.95)
        jsonl = item.to_jsonl()

        # Parse and verify
        parsed = json.loads(jsonl)
        assert parsed["type"] == "fact"
        assert parsed["pred"] == "is-animal"
        assert parsed["args"] == ["dog", "mammal"]
        assert parsed["deg"] == 0.95


class TestRuleItem:
    """Test the RuleItem dataclass."""

    def test_init_defaults(self):
        """Test RuleItem initialization with defaults."""
        rule = RuleItem()
        assert rule.type == "rule"
        assert rule.name is None
        assert rule.cond == []
        assert rule.actions == []
        assert rule.priority == 50

    def test_init_with_values(self):
        """Test RuleItem initialization with values."""
        rule = RuleItem(
            name="test-rule",
            cond=[{"pred": "is-bird", "args": ["?x"]}],
            actions=[{"action": "add", "fact": {"pred": "can-fly", "args": ["?x"]}}],
            priority=75
        )
        assert rule.name == "test-rule"
        assert len(rule.cond) == 1
        assert len(rule.actions) == 1
        assert rule.priority == 75

    def test_from_rule(self):
        """Test creating RuleItem from Rule object."""
        # Create a rule
        condition = Condition("is-mammal", ["?x"])
        action = Action("add", {"pred": "warm-blooded", "args": ["?x"], "deg": 1.0})
        rule = Rule(
            name="mammal-rule",
            conditions=[condition],
            actions=[action],
            priority=60
        )

        # Convert to RuleItem
        item = RuleItem.from_rule(rule)

        assert item.name == "mammal-rule"
        assert item.priority == 60
        assert len(item.cond) == 1
        assert len(item.actions) == 1

        # Check condition conversion
        cond_dict = item.cond[0]
        assert cond_dict["pred"] == "is-mammal"  # to_dict returns 'pred'
        assert cond_dict["args"] == ["?x"]

        # Check action conversion
        action_dict = item.actions[0]
        assert action_dict["action"] == "add"
        assert action_dict["fact"]["pred"] == "warm-blooded"

    def test_to_rule(self):
        """Test converting RuleItem to Rule object."""
        item = RuleItem(
            name="bird-rule",
            cond=[{
                "pred": "is-bird",  # from_dict expects 'pred'
                "args": ["?x"]
            }],
            actions=[{
                "action": "add",
                "fact": {"pred": "has-feathers", "args": ["?x"], "deg": 0.9}
            }],
            priority=70
        )

        rule = item.to_rule()

        assert isinstance(rule, Rule)
        assert rule.name == "bird-rule"
        assert rule.priority == 70
        assert len(rule.conditions) == 1
        assert len(rule.actions) == 1

        # Check condition
        cond = rule.conditions[0]
        assert isinstance(cond, Condition)
        assert cond.predicate == "is-bird"
        assert cond.args == ["?x"]

        # Check action
        action = rule.actions[0]
        assert isinstance(action, Action)
        assert action.action_type == "add"
        assert action.fact["pred"] == "has-feathers"


class TestJSONLStream:
    """Test the JSONLStream class."""

    def test_read_valid_jsonl(self):
        """Test reading valid JSONL data."""
        data = """{"type":"fact","pred":"is-cat","args":["whiskers"],"deg":1.0}
{"type":"fact","pred":"is-pet","args":["whiskers"],"deg":0.9}
{"type":"rule","name":"pet-rule","cond":[],"actions":[],"priority":50}"""

        stream = JSONLStream(StringIO(data))
        items = list(stream.read())

        assert len(items) == 3
        assert items[0]["type"] == "fact"
        assert items[0]["pred"] == "is-cat"
        assert items[1]["type"] == "fact"
        assert items[2]["type"] == "rule"

    def test_read_with_comments_and_blanks(self):
        """Test that comments and blank lines are skipped."""
        data = """# This is a comment
{"type":"fact","pred":"is-dog","args":["rex"],"deg":1.0}

# Another comment
{"type":"fact","pred":"is-pet","args":["rex"],"deg":0.95}
"""

        stream = JSONLStream(StringIO(data))
        items = list(stream.read())

        assert len(items) == 2
        assert items[0]["pred"] == "is-dog"
        assert items[1]["pred"] == "is-pet"

    def test_read_invalid_json(self):
        """Test handling of invalid JSON lines."""
        data = """{"type":"fact","pred":"valid","args":[]}
{invalid json here}
{"type":"fact","pred":"also-valid","args":[]}"""

        stream = JSONLStream(StringIO(data))
        items = list(stream.read())

        # Should skip invalid line
        assert len(items) == 2
        assert items[0]["pred"] == "valid"
        assert items[1]["pred"] == "also-valid"

    def test_write(self):
        """Test writing items as JSONL."""
        items = [
            {"type": "fact", "pred": "is-animal", "args": ["cat"], "deg": 1.0},
            {"type": "fact", "pred": "is-mammal", "args": ["cat"], "deg": 0.95},
        ]

        output = StringIO()
        stream = JSONLStream()
        stream.write(iter(items), output)

        result = output.getvalue()
        lines = result.strip().split('\n')

        assert len(lines) == 2

        # Verify each line is valid JSON
        for i, line in enumerate(lines):
            parsed = json.loads(line)
            assert parsed == items[i]

    def test_parse_facts(self):
        """Test parsing JSONL into Fact objects."""
        data = """{"type":"fact","pred":"is-tall","args":["alice"],"deg":0.8}
{"type":"fact","pred":"is-smart","args":["alice"],"deg":0.9}"""

        stream = JSONLStream(StringIO(data))
        objects = list(stream.parse())

        assert len(objects) == 2

        # Check first fact
        assert isinstance(objects[0], Fact)
        assert objects[0].predicate == "is-tall"
        assert objects[0].args == ["alice"]  # args are list
        assert objects[0].degree == 0.8

        # Check second fact
        assert isinstance(objects[1], Fact)
        assert objects[1].predicate == "is-smart"

    def test_parse_rules(self):
        """Test parsing JSONL into Rule objects."""
        data = """{"type":"rule","name":"test-rule","cond":[{"pred":"is-bird","args":["?x"]}],"actions":[{"action":"add","fact":{"pred":"can-fly","args":["?x"],"deg":0.9}}],"priority":60}"""

        stream = JSONLStream(StringIO(data))
        objects = list(stream.parse())

        assert len(objects) == 1
        assert isinstance(objects[0], Rule)
        assert objects[0].name == "test-rule"
        assert objects[0].priority == 60

    def test_parse_mixed_types(self):
        """Test parsing mixed fact and rule types."""
        data = """{"type":"fact","pred":"is-animal","args":["dog"],"deg":1.0}
{"type":"rule","name":"animal-rule","cond":[],"actions":[],"priority":50}
{"type":"unknown","data":"test"}"""

        stream = JSONLStream(StringIO(data))
        objects = list(stream.parse())

        assert len(objects) == 3
        assert isinstance(objects[0], Fact)
        assert isinstance(objects[1], Rule)
        assert isinstance(objects[2], dict)  # Unknown type passed through
        assert objects[2]["type"] == "unknown"

    def test_parse_with_extra_fields(self):
        """Test that extra fields in facts are filtered."""
        data = """{"type":"fact","pred":"is-cat","args":["fluffy"],"deg":1.0,"_inferred":true,"extra_field":"ignored"}"""

        stream = JSONLStream(StringIO(data))
        objects = list(stream.parse())

        assert len(objects) == 1
        assert isinstance(objects[0], Fact)
        assert objects[0].predicate == "is-cat"
        # Extra fields should be filtered out

    def test_parse_error_handling(self):
        """Test error handling during parsing."""
        data = """{"type":"fact"}
{"type":"rule"}"""  # Missing required fields

        stream = JSONLStream(StringIO(data))
        objects = list(stream.parse())

        # Should handle errors gracefully
        assert len(objects) == 0  # Both should fail to parse


class TestKnowledgeBaseIO:
    """Test the KnowledgeBaseIO class."""

    def test_save_knowledge_base(self):
        """Test saving a knowledge base to JSONL."""
        kb = FuzzyInfer()
        kb.add_fact(Fact("is-animal", ["dog"], 1.0))
        kb.add_fact(Fact("is-pet", ["dog"], 0.9))

        condition = Condition("is-animal", ["?x"])
        action = Action("add", {"pred": "needs-food", "args": ["?x"], "deg": 1.0})
        rule = Rule("animal-rule", [condition], [action])
        kb.add_rule(rule)

        with tempfile.NamedTemporaryFile(mode='w', suffix='.jsonl', delete=False) as f:
            temp_path = Path(f.name)

        try:
            KnowledgeBaseIO.save(kb, temp_path)

            # Read and verify
            with open(temp_path) as f:
                lines = f.readlines()

            assert len(lines) == 3  # 2 facts + 1 rule

            # Check first fact
            fact1 = json.loads(lines[0])
            assert fact1["type"] == "fact"
            assert fact1["pred"] == "is-animal"

            # Check rule
            rule_data = json.loads(lines[2])
            assert rule_data["type"] == "rule"
            assert rule_data["name"] == "animal-rule"
        finally:
            temp_path.unlink()

    def test_load_knowledge_base(self):
        """Test loading a knowledge base from JSONL."""
        jsonl_data = """{"type":"fact","pred":"is-bird","args":["robin"],"deg":1.0}
{"type":"fact","pred":"is-red","args":["robin"],"deg":0.8}
{"type":"rule","name":"bird-rule","cond":[{"predicate":"is-bird","args":["?x"],"degree":null,"degree_constraint":null}],"actions":[{"action_type":"add","fact":{"pred":"can-fly","args":["?x"],"deg":0.9}}],"priority":50}"""

        with tempfile.NamedTemporaryFile(mode='w', suffix='.jsonl', delete=False) as f:
            f.write(jsonl_data)
            temp_path = Path(f.name)

        try:
            kb = KnowledgeBaseIO.load(temp_path)

            # Check facts
            facts = kb.get_facts()
            assert len(facts) == 2

            fact_preds = {f.predicate for f in facts}
            assert "is-bird" in fact_preds
            assert "is-red" in fact_preds

            # Check rules
            rules = kb.get_rules()
            assert len(rules) == 1
            assert rules[0].name == "bird-rule"
        finally:
            temp_path.unlink()

    def test_append_knowledge_base(self):
        """Test appending to an existing JSONL file."""
        # Create initial file
        initial_data = """{"type":"fact","pred":"is-cat","args":["mittens"],"deg":1.0}"""

        with tempfile.NamedTemporaryFile(mode='w', suffix='.jsonl', delete=False) as f:
            f.write(initial_data)
            temp_path = Path(f.name)

        try:
            # Create KB to append
            kb = FuzzyInfer()
            kb.add_fact(Fact("is-pet", ["mittens"], 0.95))

            # Append
            KnowledgeBaseIO.append(kb, temp_path)

            # Verify
            with open(temp_path) as f:
                lines = f.readlines()

            assert len(lines) == 2

            fact1 = json.loads(lines[0])
            assert fact1["pred"] == "is-cat"

            fact2 = json.loads(lines[1])
            assert fact2["pred"] == "is-pet"
            assert fact2["deg"] == 0.95
        finally:
            temp_path.unlink()


class TestValidateJSONL:
    """Test the validate_jsonl function."""

    def test_validate_valid_file(self):
        """Test validating a valid JSONL file."""
        data = """{"type":"fact","pred":"is-animal","args":["cat"],"deg":1.0}
{"type":"rule","name":"test","cond":[],"actions":[],"priority":50}"""

        with tempfile.NamedTemporaryFile(mode='w', suffix='.jsonl', delete=False) as f:
            f.write(data)
            temp_path = Path(f.name)

        try:
            valid_count, errors = validate_jsonl(temp_path)
            assert valid_count == 2
            assert len(errors) == 0
        finally:
            temp_path.unlink()

    def test_validate_with_missing_type(self):
        """Test validation with missing type field."""
        data = """{"pred":"is-animal","args":["cat"],"deg":1.0}
{"type":"fact","pred":"is-pet","args":["cat"],"deg":0.9}"""

        with tempfile.NamedTemporaryFile(mode='w', suffix='.jsonl', delete=False) as f:
            f.write(data)
            temp_path = Path(f.name)

        try:
            # Non-strict mode: should add default type
            valid_count, errors = validate_jsonl(temp_path, strict=False)
            assert valid_count == 2
            assert len(errors) == 0

            # Strict mode: should report error
            valid_count, errors = validate_jsonl(temp_path, strict=True)
            assert valid_count == 1
            assert len(errors) == 1
            assert "Missing 'type' field" in errors[0]
        finally:
            temp_path.unlink()

    def test_validate_missing_fact_fields(self):
        """Test validation with missing fact fields."""
        data = """{"type":"fact","args":["cat"]}
{"type":"fact","pred":"is-pet"}
{"type":"fact","pred":"valid","args":[],"deg":1.0}"""

        with tempfile.NamedTemporaryFile(mode='w', suffix='.jsonl', delete=False) as f:
            f.write(data)
            temp_path = Path(f.name)

        try:
            valid_count, errors = validate_jsonl(temp_path)
            assert valid_count == 1  # Only the third fact is valid
            assert len(errors) == 2
            assert "missing predicate" in errors[0]
            assert "missing arguments" in errors[1]
        finally:
            temp_path.unlink()

    def test_validate_missing_rule_fields(self):
        """Test validation with missing rule fields."""
        data = """{"type":"rule","name":"test"}
{"type":"rule","cond":[],"name":"test2"}
{"type":"rule","name":"valid","cond":[],"actions":[]}"""

        with tempfile.NamedTemporaryFile(mode='w', suffix='.jsonl', delete=False) as f:
            f.write(data)
            temp_path = Path(f.name)

        try:
            valid_count, errors = validate_jsonl(temp_path)
            assert valid_count == 1  # Only the third rule is valid
            assert len(errors) == 2
            assert "missing conditions" in errors[0]
            assert "missing actions" in errors[1]
        finally:
            temp_path.unlink()

    def test_validate_invalid_json(self):
        """Test validation with invalid JSON."""
        data = """{"type":"fact","pred":"valid","args":[],"deg":1.0}
{this is not json}
{"type":"fact","pred":"also-valid","args":[],"deg":0.9}"""

        with tempfile.NamedTemporaryFile(mode='w', suffix='.jsonl', delete=False) as f:
            f.write(data)
            temp_path = Path(f.name)

        try:
            valid_count, errors = validate_jsonl(temp_path)
            assert valid_count == 2
            assert len(errors) == 1
            assert "Invalid JSON" in errors[0]
        finally:
            temp_path.unlink()

    def test_validate_with_comments(self):
        """Test that comments and blank lines are handled."""
        data = """# Comment line
{"type":"fact","pred":"is-cat","args":["fluffy"],"deg":1.0}

# Another comment
{"type":"fact","pred":"is-pet","args":["fluffy"],"deg":0.95}"""

        with tempfile.NamedTemporaryFile(mode='w', suffix='.jsonl', delete=False) as f:
            f.write(data)
            temp_path = Path(f.name)

        try:
            valid_count, errors = validate_jsonl(temp_path)
            assert valid_count == 2
            assert len(errors) == 0
        finally:
            temp_path.unlink()


class TestIntegrationJSONL:
    """Integration tests for JSONL functionality."""

    def test_full_roundtrip(self):
        """Test full save/load roundtrip."""
        # Create a knowledge base
        kb = FuzzyInfer()
        kb.add_fact(Fact("is-mammal", ["elephant"], 1.0))
        kb.add_fact(Fact("is-large", ["elephant"], 0.95))

        condition = Condition("is-mammal", ["?x"])
        action = Action("add", {"pred": "warm-blooded", "args": ["?x"], "deg": 1.0})
        rule = Rule("mammal-warm", [condition], [action], priority=75)
        kb.add_rule(rule)

        with tempfile.NamedTemporaryFile(suffix='.jsonl', delete=False) as f:
            temp_path = Path(f.name)

        try:
            # Save
            KnowledgeBaseIO.save(kb, temp_path)

            # Load
            kb2 = KnowledgeBaseIO.load(temp_path)

            # Verify facts
            facts = kb2.get_facts()
            assert len(facts) == 2

            fact_map = {(f.predicate, f.args): f for f in facts}
            assert ("is-mammal", ("elephant",)) in fact_map
            assert ("is-large", ("elephant",)) in fact_map
            assert fact_map[("is-large", ("elephant",))].degree == 0.95

            # Verify rules
            rules = kb2.get_rules()
            assert len(rules) == 1
            assert rules[0].name == "mammal-warm"
            assert rules[0].priority == 75
        finally:
            temp_path.unlink()

    def test_streaming_processing(self):
        """Test streaming JSONL processing."""
        # Create a stream of JSONL data
        data = """{"type":"fact","pred":"is-bird","args":["robin"],"deg":1.0}
{"type":"fact","pred":"is-small","args":["robin"],"deg":0.9}
{"type":"rule","name":"bird-fly","cond":[{"predicate":"is-bird","args":["?x"],"degree":null,"degree_constraint":null}],"actions":[{"action_type":"add","fact":{"pred":"can-fly","args":["?x"],"deg":0.95}}],"priority":60}"""

        # Process stream
        kb = FuzzyInfer()
        stream = JSONLStream(StringIO(data))

        for obj in stream.parse():
            if isinstance(obj, Fact):
                kb.add_fact(obj)
            elif isinstance(obj, Rule):
                kb.add_rule(obj)

        # Run inference
        kb.run()

        # Check results
        results = kb.query("can-fly", ["robin"])
        assert len(results) == 1
        assert results[0].degree == 0.95


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
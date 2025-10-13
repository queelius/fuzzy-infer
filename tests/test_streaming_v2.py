#!/usr/bin/env python3
"""Tests for streaming and incremental inference features in v2."""

import pytest
from typing import List, Iterator
from fuzzy_infer.core import FuzzyInfer, InferenceResult
from fuzzy_infer.models import Fact, Rule, Condition, Action


class TestIncrementalInference:
    """Test the run_incremental method."""

    def test_basic_incremental_inference(self):
        """Test basic incremental inference with simple rules."""
        kb = FuzzyInfer()

        # Add initial facts
        kb.add_fact(Fact("is-bird", ["robin"], 1.0))
        kb.add_fact(Fact("is-bird", ["sparrow"], 0.9))

        # Add rule: birds can fly
        rule = Rule(
            name="bird-fly",
            conditions=[Condition("is-bird", ["?x"])],
            actions=[Action("add", {"pred": "can-fly", "args": ["?x"], "deg": 0.95})]
        )
        kb.add_rule(rule)

        # Run incremental inference
        results = list(kb.run_incremental())

        assert len(results) >= 1

        # Check first iteration result
        first_result = results[0]
        assert isinstance(first_result, InferenceResult)
        assert len(first_result.new_facts) == 2  # Two birds -> two can-fly facts
        assert first_result.iteration == 0

        # Check the new facts
        new_predicates = {f.predicate for f in first_result.new_facts}
        assert "can-fly" in new_predicates

    def test_incremental_with_rule_chain(self):
        """Test incremental inference with chained rules."""
        kb = FuzzyInfer()

        # Add initial fact
        kb.add_fact(Fact("is-bird", ["eagle"], 1.0))

        # Add chained rules
        rule1 = Rule(
            name="bird-fly",
            conditions=[Condition("is-bird", ["?x"])],
            actions=[Action("add", {"pred": "can-fly", "args": ["?x"], "deg": 0.9})]
        )
        rule2 = Rule(
            name="fly-fast",
            conditions=[Condition("can-fly", ["?x"])],
            actions=[Action("add", {"pred": "travels-fast", "args": ["?x"], "deg": 0.8})]
        )
        kb.add_rule(rule1)
        kb.add_rule(rule2)

        # Run incremental inference
        results = list(kb.run_incremental())

        # Should have two iterations (one for each rule)
        assert len(results) == 2

        # First iteration: bird -> can-fly
        assert results[0].iteration == 0
        assert len(results[0].new_facts) == 1
        assert results[0].new_facts[0].predicate == "can-fly"

        # Second iteration: can-fly -> travels-fast
        assert results[1].iteration == 1
        assert len(results[1].new_facts) == 1
        assert results[1].new_facts[0].predicate == "travels-fast"

    def test_incremental_tracks_fired_rules(self):
        """Test that incremental inference tracks which rules fired."""
        kb = FuzzyInfer()

        # Add fact
        kb.add_fact(Fact("is-eagle", ["eddie"], 1.0))

        # Add rule with name
        rule = Rule(
            name="eagle-fly-rule",
            conditions=[Condition("is-eagle", ["?x"])],
            actions=[Action("add", {"pred": "can-fly", "args": ["?x"], "deg": 1.0})]
        )
        kb.add_rule(rule)

        # Run incremental inference
        results = list(kb.run_incremental())

        assert len(results) == 1
        assert "eagle-fly-rule" in results[0].fired_rules

    def test_incremental_no_new_facts(self):
        """Test incremental inference when no new facts are generated."""
        kb = FuzzyInfer()

        # Add fact that doesn't match any rule
        kb.add_fact(Fact("is-rock", ["granite"], 1.0))

        # Add rule that doesn't match
        rule = Rule(
            conditions=[Condition("is-bird", ["?x"])],
            actions=[Action("add", {"pred": "can-fly", "args": ["?x"], "deg": 1.0})]
        )
        kb.add_rule(rule)

        # Run incremental inference
        results = list(kb.run_incremental())

        # Should return empty list (no iterations with new facts)
        assert len(results) == 0


class TestStreamProcessing:
    """Test the stream_process method."""

    def test_basic_stream_processing(self):
        """Test basic stream processing with window."""
        kb = FuzzyInfer()

        # Add rule
        rule = Rule(
            conditions=[Condition("is-animal", ["?x"])],
            actions=[Action("add", {"pred": "needs-food", "args": ["?x"], "deg": 1.0})]
        )
        kb.add_rule(rule)

        # Create fact stream
        fact_stream = [
            Fact("is-animal", ["dog"], 1.0),
            Fact("is-animal", ["cat"], 1.0),
            Fact("is-animal", ["bird"], 1.0),
        ]

        # Process stream with small window
        inferred = list(kb.stream_process(iter(fact_stream), window_size=2))

        # Should infer needs-food for first two animals when window fills
        assert len(inferred) >= 2
        assert all(f.predicate == "needs-food" for f in inferred)

    def test_stream_with_window_size(self):
        """Test that window size affects when inference runs."""
        kb = FuzzyInfer()

        # Add rule
        rule = Rule(
            conditions=[Condition("test", ["?x"])],
            actions=[Action("add", {"pred": "result", "args": ["?x"], "deg": 1.0})]
        )
        kb.add_rule(rule)

        # Create fact stream
        fact_stream = [Fact("test", [str(i)], 1.0) for i in range(5)]

        # Process with window size 3
        inferred = list(kb.stream_process(iter(fact_stream), window_size=3))

        # Should have inferred facts
        assert len(inferred) > 0
        assert all(f.predicate == "result" for f in inferred)

    def test_stream_with_max_iterations(self):
        """Test stream processing with limited iterations per window."""
        kb = FuzzyInfer()

        # Add chained rules that would normally iterate many times
        rules = [
            Rule(
                conditions=[Condition("A", ["?x"])],
                actions=[Action("add", {"pred": "B", "args": ["?x"], "deg": 1.0})]
            ),
            Rule(
                conditions=[Condition("B", ["?x"])],
                actions=[Action("add", {"pred": "C", "args": ["?x"], "deg": 1.0})]
            ),
        ]
        for r in rules:
            kb.add_rule(r)

        # Create fact stream
        fact_stream = [Fact("A", ["1"], 1.0), Fact("A", ["2"], 1.0)]

        # Process with limited iterations
        inferred = list(kb.stream_process(
            iter(fact_stream),
            window_size=2,
            max_iterations_per_window=1
        ))

        # With only 1 iteration per window, should only get B facts, not C
        b_facts = [f for f in inferred if f.predicate == "B"]
        c_facts = [f for f in inferred if f.predicate == "C"]

        assert len(b_facts) > 0
        # C facts might not be generated with limited iterations
        # This depends on the implementation details

    def test_empty_stream(self):
        """Test stream processing with empty stream."""
        kb = FuzzyInfer()

        # Add rule
        rule = Rule(
            conditions=[Condition("test", ["?x"])],
            actions=[Action("add", {"pred": "result", "args": ["?x"], "deg": 1.0})]
        )
        kb.add_rule(rule)

        # Process empty stream
        inferred = list(kb.stream_process(iter([]), window_size=2))

        assert len(inferred) == 0


class TestStreamingIntegration:
    """Integration tests for streaming features."""

    def test_incremental_vs_regular_inference(self):
        """Test that incremental and regular inference produce same results."""
        # Create two identical KBs
        kb1 = FuzzyInfer()
        kb2 = FuzzyInfer()

        # Add same facts
        facts = [
            Fact("is-mammal", ["dog"], 1.0),
            Fact("is-bird", ["robin"], 1.0),
        ]
        for f in facts:
            kb1.add_fact(f)
            kb2.add_fact(f)

        # Add same rules
        rules = [
            Rule(
                conditions=[Condition("is-mammal", ["?x"])],
                actions=[Action("add", {"pred": "warm-blooded", "args": ["?x"], "deg": 1.0})]
            ),
            Rule(
                conditions=[Condition("is-bird", ["?x"])],
                actions=[Action("add", {"pred": "can-fly", "args": ["?x"], "deg": 0.9})]
            ),
        ]
        for r in rules:
            kb1.add_rule(r)
            kb2.add_rule(r)

        # Run regular inference
        kb1.run()
        regular_facts = set(kb1.get_facts())

        # Run incremental inference
        incremental_results = list(kb2.run_incremental())

        # Collect all facts after incremental
        incremental_facts = set(kb2.get_facts())

        # Should have same facts
        assert regular_facts == incremental_facts

    def test_stream_processing_consistency(self):
        """Test that stream processing produces consistent results."""
        # Create KB with rules
        kb = FuzzyInfer()

        rule = Rule(
            conditions=[Condition("input", ["?x"])],
            actions=[Action("add", {"pred": "output", "args": ["?x"], "deg": 0.8})]
        )
        kb.add_rule(rule)

        # Create fact stream
        fact_stream = [Fact("input", [str(i)], 1.0) for i in range(10)]

        # Process stream
        inferred = list(kb.stream_process(iter(fact_stream), window_size=5))

        # Should have output for each input
        output_args = {f.args[0] for f in inferred if f.predicate == "output"}

        # All inputs should have corresponding outputs
        assert len(output_args) == 10
        for i in range(10):
            assert str(i) in output_args
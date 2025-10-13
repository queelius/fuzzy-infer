"""
Unit tests for the core inference engine.

Tests for the FuzzyInfer class and its methods.
"""

import logging

import pytest

from fuzzy_infer.core import FuzzyInfer
from fuzzy_infer.exceptions import (
    DegreeCalculationError,
    InferenceError,
)
from fuzzy_infer.models import Action, Condition, Fact, Rule, RuleBuilder


class TestFuzzyInferBasics:
    """Test basic functionality of FuzzyInfer class."""

    @pytest.mark.unit
    def test_initialization(self):
        """Test FuzzyInfer initialization."""
        inf = FuzzyInfer()
        assert len(inf.facts) == 0
        assert len(inf.rules) == 0
        assert inf.max_iterations == 100

    @pytest.mark.unit
    def test_initialization_with_max_iterations(self):
        """Test FuzzyInfer initialization with custom max iterations."""
        inf = FuzzyInfer(max_iterations=50)
        assert inf.max_iterations == 50

    @pytest.mark.unit
    def test_context_manager(self):
        """Test FuzzyInfer as context manager."""
        with FuzzyInfer.session(max_iterations=25) as inf:
            assert isinstance(inf, FuzzyInfer)
            assert inf.max_iterations == 25
            inf.add_fact(Fact("test", ["arg"], 1.0))
        # Context manager should exit cleanly

    @pytest.mark.unit
    def test_repr(self):
        """Test string representation."""
        inf = FuzzyInfer()
        inf.add_fact(Fact("test1", ["a"], 1.0))
        inf.add_fact(Fact("test2", ["b"], 1.0))
        assert repr(inf) == "FuzzyInfer(facts=2, rules=0)"

    @pytest.mark.unit
    def test_len(self):
        """Test len() function."""
        inf = FuzzyInfer()
        assert len(inf) == 0
        inf.add_fact(Fact("test", ["a"], 1.0))
        assert len(inf) == 1


class TestFuzzyInferFactManagement:
    """Test fact management in FuzzyInfer."""

    @pytest.mark.unit
    def test_add_fact_object(self):
        """Test adding a Fact object."""
        inf = FuzzyInfer()
        fact = Fact("is-zebra", ["sam"], 0.8)
        result = inf.add_fact(fact)

        assert result is inf  # Fluent interface
        assert len(inf.facts) == 1
        key = ("is-zebra", ("sam",))
        assert key in inf.facts
        assert inf.facts[key].degree == 0.8

    @pytest.mark.unit
    def test_add_fact_dict(self):
        """Test adding a fact from dictionary."""
        inf = FuzzyInfer()
        fact_dict = {"pred": "is-tall", "args": ["alice"], "deg": 0.7}
        inf.add_fact(fact_dict)

        key = ("is-tall", ("alice",))
        assert key in inf.facts
        assert inf.facts[key].degree == 0.7

    @pytest.mark.unit
    def test_add_fact_fuzzy_or(self):
        """Test fuzzy OR when adding duplicate facts."""
        inf = FuzzyInfer()
        inf.add_fact(Fact("is-tall", ["bob"], 0.6))
        inf.add_fact(Fact("is-tall", ["bob"], 0.8))

        key = ("is-tall", ("bob",))
        assert inf.facts[key].degree == 0.8  # Maximum degree

    @pytest.mark.unit
    def test_add_fact_no_update_lower_degree(self):
        """Test that lower degree doesn't update existing fact."""
        inf = FuzzyInfer()
        inf.add_fact(Fact("is-smart", ["alice"], 0.9))
        inf.add_fact(Fact("is-smart", ["alice"], 0.7))

        key = ("is-smart", ("alice",))
        assert inf.facts[key].degree == 0.9  # Keeps higher degree

    @pytest.mark.unit
    def test_add_facts_list(self):
        """Test adding multiple facts."""
        inf = FuzzyInfer()
        facts = [
            Fact("is-person", ["alice"], 1.0),
            Fact("is-tall", ["alice"], 0.7),
            {"pred": "is-smart", "args": ["alice"], "deg": 0.9},
        ]
        result = inf.add_facts(facts)

        assert result is inf  # Fluent interface
        assert len(inf.facts) == 3

    @pytest.mark.unit
    def test_get_facts(self):
        """Test getting all facts."""
        inf = FuzzyInfer()
        fact1 = Fact("is-person", ["alice"], 1.0)
        fact2 = Fact("is-tall", ["bob"], 0.8)
        inf.add_fact(fact1)
        inf.add_fact(fact2)

        facts = inf.get_facts()
        assert len(facts) == 2
        assert all(isinstance(f, Fact) for f in facts)


class TestFuzzyInferRuleManagement:
    """Test rule management in FuzzyInfer."""

    @pytest.mark.unit
    def test_add_rule_object(self):
        """Test adding a Rule object."""
        inf = FuzzyInfer()
        rule = Rule(
            conditions=[Condition(predicate="is-person", args=["?x"])],
            actions=[Action("add", {"pred": "is-mortal", "args": ["?x"]})],
        )
        result = inf.add_rule(rule)

        assert result is inf  # Fluent interface
        assert len(inf.rules) == 1
        assert inf.rules[0] is rule

    @pytest.mark.unit
    def test_add_rule_dict(self):
        """Test adding a rule from dictionary."""
        inf = FuzzyInfer()
        rule_dict = {
            "cond": [{"pred": "is-zebra", "args": ["?x"]}],
            "actions": [{"action": "add", "fact": {"pred": "has-stripes", "args": ["?x"]}}],
        }
        inf.add_rule(rule_dict)

        assert len(inf.rules) == 1
        assert inf.rules[0].conditions[0].predicate == "is-zebra"

    @pytest.mark.unit
    def test_add_rule_with_priority(self):
        """Test that rules are sorted by priority."""
        inf = FuzzyInfer()
        rule1 = Rule(
            conditions=[Condition(predicate="test1", args=[])],
            actions=[Action("add", {"pred": "result1", "args": []})],
            priority=5,
        )
        rule2 = Rule(
            conditions=[Condition(predicate="test2", args=[])],
            actions=[Action("add", {"pred": "result2", "args": []})],
            priority=10,
        )
        rule3 = Rule(
            conditions=[Condition(predicate="test3", args=[])],
            actions=[Action("add", {"pred": "result3", "args": []})],
            priority=7,
        )

        inf.add_rule(rule1)
        inf.add_rule(rule2)
        inf.add_rule(rule3)

        # Should be sorted by priority (highest first)
        assert inf.rules[0].priority == 10
        assert inf.rules[1].priority == 7
        assert inf.rules[2].priority == 5

    @pytest.mark.unit
    def test_add_rules_list(self):
        """Test adding multiple rules."""
        inf = FuzzyInfer()
        rules = [
            Rule(
                conditions=[Condition(predicate="is-person", args=["?x"])],
                actions=[Action("add", {"pred": "is-mortal", "args": ["?x"]})],
            ),
            {
                "cond": [{"pred": "is-zebra", "args": ["?x"]}],
                "actions": [{"action": "add", "fact": {"pred": "has-stripes", "args": ["?x"]}}],
            },
        ]
        result = inf.add_rules(rules)

        assert result is inf  # Fluent interface
        assert len(inf.rules) == 2

    @pytest.mark.unit
    def test_get_rules(self):
        """Test getting all rules."""
        inf = FuzzyInfer()
        rule1 = Rule(
            conditions=[Condition(predicate="test1", args=[])],
            actions=[Action("add", {"pred": "result1", "args": []})],
        )
        rule2 = Rule(
            conditions=[Condition(predicate="test2", args=[])],
            actions=[Action("add", {"pred": "result2", "args": []})],
        )
        inf.add_rule(rule1)
        inf.add_rule(rule2)

        rules = inf.get_rules()
        assert len(rules) == 2
        assert all(isinstance(r, Rule) for r in rules)


class TestFuzzyInferDegreeCalculations:
    """Test degree calculation methods."""

    @pytest.mark.unit
    def test_evaluate_degree_constraint_greater_than(self):
        """Test > operator in degree constraint."""
        inf = FuzzyInfer()
        bindings = {"?d": 0.7}

        assert inf._evaluate_degree_constraint([">", "?d", 0.5], bindings) is True
        assert inf._evaluate_degree_constraint([">", "?d", 0.8], bindings) is False

    @pytest.mark.unit
    def test_evaluate_degree_constraint_less_than(self):
        """Test < operator in degree constraint."""
        inf = FuzzyInfer()
        bindings = {"?d": 0.3}

        assert inf._evaluate_degree_constraint(["<", "?d", 0.5], bindings) is True
        assert inf._evaluate_degree_constraint(["<", "?d", 0.2], bindings) is False

    @pytest.mark.unit
    def test_evaluate_degree_constraint_equals(self):
        """Test == operator in degree constraint."""
        inf = FuzzyInfer()
        bindings = {"?d": 0.5}

        assert inf._evaluate_degree_constraint(["==", "?d", 0.5], bindings) is True
        assert inf._evaluate_degree_constraint(["==", "?d", 0.6], bindings) is False

    @pytest.mark.unit
    def test_evaluate_degree_constraint_not_equals(self):
        """Test != operator in degree constraint."""
        inf = FuzzyInfer()
        bindings = {"?d": 0.5}

        assert inf._evaluate_degree_constraint(["!=", "?d", 0.6], bindings) is True
        assert inf._evaluate_degree_constraint(["!=", "?d", 0.5], bindings) is False

    @pytest.mark.unit
    def test_evaluate_degree_constraint_greater_equal(self):
        """Test >= operator in degree constraint."""
        inf = FuzzyInfer()
        bindings = {"?d": 0.5}

        assert inf._evaluate_degree_constraint([">=", "?d", 0.5], bindings) is True
        assert inf._evaluate_degree_constraint([">=", "?d", 0.4], bindings) is True
        assert inf._evaluate_degree_constraint([">=", "?d", 0.6], bindings) is False

    @pytest.mark.unit
    def test_evaluate_degree_constraint_less_equal(self):
        """Test <= operator in degree constraint."""
        inf = FuzzyInfer()
        bindings = {"?d": 0.5}

        assert inf._evaluate_degree_constraint(["<=", "?d", 0.5], bindings) is True
        assert inf._evaluate_degree_constraint(["<=", "?d", 0.6], bindings) is True
        assert inf._evaluate_degree_constraint(["<=", "?d", 0.4], bindings) is False

    @pytest.mark.unit
    def test_evaluate_degree_constraint_invalid_operator(self):
        """Test invalid operator in degree constraint."""
        inf = FuzzyInfer()
        bindings = {"?d": 0.5}

        with pytest.raises(DegreeCalculationError, match="Unknown operator"):
            inf._evaluate_degree_constraint(["invalid", "?d", 0.5], bindings)

    @pytest.mark.unit
    def test_evaluate_degree_constraint_unbound_variable(self):
        """Test constraint with unbound variable."""
        inf = FuzzyInfer()
        bindings = {}

        assert inf._evaluate_degree_constraint([">", "?d", 0.5], bindings) is False

    @pytest.mark.unit
    def test_calculate_degree_simple_float(self):
        """Test calculating degree from simple float."""
        inf = FuzzyInfer()
        assert inf._calculate_degree(0.7, {}) == 0.7
        assert inf._calculate_degree(1, {}) == 1.0

    @pytest.mark.unit
    def test_calculate_degree_multiplication(self):
        """Test multiplication operation."""
        inf = FuzzyInfer()
        bindings = {"?d": 0.8}

        result = inf._calculate_degree(["*", 0.9, "?d"], bindings)
        assert result == pytest.approx(0.72)

    @pytest.mark.unit
    def test_calculate_degree_addition(self):
        """Test addition operation."""
        inf = FuzzyInfer()
        bindings = {"?d1": 0.3, "?d2": 0.4}

        result = inf._calculate_degree(["+", "?d1", "?d2"], bindings)
        assert result == pytest.approx(0.7)

    @pytest.mark.unit
    def test_calculate_degree_subtraction(self):
        """Test subtraction operation."""
        inf = FuzzyInfer()
        bindings = {"?d": 0.8}

        result = inf._calculate_degree(["-", "?d", 0.3], bindings)
        assert result == pytest.approx(0.5)

    @pytest.mark.unit
    def test_calculate_degree_division(self):
        """Test division operation."""
        inf = FuzzyInfer()
        bindings = {"?d": 0.6}

        result = inf._calculate_degree(["/", "?d", 2], bindings)
        assert result == pytest.approx(0.3)

    @pytest.mark.unit
    def test_calculate_degree_division_by_zero(self):
        """Test division by zero returns 0."""
        inf = FuzzyInfer()
        result = inf._calculate_degree(["/", 1, 0], {})
        assert result == 0

    @pytest.mark.unit
    def test_calculate_degree_min(self):
        """Test min operation."""
        inf = FuzzyInfer()
        bindings = {"?d1": 0.7, "?d2": 0.5}

        result = inf._calculate_degree(["min", "?d1", "?d2", 0.6], bindings)
        assert result == 0.5

    @pytest.mark.unit
    def test_calculate_degree_max(self):
        """Test max operation."""
        inf = FuzzyInfer()
        bindings = {"?d1": 0.7, "?d2": 0.5}

        result = inf._calculate_degree(["max", "?d1", "?d2", 0.6], bindings)
        assert result == 0.7

    @pytest.mark.unit
    def test_calculate_degree_clamping(self):
        """Test that degrees are clamped to [0, 1]."""
        inf = FuzzyInfer()

        # Test clamping above 1
        result = inf._calculate_degree(["+", 0.7, 0.5], {})
        assert result == 1.0

        # Test clamping below 0
        result = inf._calculate_degree(["-", 0.3, 0.5], {})
        assert result == 0.0

    @pytest.mark.unit
    def test_calculate_degree_unbound_variable(self):
        """Test calculation with unbound variable."""
        inf = FuzzyInfer()

        with pytest.raises(DegreeCalculationError, match="Unbound variable"):
            inf._calculate_degree(["*", "?d", 0.5], {})

    @pytest.mark.unit
    def test_calculate_degree_unknown_operation(self):
        """Test unknown operation."""
        inf = FuzzyInfer()

        with pytest.raises(DegreeCalculationError, match="Unknown operation"):
            inf._calculate_degree(["unknown", 0.5, 0.5], {})


class TestFuzzyInferConditionMatching:
    """Test condition matching logic."""

    @pytest.mark.unit
    def test_match_condition_simple(self):
        """Test matching simple condition."""
        inf = FuzzyInfer()
        inf.add_fact(Fact("is-zebra", ["sam"], 0.8))

        condition = Condition(predicate="is-zebra", args=["sam"])
        matched, bindings, degree = inf._match_condition(condition, {})

        assert matched is True
        assert bindings == {}
        assert degree == 0.8

    @pytest.mark.unit
    def test_match_condition_with_variable(self):
        """Test matching condition with variable."""
        inf = FuzzyInfer()
        inf.add_fact(Fact("is-zebra", ["sam"], 0.8))

        condition = Condition(predicate="is-zebra", args=["?x"])
        matched, bindings, degree = inf._match_condition(condition, {})

        assert matched is True
        assert bindings == {"?x": "sam"}
        assert degree == 0.8

    @pytest.mark.unit
    def test_match_condition_with_degree_var(self):
        """Test matching condition with degree variable."""
        inf = FuzzyInfer()
        inf.add_fact(Fact("is-tall", ["alice"], 0.7))

        condition = Condition(predicate="is-tall", args=["?x"], degree_var="?d")
        matched, bindings, degree = inf._match_condition(condition, {})

        assert matched is True
        assert bindings == {"?x": "alice", "?d": 0.7}
        assert degree == 0.7

    @pytest.mark.unit
    def test_match_condition_with_degree_constraint(self):
        """Test matching condition with degree constraint."""
        inf = FuzzyInfer()
        inf.add_fact(Fact("is-tall", ["alice"], 0.7))
        inf.add_fact(Fact("is-tall", ["bob"], 0.4))

        condition = Condition(
            predicate="is-tall", args=["?x"], degree_var="?d", degree_constraint=[">", "?d", 0.5]
        )
        matched, bindings, degree = inf._match_condition(condition, {})

        assert matched is True
        assert bindings == {"?x": "alice", "?d": 0.7}
        assert degree == 0.7

    @pytest.mark.unit
    def test_match_condition_negated(self):
        """Test matching negated condition."""
        inf = FuzzyInfer()
        inf.add_fact(Fact("has-hair", ["alice"], 1.0))

        # Test negation when fact exists
        condition = Condition(predicate="has-hair", args=["alice"], negated=True)
        matched, bindings, degree = inf._match_condition(condition, {})
        assert matched is False

        # Test negation when fact doesn't exist
        condition = Condition(predicate="has-hair", args=["bob"], negated=True)
        matched, bindings, degree = inf._match_condition(condition, {})
        assert matched is True
        assert degree == 1.0

    @pytest.mark.unit
    def test_match_condition_or(self):
        """Test matching OR condition."""
        inf = FuzzyInfer()
        inf.add_fact(Fact("is-mammal", ["dog"], 1.0))

        condition = Condition(
            or_conditions=[
                Condition(predicate="is-mammal", args=["?x"]),
                Condition(predicate="has-hair", args=["?x"]),
            ]
        )

        matched, bindings, degree = inf._match_condition(condition, {})
        assert matched is True
        assert bindings == {"?x": "dog"}

    @pytest.mark.unit
    def test_match_condition_and(self):
        """Test matching AND condition."""
        inf = FuzzyInfer()
        inf.add_fact(Fact("is-person", ["alice"], 1.0))
        inf.add_fact(Fact("is-tall", ["alice"], 0.8))

        condition = Condition(
            and_conditions=[
                Condition(predicate="is-person", args=["?x"]),
                Condition(predicate="is-tall", args=["?x"]),
            ]
        )

        matched, bindings, degree = inf._match_condition(condition, {})
        assert matched is True
        assert bindings == {"?x": "alice"}
        assert degree == 0.8  # Minimum degree

    @pytest.mark.unit
    def test_match_condition_and_fails(self):
        """Test AND condition that fails."""
        inf = FuzzyInfer()
        inf.add_fact(Fact("is-person", ["alice"], 1.0))
        # Missing is-tall fact

        condition = Condition(
            and_conditions=[
                Condition(predicate="is-person", args=["?x"]),
                Condition(predicate="is-tall", args=["?x"]),
            ]
        )

        matched, bindings, degree = inf._match_condition(condition, {})
        assert matched is False

    @pytest.mark.unit
    def test_satisfies_conditions_multiple(self):
        """Test satisfying multiple conditions."""
        inf = FuzzyInfer()
        inf.add_fact(Fact("is-person", ["alice"], 1.0))
        inf.add_fact(Fact("is-tall", ["alice"], 0.8))

        conditions = [
            Condition(predicate="is-person", args=["?x"]),
            Condition(predicate="is-tall", args=["?x"]),
        ]

        bindings_list = inf._satisfies_conditions(conditions)
        assert len(bindings_list) == 1
        assert bindings_list[0] == {"?x": "alice"}

    @pytest.mark.unit
    def test_satisfies_conditions_no_match(self):
        """Test conditions that don't match."""
        inf = FuzzyInfer()
        inf.add_fact(Fact("is-person", ["alice"], 1.0))

        conditions = [
            Condition(predicate="is-person", args=["?x"]),
            Condition(predicate="is-zebra", args=["?x"]),  # No matching fact
        ]

        bindings_list = inf._satisfies_conditions(conditions)
        assert len(bindings_list) == 0


class TestFuzzyInferActions:
    """Test action execution."""

    @pytest.mark.unit
    def test_apply_action_add(self):
        """Test applying add action."""
        inf = FuzzyInfer()
        action = Action("add", {"pred": "has-stripes", "args": ["sam"], "deg": 0.9})
        bindings = {}

        inf._apply_action(action, bindings)

        key = ("has-stripes", ("sam",))
        assert key in inf.facts
        assert inf.facts[key].degree == 0.9

    @pytest.mark.unit
    def test_apply_action_add_with_variables(self):
        """Test applying add action with variables."""
        inf = FuzzyInfer()
        action = Action("add", {"pred": "has-stripes", "args": ["?x"], "deg": 0.9})
        bindings = {"?x": "zebra"}

        inf._apply_action(action, bindings)

        key = ("has-stripes", ("zebra",))
        assert key in inf.facts
        assert inf.facts[key].degree == 0.9

    @pytest.mark.unit
    def test_apply_action_add_with_degree_calculation(self):
        """Test applying add action with degree calculation."""
        inf = FuzzyInfer()
        action = Action("add", {"pred": "has-stripes", "args": ["?x"], "deg": ["*", 0.9, "?d"]})
        bindings = {"?x": "zebra", "?d": 0.8}

        inf._apply_action(action, bindings)

        key = ("has-stripes", ("zebra",))
        assert key in inf.facts
        assert inf.facts[key].degree == pytest.approx(0.72)

    @pytest.mark.unit
    def test_apply_action_remove(self):
        """Test applying remove action."""
        inf = FuzzyInfer()
        inf.add_fact(Fact("temporary", ["data"], 1.0))

        action = Action("remove", {"pred": "temporary", "args": ["data"]})
        inf._apply_action(action, {})

        key = ("temporary", ("data",))
        assert key not in inf.facts

    @pytest.mark.unit
    def test_apply_action_modify(self):
        """Test applying modify action."""
        inf = FuzzyInfer()
        inf.add_fact(Fact("confidence", ["prediction"], 0.5))

        action = Action("modify", {"pred": "confidence", "args": ["prediction"], "deg": 0.8})
        inf._apply_action(action, {})

        key = ("confidence", ("prediction",))
        assert inf.facts[key].degree == 0.8

    @pytest.mark.unit
    def test_apply_action_unbound_variable(self, caplog):
        """Test applying action with unbound variable."""
        inf = FuzzyInfer()
        action = Action("add", {"pred": "test", "args": ["?x"]})

        with caplog.at_level(logging.WARNING):
            inf._apply_action(action, {})  # No binding for ?x

        assert "Unbound variable in action: ?x" in caplog.text
        assert len(inf.facts) == 0  # Action not applied


class TestFuzzyInferInference:
    """Test inference engine functionality."""

    @pytest.mark.unit
    def test_run_simple_inference(self):
        """Test simple forward-chaining inference."""
        inf = FuzzyInfer()

        # Add initial fact
        inf.add_fact(Fact("is-person", ["socrates"], 1.0))

        # Add rule: if person then mortal
        rule = Rule(
            conditions=[Condition(predicate="is-person", args=["?x"])],
            actions=[Action("add", {"pred": "is-mortal", "args": ["?x"], "deg": 1.0})],
        )
        inf.add_rule(rule)

        # Run inference
        result = inf.run()
        assert result is inf  # Fluent interface

        # Check inferred fact
        key = ("is-mortal", ("socrates",))
        assert key in inf.facts
        assert inf.facts[key].degree == 1.0

    @pytest.mark.unit
    def test_run_with_degree_propagation(self):
        """Test inference with degree propagation."""
        inf = FuzzyInfer()

        inf.add_fact(Fact("is-zebra", ["sam"], 0.8))

        rule = (
            RuleBuilder()
            .when("is-zebra", ["?x"])
            .with_degree_greater_than(0.5)
            .then_add("has-stripes", ["?x"])
            .with_degree_multiplied_by(0.9)
            .build()
        )

        inf.add_rule(rule)
        inf.run()

        key = ("has-stripes", ("sam",))
        assert key in inf.facts
        assert inf.facts[key].degree == pytest.approx(0.72)  # 0.8 * 0.9

    @pytest.mark.unit
    def test_run_chain_inference(self):
        """Test chained inference."""
        inf = FuzzyInfer()

        inf.add_fact(Fact("is-bird", ["tweety"], 1.0))

        # Rule 1: bird -> has-wings
        inf.add_rule(
            Rule(
                conditions=[Condition(predicate="is-bird", args=["?x"])],
                actions=[Action("add", {"pred": "has-wings", "args": ["?x"], "deg": 1.0})],
            )
        )

        # Rule 2: has-wings -> can-fly
        inf.add_rule(
            Rule(
                conditions=[Condition(predicate="has-wings", args=["?x"])],
                actions=[Action("add", {"pred": "can-fly", "args": ["?x"], "deg": 0.9})],
            )
        )

        inf.run()

        # Check both inferred facts
        assert ("has-wings", ("tweety",)) in inf.facts
        assert ("can-fly", ("tweety",)) in inf.facts
        assert inf.facts[("can-fly", ("tweety",))].degree == 0.9

    @pytest.mark.unit
    def test_run_no_infinite_loop(self):
        """Test that inference doesn't loop infinitely."""
        inf = FuzzyInfer()

        inf.add_fact(Fact("A", ["x"], 1.0))

        # Rule that would cause infinite loop without proper handling
        rule = Rule(
            conditions=[Condition(predicate="A", args=["?x"])],
            actions=[Action("add", {"pred": "A", "args": ["?x"], "deg": 0.9})],
        )
        inf.add_rule(rule)

        inf.run()

        # Should terminate and not crash
        assert inf._iteration_count < inf.max_iterations

    @pytest.mark.unit
    def test_run_max_iterations_exceeded(self):
        """Test max iterations limit."""
        inf = FuzzyInfer(max_iterations=2)

        inf.add_fact(Fact("A", ["1"], 1.0))

        # Create rules that generate new facts indefinitely
        for i in range(10):
            inf.add_rule(
                Rule(
                    conditions=[Condition(predicate="A", args=[str(i)])],
                    actions=[Action("add", {"pred": "A", "args": [str(i + 1)], "deg": 1.0})],
                )
            )

        with pytest.raises(InferenceError, match="did not converge"):
            inf.run()

    @pytest.mark.unit
    def test_run_rule_priority(self):
        """Test that rules execute in priority order."""
        inf = FuzzyInfer()

        inf.add_fact(Fact("start", ["x"], 1.0))

        # Add rules with different priorities
        inf.add_rule(
            Rule(
                conditions=[Condition(predicate="start", args=["?x"])],
                actions=[Action("add", {"pred": "low-priority", "args": ["?x"], "deg": 1.0})],
                priority=1,
            )
        )

        inf.add_rule(
            Rule(
                conditions=[Condition(predicate="start", args=["?x"])],
                actions=[Action("add", {"pred": "high-priority", "args": ["?x"], "deg": 1.0})],
                priority=10,
            )
        )

        inf.run()

        # Both should be added, but high-priority should be processed first
        assert ("low-priority", ("x",)) in inf.facts
        assert ("high-priority", ("x",)) in inf.facts


class TestFuzzyInferQuerying:
    """Test querying functionality."""

    @pytest.mark.unit
    def test_query_by_predicate(self):
        """Test querying by predicate only."""
        inf = FuzzyInfer()
        inf.add_fact(Fact("is-zebra", ["sam"], 0.8))
        inf.add_fact(Fact("is-zebra", ["zara"], 0.9))
        inf.add_fact(Fact("is-lion", ["leo"], 1.0))

        results = inf.query("is-zebra")
        assert len(results) == 2
        assert all(f.predicate == "is-zebra" for f in results)

    @pytest.mark.unit
    def test_query_with_args(self):
        """Test querying with specific arguments."""
        inf = FuzzyInfer()
        inf.add_fact(Fact("is-zebra", ["sam"], 0.8))
        inf.add_fact(Fact("is-zebra", ["zara"], 0.9))

        results = inf.query("is-zebra", ["sam"])
        assert len(results) == 1
        assert results[0].args == ["sam"]

    @pytest.mark.unit
    def test_query_with_min_degree(self):
        """Test querying with minimum degree threshold."""
        inf = FuzzyInfer()
        inf.add_fact(Fact("is-tall", ["alice"], 0.9))
        inf.add_fact(Fact("is-tall", ["bob"], 0.6))
        inf.add_fact(Fact("is-tall", ["charlie"], 0.4))

        results = inf.query("is-tall", min_degree=0.7)
        assert len(results) == 1
        assert results[0].args == ["alice"]

    @pytest.mark.unit
    def test_query_with_variables(self):
        """Test querying with variable patterns."""
        inf = FuzzyInfer()
        inf.add_fact(Fact("loves", ["alice", "bob"], 0.9))
        inf.add_fact(Fact("loves", ["charlie", "diana"], 0.8))

        # Query for anyone who loves bob
        results = inf.query("loves", ["?x", "bob"])
        assert len(results) == 1
        assert results[0].args == ["alice", "bob"]

    @pytest.mark.unit
    def test_ask_simple(self):
        """Test ask method with simple conditions."""
        inf = FuzzyInfer()
        inf.add_fact(Fact("is-person", ["alice"], 1.0))
        inf.add_fact(Fact("is-person", ["bob"], 1.0))
        inf.add_fact(Fact("is-tall", ["alice"], 0.8))

        # Ask for tall people
        results = inf.ask(
            [{"pred": "is-person", "args": ["?x"]}, {"pred": "is-tall", "args": ["?x"]}]
        )

        assert len(results) == 1
        assert results[0] == {"?x": "alice"}

    @pytest.mark.unit
    def test_ask_list_format(self):
        """Test ask method with list format conditions."""
        inf = FuzzyInfer()
        inf.add_fact(Fact("is-mortal", ["socrates"], 1.0))

        results = inf.ask([["is-mortal", ["socrates"]]])
        assert len(results) == 1
        assert results[0] == {}  # No variables to bind

    @pytest.mark.unit
    def test_clear(self):
        """Test clearing the inference engine."""
        inf = FuzzyInfer()
        inf.add_fact(Fact("test", ["data"], 1.0))
        inf.add_rule(
            Rule(
                conditions=[Condition(predicate="test", args=["?x"])],
                actions=[Action("add", {"pred": "result", "args": ["?x"]})],
            )
        )

        result = inf.clear()
        assert result is inf  # Fluent interface
        assert len(inf.facts) == 0
        assert len(inf.rules) == 0
        assert len(inf._rule_history) == 0

    @pytest.mark.unit
    def test_explain(self):
        """Test explain method."""
        inf = FuzzyInfer()
        fact = Fact("is-zebra", ["sam"], 0.8)
        inf.add_fact(fact)

        explanation = inf.explain(fact)
        assert len(explanation) > 0
        assert "exists with degree 0.8" in explanation[0]

        # Test explaining non-existent fact
        explanation = inf.explain(Fact("is-lion", ["sam"], 1.0))
        assert "not found" in explanation[0]

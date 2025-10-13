"""
Unit tests for the models module.

Tests for Fact, Rule, Condition, Action, and RuleBuilder classes.
"""


import pytest

from fuzzy_infer.exceptions import (
    FactValidationError,
    RuleValidationError,
)
from fuzzy_infer.models import (
    Action,
    Condition,
    Fact,
    Rule,
    RuleBuilder,
)


class TestFact:
    """Test suite for the Fact dataclass."""

    @pytest.mark.unit
    def test_fact_creation(self):
        """Test basic fact creation."""
        fact = Fact("is-zebra", ["sam"], 0.8)
        assert fact.predicate == "is-zebra"
        assert fact.args == ["sam"]
        assert fact.degree == 0.8

    @pytest.mark.unit
    def test_fact_default_degree(self):
        """Test fact with default degree."""
        fact = Fact("is-person", ["alice"])
        assert fact.degree == 1.0

    @pytest.mark.unit
    def test_fact_validation_empty_predicate(self):
        """Test fact validation with empty predicate."""
        with pytest.raises(FactValidationError, match="Predicate cannot be empty"):
            Fact("", ["arg"])

    @pytest.mark.unit
    def test_fact_validation_invalid_args(self):
        """Test fact validation with invalid arguments."""
        with pytest.raises(FactValidationError, match="Arguments must be a list"):
            Fact("pred", "not-a-list")  # type: ignore

    @pytest.mark.unit
    def test_fact_validation_invalid_degree(self):
        """Test fact validation with invalid degree."""
        with pytest.raises(FactValidationError, match="Degree must be between 0 and 1"):
            Fact("pred", ["arg"], 1.5)

        with pytest.raises(FactValidationError, match="Degree must be between 0 and 1"):
            Fact("pred", ["arg"], -0.1)

    @pytest.mark.unit
    def test_fact_to_dict(self):
        """Test converting fact to dictionary."""
        fact = Fact("is-tall", ["bob"], 0.7)
        expected = {"pred": "is-tall", "args": ["bob"], "deg": 0.7}
        assert fact.to_dict() == expected

    @pytest.mark.unit
    def test_fact_from_dict(self):
        """Test creating fact from dictionary."""
        data = {"pred": "is-smart", "args": ["alice"], "deg": 0.9}
        fact = Fact.from_dict(data)
        assert fact.predicate == "is-smart"
        assert fact.args == ["alice"]
        assert fact.degree == 0.9

    @pytest.mark.unit
    def test_fact_from_dict_alternative_keys(self):
        """Test creating fact from dictionary with alternative keys."""
        data = {"predicate": "is-happy", "args": ["sam"], "degree": 0.85}
        fact = Fact.from_dict(data)
        assert fact.predicate == "is-happy"
        assert fact.degree == 0.85

    @pytest.mark.unit
    def test_fact_matches_pattern_exact(self):
        """Test pattern matching with exact match."""
        fact = Fact("is-zebra", ["sam"], 0.8)
        pattern = Fact("is-zebra", ["sam"], 1.0)
        matches, bindings = fact.matches_pattern(pattern)
        assert matches is True
        assert bindings == {}

    @pytest.mark.unit
    def test_fact_matches_pattern_with_variable(self):
        """Test pattern matching with variables."""
        fact = Fact("is-zebra", ["sam"], 0.8)
        pattern = Fact("is-zebra", ["?x"], 1.0)
        matches, bindings = fact.matches_pattern(pattern)
        assert matches is True
        assert bindings == {"?x": "sam"}

    @pytest.mark.unit
    def test_fact_matches_pattern_multiple_variables(self):
        """Test pattern matching with multiple variables."""
        fact = Fact("loves", ["alice", "bob"], 0.9)
        pattern = Fact("loves", ["?x", "?y"], 1.0)
        matches, bindings = fact.matches_pattern(pattern)
        assert matches is True
        assert bindings == {"?x": "alice", "?y": "bob"}

    @pytest.mark.unit
    def test_fact_matches_pattern_with_existing_bindings(self):
        """Test pattern matching with existing bindings."""
        fact = Fact("loves", ["alice", "bob"], 0.9)
        pattern = Fact("loves", ["?x", "?y"], 1.0)
        existing = {"?x": "alice"}
        matches, bindings = fact.matches_pattern(pattern, existing)
        assert matches is True
        assert bindings == {"?x": "alice", "?y": "bob"}

    @pytest.mark.unit
    def test_fact_matches_pattern_conflicting_bindings(self):
        """Test pattern matching with conflicting bindings."""
        fact = Fact("loves", ["alice", "bob"], 0.9)
        pattern = Fact("loves", ["?x", "?y"], 1.0)
        existing = {"?x": "charlie"}
        matches, bindings = fact.matches_pattern(pattern, existing)
        assert matches is False
        assert bindings == {"?x": "charlie"}

    @pytest.mark.unit
    def test_fact_matches_pattern_different_predicate(self):
        """Test pattern matching with different predicate."""
        fact = Fact("is-zebra", ["sam"], 0.8)
        pattern = Fact("is-lion", ["sam"], 1.0)
        matches, bindings = fact.matches_pattern(pattern)
        assert matches is False

    @pytest.mark.unit
    def test_fact_matches_pattern_different_arg_count(self):
        """Test pattern matching with different argument count."""
        fact = Fact("is-zebra", ["sam"], 0.8)
        pattern = Fact("is-zebra", ["sam", "extra"], 1.0)
        matches, bindings = fact.matches_pattern(pattern)
        assert matches is False

    @pytest.mark.unit
    def test_fact_hash(self):
        """Test fact hashing."""
        fact1 = Fact("is-zebra", ["sam"], 0.8)
        fact2 = Fact("is-zebra", ["sam"], 0.8)
        fact3 = Fact("is-zebra", ["sam"], 0.9)

        assert hash(fact1) == hash(fact2)
        assert hash(fact1) != hash(fact3)

    @pytest.mark.unit
    def test_fact_equality(self):
        """Test fact equality (ignores degree)."""
        fact1 = Fact("is-zebra", ["sam"], 0.8)
        fact2 = Fact("is-zebra", ["sam"], 0.9)
        fact3 = Fact("is-lion", ["sam"], 0.8)

        assert fact1 == fact2  # Same predicate and args, different degree
        assert fact1 != fact3  # Different predicate
        assert fact1 != "not a fact"


class TestCondition:
    """Test suite for the Condition dataclass."""

    @pytest.mark.unit
    def test_condition_simple(self):
        """Test simple condition creation."""
        cond = Condition(predicate="is-zebra", args=["?x"])
        assert cond.predicate == "is-zebra"
        assert cond.args == ["?x"]
        assert cond.negated is False

    @pytest.mark.unit
    def test_condition_with_degree(self):
        """Test condition with degree constraint."""
        cond = Condition(
            predicate="is-tall", args=["?x"], degree_var="?d", degree_constraint=[">", "?d", 0.7]
        )
        assert cond.degree_var == "?d"
        assert cond.degree_constraint == [">", "?d", 0.7]

    @pytest.mark.unit
    def test_condition_negated(self):
        """Test negated condition."""
        cond = Condition(predicate="has-hair", args=["?x"], negated=True)
        assert cond.negated is True

    @pytest.mark.unit
    def test_condition_or(self):
        """Test OR condition."""
        sub_conds = [
            Condition(predicate="is-mammal", args=["?x"]),
            Condition(predicate="has-hair", args=["?x"]),
        ]
        cond = Condition(or_conditions=sub_conds)
        assert cond.or_conditions == sub_conds

    @pytest.mark.unit
    def test_condition_and(self):
        """Test AND condition."""
        sub_conds = [
            Condition(predicate="is-person", args=["?x"]),
            Condition(predicate="is-tall", args=["?x"]),
        ]
        cond = Condition(and_conditions=sub_conds)
        assert cond.and_conditions == sub_conds

    @pytest.mark.unit
    def test_condition_validation(self):
        """Test condition validation."""
        with pytest.raises(RuleValidationError, match="must have a predicate or logical operators"):
            Condition()

    @pytest.mark.unit
    def test_condition_to_dict_simple(self):
        """Test converting simple condition to dictionary."""
        cond = Condition(predicate="is-zebra", args=["?x"])
        expected = {"pred": "is-zebra", "args": ["?x"]}
        assert cond.to_dict() == expected

    @pytest.mark.unit
    def test_condition_to_dict_with_degree(self):
        """Test converting condition with degree to dictionary."""
        cond = Condition(
            predicate="is-tall", args=["?x"], degree_var="?d", degree_constraint=[">", "?d", 0.7]
        )
        expected = {"pred": "is-tall", "args": ["?x"], "deg": "?d", "deg-pred": [">", "?d", 0.7]}
        assert cond.to_dict() == expected

    @pytest.mark.unit
    def test_condition_to_dict_negated(self):
        """Test converting negated condition to dictionary."""
        cond = Condition(predicate="has-hair", args=["?x"], negated=True)
        expected = {"not": {"pred": "has-hair", "args": ["?x"]}}
        assert cond.to_dict() == expected

    @pytest.mark.unit
    def test_condition_to_dict_or(self):
        """Test converting OR condition to dictionary."""
        cond = Condition(
            or_conditions=[
                Condition(predicate="is-mammal", args=["?x"]),
                Condition(predicate="has-hair", args=["?x"]),
            ]
        )
        expected = {
            "or": [{"pred": "is-mammal", "args": ["?x"]}, {"pred": "has-hair", "args": ["?x"]}]
        }
        assert cond.to_dict() == expected

    @pytest.mark.unit
    def test_condition_from_dict_simple(self):
        """Test creating condition from dictionary."""
        data = {"pred": "is-zebra", "args": ["?x"]}
        cond = Condition.from_dict(data)
        assert cond.predicate == "is-zebra"
        assert cond.args == ["?x"]

    @pytest.mark.unit
    def test_condition_from_dict_with_degree(self):
        """Test creating condition with degree from dictionary."""
        data = {"pred": "is-tall", "args": ["?x"], "deg": "?d", "deg-pred": [">", "?d", 0.7]}
        cond = Condition.from_dict(data)
        assert cond.degree_var == "?d"
        assert cond.degree_constraint == [">", "?d", 0.7]

    @pytest.mark.unit
    def test_condition_from_dict_negated(self):
        """Test creating negated condition from dictionary."""
        data = {"not": {"pred": "has-hair", "args": ["?x"]}}
        cond = Condition.from_dict(data)
        assert cond.negated is True
        assert cond.predicate == "has-hair"

    @pytest.mark.unit
    def test_condition_from_dict_or(self):
        """Test creating OR condition from dictionary."""
        data = {"or": [{"pred": "is-mammal", "args": ["?x"]}, {"pred": "has-hair", "args": ["?x"]}]}
        cond = Condition.from_dict(data)
        assert len(cond.or_conditions) == 2
        assert cond.or_conditions[0].predicate == "is-mammal"


class TestAction:
    """Test suite for the Action dataclass."""

    @pytest.mark.unit
    def test_action_add(self):
        """Test add action creation."""
        fact_dict = {"pred": "has-stripes", "args": ["?x"], "deg": 0.9}
        action = Action("add", fact_dict)
        assert action.action_type == "add"
        assert action.fact == fact_dict

    @pytest.mark.unit
    def test_action_remove(self):
        """Test remove action creation."""
        fact_dict = {"pred": "is-unknown", "args": ["?x"]}
        action = Action("remove", fact_dict)
        assert action.action_type == "remove"

    @pytest.mark.unit
    def test_action_modify(self):
        """Test modify action creation."""
        fact_dict = {"pred": "confidence", "args": ["?x"], "deg": 0.5}
        action = Action("modify", fact_dict)
        assert action.action_type == "modify"

    @pytest.mark.unit
    def test_action_validation_invalid_type(self):
        """Test action validation with invalid type."""
        with pytest.raises(RuleValidationError, match="Invalid action type"):
            Action("invalid", {"pred": "test"})

    @pytest.mark.unit
    def test_action_validation_no_fact(self):
        """Test action validation with no fact."""
        with pytest.raises(RuleValidationError, match="Action must specify a fact"):
            Action("add", {})

    @pytest.mark.unit
    def test_action_to_dict(self):
        """Test converting action to dictionary."""
        fact_dict = {"pred": "has-stripes", "args": ["?x"], "deg": 0.9}
        action = Action("add", fact_dict)
        expected = {"action": "add", "fact": fact_dict}
        assert action.to_dict() == expected

    @pytest.mark.unit
    def test_action_from_dict(self):
        """Test creating action from dictionary."""
        data = {"action": "add", "fact": {"pred": "has-stripes", "args": ["?x"], "deg": 0.9}}
        action = Action.from_dict(data)
        assert action.action_type == "add"
        assert action.fact["pred"] == "has-stripes"


class TestRule:
    """Test suite for the Rule dataclass."""

    @pytest.mark.unit
    def test_rule_creation(self):
        """Test basic rule creation."""
        conditions = [Condition(predicate="is-zebra", args=["?x"])]
        actions = [Action("add", {"pred": "has-stripes", "args": ["?x"]})]
        rule = Rule(conditions, actions)
        assert rule.conditions == conditions
        assert rule.actions == actions
        assert rule.name is None
        assert rule.priority == 0

    @pytest.mark.unit
    def test_rule_with_name_and_priority(self):
        """Test rule with name and priority."""
        conditions = [Condition(predicate="is-person", args=["?x"])]
        actions = [Action("add", {"pred": "is-mortal", "args": ["?x"]})]
        rule = Rule(conditions, actions, name="mortality-rule", priority=10)
        assert rule.name == "mortality-rule"
        assert rule.priority == 10

    @pytest.mark.unit
    def test_rule_validation_no_conditions(self):
        """Test rule validation with no conditions."""
        actions = [Action("add", {"pred": "test"})]
        with pytest.raises(RuleValidationError, match="Rule must have at least one condition"):
            Rule([], actions)

    @pytest.mark.unit
    def test_rule_validation_no_actions(self):
        """Test rule validation with no actions."""
        conditions = [Condition(predicate="test", args=[])]
        with pytest.raises(RuleValidationError, match="Rule must have at least one action"):
            Rule(conditions, [])

    @pytest.mark.unit
    def test_rule_to_dict(self):
        """Test converting rule to dictionary."""
        conditions = [Condition(predicate="is-zebra", args=["?x"])]
        actions = [Action("add", {"pred": "has-stripes", "args": ["?x"]})]
        rule = Rule(conditions, actions, name="zebra-rule", priority=5)

        result = rule.to_dict()
        assert "cond" in result
        assert "actions" in result
        assert result["name"] == "zebra-rule"
        assert result["priority"] == 5

    @pytest.mark.unit
    def test_rule_from_dict(self):
        """Test creating rule from dictionary."""
        data = {
            "cond": [{"pred": "is-zebra", "args": ["?x"]}],
            "actions": [{"action": "add", "fact": {"pred": "has-stripes", "args": ["?x"]}}],
            "name": "zebra-rule",
            "priority": 5,
        }
        rule = Rule.from_dict(data)
        assert len(rule.conditions) == 1
        assert len(rule.actions) == 1
        assert rule.name == "zebra-rule"
        assert rule.priority == 5

    @pytest.mark.unit
    def test_rule_from_dict_alternative_keys(self):
        """Test creating rule from dictionary with alternative keys."""
        data = {
            "conditions": [{"pred": "is-person", "args": ["?x"]}],
            "actions": [{"action": "add", "fact": {"pred": "is-mortal", "args": ["?x"]}}],
        }
        rule = Rule.from_dict(data)
        assert len(rule.conditions) == 1
        assert rule.conditions[0].predicate == "is-person"


class TestRuleBuilder:
    """Test suite for the RuleBuilder class."""

    @pytest.mark.unit
    def test_builder_simple_rule(self):
        """Test building a simple rule."""
        rule = RuleBuilder().when("is-zebra", ["?x"]).then_add("has-stripes", ["?x"]).build()

        assert len(rule.conditions) == 1
        assert rule.conditions[0].predicate == "is-zebra"
        assert len(rule.actions) == 1
        assert rule.actions[0].action_type == "add"

    @pytest.mark.unit
    def test_builder_with_degree_constraint(self):
        """Test building rule with degree constraint."""
        rule = (
            RuleBuilder()
            .when("is-tall", ["?x"])
            .with_degree_greater_than(0.7)
            .then_add("is-very-tall", ["?x"])
            .build()
        )

        assert rule.conditions[0].degree_var == "?d"
        assert rule.conditions[0].degree_constraint == [">", "?d", 0.7]

    @pytest.mark.unit
    def test_builder_with_degree_multiplication(self):
        """Test building rule with degree multiplication."""
        rule = (
            RuleBuilder()
            .when("is-zebra", ["?x"])
            .with_degree_greater_than(0.5)
            .then_add("has-stripes", ["?x"])
            .with_degree_multiplied_by(0.9)
            .build()
        )

        assert rule.actions[0].fact["deg"] == ["*", 0.9, "?d"]

    @pytest.mark.unit
    def test_builder_negated_condition(self):
        """Test building rule with negated condition."""
        rule = (
            RuleBuilder()
            .when("is-mammal", ["?x"])
            .when_not("has-hair", ["?x"])
            .then_add("is-bald-mammal", ["?x"])
            .build()
        )

        assert len(rule.conditions) == 2
        assert rule.conditions[1].negated is True

    @pytest.mark.unit
    def test_builder_multiple_conditions_and_actions(self):
        """Test building rule with multiple conditions and actions."""
        rule = (
            RuleBuilder()
            .when("is-person", ["?x"])
            .when("is-tall", ["?x"])
            .with_degree_greater_than(0.8)
            .then_add("is-tall-person", ["?x"])
            .then_add("needs-tall-clothes", ["?x"])
            .build()
        )

        assert len(rule.conditions) == 2
        assert len(rule.actions) == 2

    @pytest.mark.unit
    def test_builder_remove_action(self):
        """Test building rule with remove action."""
        rule = (
            RuleBuilder()
            .when("is-contradicted", ["?x"])
            .then_remove("is-uncertain", ["?x"])
            .build()
        )

        assert rule.actions[0].action_type == "remove"

    @pytest.mark.unit
    def test_builder_with_name_and_priority(self):
        """Test building rule with name and priority."""
        rule = (
            RuleBuilder()
            .named("important-rule")
            .with_priority(100)
            .when("is-critical", ["?x"])
            .then_add("handle-immediately", ["?x"])
            .build()
        )

        assert rule.name == "important-rule"
        assert rule.priority == 100

    @pytest.mark.unit
    def test_builder_less_than_constraint(self):
        """Test building rule with less than constraint."""
        rule = (
            RuleBuilder()
            .when("confidence", ["?x"])
            .with_degree_less_than(0.3)
            .then_add("is-uncertain", ["?x"])
            .build()
        )

        assert rule.conditions[0].degree_constraint == ["<", "?d", 0.3]

    @pytest.mark.unit
    def test_builder_validation_degree_without_condition(self):
        """Test builder validation for degree without condition."""
        builder = RuleBuilder()
        with pytest.raises(RuleValidationError, match="No condition to add degree constraint"):
            builder.with_degree_greater_than(0.5)

    @pytest.mark.unit
    def test_builder_validation_degree_multiply_without_action(self):
        """Test builder validation for degree multiply without action."""
        builder = RuleBuilder()
        builder.when("test", ["?x"])
        with pytest.raises(RuleValidationError, match="No add action to modify degree"):
            builder.with_degree_multiplied_by(0.5)

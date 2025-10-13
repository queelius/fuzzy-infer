"""
Integration tests for complete inference scenarios.

Tests that verify end-to-end functionality of the FuzzyInfer system
with realistic examples and complex rule chains.
"""

import pytest

from fuzzy_infer import Fact, FuzzyInfer, RuleBuilder


class TestClassicalInference:
    """Test classical logic inference scenarios."""

    @pytest.mark.integration
    def test_socrates_mortality(self):
        """Classic Socrates mortality example."""
        inf = FuzzyInfer()

        # Add facts
        inf.add_fact(Fact("is-human", ["socrates"], 1.0))
        inf.add_fact(Fact("is-greek", ["socrates"], 1.0))

        # Add rules
        inf.add_rule(
            RuleBuilder()
            .when("is-human", ["?x"])
            .then_add("is-mortal", ["?x"])
            .named("human-mortality")
            .build()
        )

        inf.add_rule(
            RuleBuilder()
            .when("is-greek", ["?x"])
            .when("is-human", ["?x"])
            .then_add("is-philosopher-candidate", ["?x"])
            .build()
        )

        # Run inference
        inf.run()

        # Check results
        assert inf.query("is-mortal", ["socrates"])[0].degree == 1.0
        assert inf.query("is-philosopher-candidate", ["socrates"])[0].degree == 1.0

    @pytest.mark.integration
    def test_family_relationships(self):
        """Test family relationship inference."""
        inf = FuzzyInfer()

        # Add family facts
        inf.add_facts(
            [
                Fact("parent", ["john", "mary"], 1.0),
                Fact("parent", ["john", "tom"], 1.0),
                Fact("parent", ["susan", "mary"], 1.0),
                Fact("parent", ["susan", "tom"], 1.0),
                Fact("male", ["john"], 1.0),
                Fact("male", ["tom"], 1.0),
                Fact("female", ["susan"], 1.0),
                Fact("female", ["mary"], 1.0),
            ]
        )

        # Add relationship rules
        rules = [
            # Father rule
            {
                "cond": [
                    {"pred": "parent", "args": ["?x", "?y"]},
                    {"pred": "male", "args": ["?x"]},
                ],
                "actions": [{"action": "add", "fact": {"pred": "father", "args": ["?x", "?y"]}}],
            },
            # Mother rule
            {
                "cond": [
                    {"pred": "parent", "args": ["?x", "?y"]},
                    {"pred": "female", "args": ["?x"]},
                ],
                "actions": [{"action": "add", "fact": {"pred": "mother", "args": ["?x", "?y"]}}],
            },
            # Sibling rule
            {
                "cond": [
                    {"pred": "parent", "args": ["?p", "?x"]},
                    {"pred": "parent", "args": ["?p", "?y"]},
                ],
                "actions": [{"action": "add", "fact": {"pred": "sibling", "args": ["?x", "?y"]}}],
            },
        ]

        inf.add_rules(rules)
        inf.run()

        # Check inferred relationships
        assert len(inf.query("father", ["john", "mary"])) == 1
        assert len(inf.query("father", ["john", "tom"])) == 1
        assert len(inf.query("mother", ["susan", "mary"])) == 1
        assert len(inf.query("mother", ["susan", "tom"])) == 1
        assert len(inf.query("sibling", ["mary", "tom"])) == 1
        assert len(inf.query("sibling", ["tom", "mary"])) == 1


class TestFuzzyInference:
    """Test fuzzy logic inference scenarios."""

    @pytest.mark.integration
    def test_animal_classification(self):
        """Test fuzzy animal classification."""
        inf = FuzzyInfer()

        # Sam is somewhat zebra-like and somewhat horse-like
        inf.add_facts(
            [
                Fact("has-stripes", ["sam"], 0.7),
                Fact("has-mane", ["sam"], 0.9),
                Fact("is-equine", ["sam"], 1.0),
                Fact("eats-grass", ["sam"], 1.0),
            ]
        )

        # Zebra identification rule
        inf.add_rule(
            RuleBuilder()
            .when("has-stripes", ["?x"])
            .with_degree_greater_than(0.6)
            .when("is-equine", ["?x"])
            .then_add("is-zebra", ["?x"])
            .with_degree_multiplied_by(0.9)
            .with_priority(10)
            .build()
        )

        # Horse identification rule
        inf.add_rule(
            RuleBuilder()
            .when("has-mane", ["?x"])
            .with_degree_greater_than(0.7)
            .when("is-equine", ["?x"])
            .when_not("has-stripes", ["?x"])
            .then_add("is-horse", ["?x"])
            .with_degree_multiplied_by(0.95)
            .build()
        )

        # Herbivore rule
        inf.add_rule(
            RuleBuilder().when("eats-grass", ["?x"]).then_add("is-herbivore", ["?x"]).build()
        )

        inf.run()

        # Check fuzzy classifications
        zebra_facts = inf.query("is-zebra", ["sam"])
        assert len(zebra_facts) == 1
        assert zebra_facts[0].degree == pytest.approx(0.63)  # 0.7 * 0.9

        # Horse rule shouldn't fire due to has-stripes
        horse_facts = inf.query("is-horse", ["sam"])
        assert len(horse_facts) == 0

        # Herbivore should be certain
        herb_facts = inf.query("is-herbivore", ["sam"])
        assert len(herb_facts) == 1
        assert herb_facts[0].degree == 1.0

    @pytest.mark.integration
    def test_height_classification(self):
        """Test fuzzy height classification with chained rules."""
        inf = FuzzyInfer()

        # People with fuzzy height measurements
        inf.add_facts(
            [
                Fact("height-cm", ["alice", 175], 1.0),
                Fact("height-cm", ["bob", 165], 1.0),
                Fact("height-cm", ["charlie", 190], 1.0),
                Fact("is-person", ["alice"], 1.0),
                Fact("is-person", ["bob"], 1.0),
                Fact("is-person", ["charlie"], 1.0),
            ]
        )

        # Height classification rules
        rules = [
            # Tall classification (>170cm)
            {
                "cond": [
                    {"pred": "height-cm", "args": ["?x", 175]},
                    {"pred": "is-person", "args": ["?x"]},
                ],
                "actions": [
                    {"action": "add", "fact": {"pred": "is-tall", "args": ["?x"], "deg": 0.7}}
                ],
            },
            # Very tall classification (>185cm)
            {
                "cond": [
                    {"pred": "height-cm", "args": ["?x", 190]},
                    {"pred": "is-person", "args": ["?x"]},
                ],
                "actions": [
                    {"action": "add", "fact": {"pred": "is-tall", "args": ["?x"], "deg": 1.0}},
                    {"action": "add", "fact": {"pred": "is-very-tall", "args": ["?x"], "deg": 0.9}},
                ],
            },
            # Basketball candidate rule
            {
                "cond": [
                    {"pred": "is-tall", "args": ["?x"], "deg": "?d", "deg-pred": [">", "?d", 0.6]}
                ],
                "actions": [
                    {
                        "action": "add",
                        "fact": {
                            "pred": "basketball-candidate",
                            "args": ["?x"],
                            "deg": ["*", "?d", 0.8],
                        },
                    }
                ],
            },
        ]

        inf.add_rules(rules)
        inf.run()

        # Check classifications
        alice_tall = inf.query("is-tall", ["alice"])
        assert len(alice_tall) == 1
        assert alice_tall[0].degree == 0.7

        charlie_tall = inf.query("is-tall", ["charlie"])
        assert len(charlie_tall) == 1
        assert charlie_tall[0].degree == 1.0  # Fuzzy OR: max(existing, new)

        charlie_very_tall = inf.query("is-very-tall", ["charlie"])
        assert len(charlie_very_tall) == 1
        assert charlie_very_tall[0].degree == 0.9

        # Basketball candidates
        alice_bb = inf.query("basketball-candidate", ["alice"])
        assert len(alice_bb) == 1
        assert alice_bb[0].degree == pytest.approx(0.56)  # 0.7 * 0.8

        charlie_bb = inf.query("basketball-candidate", ["charlie"])
        assert len(charlie_bb) == 1
        assert charlie_bb[0].degree == pytest.approx(0.8)  # 1.0 * 0.8


class TestComplexRuleChaining:
    """Test complex rule chaining and interactions."""

    @pytest.mark.integration
    def test_medical_diagnosis_chain(self):
        """Test medical diagnosis with multiple symptoms and chained inferences."""
        inf = FuzzyInfer()

        # Patient symptoms (with uncertainty)
        inf.add_facts(
            [
                Fact("has-fever", ["patient1"], 0.9),
                Fact("has-cough", ["patient1"], 0.8),
                Fact("has-fatigue", ["patient1"], 0.7),
                Fact("has-headache", ["patient1"], 0.6),
            ]
        )

        # Diagnosis rules
        rules = [
            # Flu symptoms
            {
                "cond": [
                    {
                        "pred": "has-fever",
                        "args": ["?x"],
                        "deg": "?f",
                        "deg-pred": [">", "?f", 0.7],
                    },
                    {
                        "pred": "has-cough",
                        "args": ["?x"],
                        "deg": "?c",
                        "deg-pred": [">", "?c", 0.5],
                    },
                ],
                "actions": [
                    {
                        "action": "add",
                        "fact": {
                            "pred": "possible-flu",
                            "args": ["?x"],
                            "deg": ["min", "?f", "?c"],
                        },
                    }
                ],
            },
            # Cold symptoms
            {
                "cond": [
                    {"pred": "has-cough", "args": ["?x"], "deg": "?c"},
                    {"not": {"pred": "has-fever", "args": ["?x"]}},
                ],
                "actions": [
                    {
                        "action": "add",
                        "fact": {"pred": "possible-cold", "args": ["?x"], "deg": ["*", "?c", 0.7]},
                    }
                ],
            },
            # Severity assessment
            {
                "cond": [
                    {
                        "pred": "possible-flu",
                        "args": ["?x"],
                        "deg": "?d",
                        "deg-pred": [">", "?d", 0.7],
                    },
                    {"pred": "has-fatigue", "args": ["?x"]},
                ],
                "actions": [
                    {"action": "add", "fact": {"pred": "needs-rest", "args": ["?x"], "deg": 1.0}},
                    {
                        "action": "add",
                        "fact": {"pred": "severity-high", "args": ["?x"], "deg": "?d"},
                    },
                ],
            },
            # Treatment recommendation
            {
                "cond": [
                    {
                        "or": [
                            {"pred": "possible-flu", "args": ["?x"]},
                            {"pred": "possible-cold", "args": ["?x"]},
                        ]
                    },
                    {"pred": "needs-rest", "args": ["?x"]},
                ],
                "actions": [
                    {
                        "action": "add",
                        "fact": {"pred": "recommend-treatment", "args": ["?x"], "deg": 0.95},
                    }
                ],
            },
        ]

        inf.add_rules(rules)
        inf.run()

        # Check diagnosis
        flu = inf.query("possible-flu", ["patient1"])
        assert len(flu) == 1
        assert flu[0].degree == pytest.approx(0.8)  # min(0.9, 0.8)

        # No cold diagnosis (has fever)
        cold = inf.query("possible-cold", ["patient1"])
        assert len(cold) == 0

        # Check recommendations
        rest = inf.query("needs-rest", ["patient1"])
        assert len(rest) == 1
        assert rest[0].degree == 1.0

        severity = inf.query("severity-high", ["patient1"])
        assert len(severity) == 1
        assert severity[0].degree == pytest.approx(0.8)

        treatment = inf.query("recommend-treatment", ["patient1"])
        assert len(treatment) == 1
        assert treatment[0].degree == 0.95

    @pytest.mark.integration
    def test_weather_prediction_chain(self):
        """Test weather prediction with multiple factors."""
        with FuzzyInfer.session() as inf:
            # Weather observations
            inf.add_facts(
                [
                    Fact("humidity", ["today"], 0.85),
                    Fact("pressure-dropping", ["today"], 0.7),
                    Fact("clouds-dark", ["today"], 0.6),
                    Fact("temperature-drop", ["today"], 0.4),
                ]
            )

            # Weather prediction rules
            inf.add_rule(
                RuleBuilder()
                .when("humidity", ["?day"])
                .with_degree_greater_than(0.8)
                .when("pressure-dropping", ["?day"])
                .with_degree_greater_than(0.6)
                .then_add("rain-likely", ["?day"])
                .with_degree_multiplied_by(0.9)
                .named("rain-prediction")
                .build()
            )

            inf.add_rule(
                RuleBuilder()
                .when("clouds-dark", ["?day"])
                .with_degree_greater_than(0.5)
                .when("rain-likely", ["?day"])
                .then_add("storm-possible", ["?day"])
                .with_degree_multiplied_by(0.8)
                .build()
            )

            inf.add_rule(
                RuleBuilder()
                .when("temperature-drop", ["?day"])
                .with_degree_less_than(0.5)
                .when("rain-likely", ["?day"])
                .then_add("light-rain", ["?day"])
                .with_degree_multiplied_by(1.0)
                .build()
            )

            # Run inference
            inf.run()

            # Check predictions
            rain = inf.query("rain-likely", ["today"])
            assert len(rain) == 1
            assert rain[0].degree == pytest.approx(0.63)  # 0.7 * 0.9

            storm = inf.query("storm-possible", ["today"])
            assert len(storm) == 1
            assert storm[0].degree == pytest.approx(0.504)  # 0.63 * 0.8

            light = inf.query("light-rain", ["today"])
            assert len(light) == 1
            assert light[0].degree == pytest.approx(0.63)  # 0.63 * 1.0


class TestLogicalOperators:
    """Test complex logical operators in conditions."""

    @pytest.mark.integration
    def test_or_conditions(self):
        """Test OR conditions in rules."""
        inf = FuzzyInfer()

        inf.add_facts(
            [
                Fact("has-wings", ["bird1"], 1.0),
                Fact("is-airplane", ["plane1"], 1.0),
                Fact("is-superman", ["clark"], 1.0),
            ]
        )

        # Rule with OR condition
        rule = {
            "cond": [
                {
                    "or": [
                        {"pred": "has-wings", "args": ["?x"]},
                        {"pred": "is-airplane", "args": ["?x"]},
                        {"pred": "is-superman", "args": ["?x"]},
                    ]
                }
            ],
            "actions": [{"action": "add", "fact": {"pred": "can-fly", "args": ["?x"], "deg": 0.9}}],
        }

        inf.add_rule(rule)
        inf.run()

        # All three should be able to fly
        assert len(inf.query("can-fly", ["bird1"])) == 1
        assert len(inf.query("can-fly", ["plane1"])) == 1
        assert len(inf.query("can-fly", ["clark"])) == 1

    @pytest.mark.integration
    def test_and_or_combinations(self):
        """Test combinations of AND and OR conditions."""
        inf = FuzzyInfer()

        inf.add_facts(
            [
                Fact("is-student", ["alice"], 1.0),
                Fact("has-degree", ["alice"], 1.0),
                Fact("is-student", ["bob"], 1.0),
                Fact("is-working", ["bob"], 1.0),
                Fact("has-degree", ["charlie"], 1.0),
                Fact("is-working", ["charlie"], 1.0),
            ]
        )

        # Complex condition: (student AND degree) OR (working AND degree)
        rule = {
            "cond": [
                {
                    "or": [
                        {
                            "and": [
                                {"pred": "is-student", "args": ["?x"]},
                                {"pred": "has-degree", "args": ["?x"]},
                            ]
                        },
                        {
                            "and": [
                                {"pred": "is-working", "args": ["?x"]},
                                {"pred": "has-degree", "args": ["?x"]},
                            ]
                        },
                    ]
                }
            ],
            "actions": [{"action": "add", "fact": {"pred": "educated-person", "args": ["?x"]}}],
        }

        inf.add_rule(rule)
        inf.run()

        # Alice and Charlie should be educated, Bob shouldn't (no degree)
        assert len(inf.query("educated-person", ["alice"])) == 1
        assert len(inf.query("educated-person", ["charlie"])) == 1
        assert len(inf.query("educated-person", ["bob"])) == 0

    @pytest.mark.integration
    def test_negation_with_fuzzy(self):
        """Test negation with fuzzy values."""
        inf = FuzzyInfer()

        inf.add_facts(
            [
                Fact("is-mammal", ["dolphin"], 1.0),
                Fact("lives-in-water", ["dolphin"], 1.0),
                Fact("is-mammal", ["cat"], 1.0),
                Fact("lives-on-land", ["cat"], 1.0),
            ]
        )

        # Rule for aquatic mammals
        rule1 = {
            "cond": [
                {"pred": "is-mammal", "args": ["?x"]},
                {"pred": "lives-in-water", "args": ["?x"]},
                {"not": {"pred": "lives-on-land", "args": ["?x"]}},
            ],
            "actions": [{"action": "add", "fact": {"pred": "is-aquatic-mammal", "args": ["?x"]}}],
        }

        # Rule for terrestrial mammals
        rule2 = {
            "cond": [
                {"pred": "is-mammal", "args": ["?x"]},
                {"pred": "lives-on-land", "args": ["?x"]},
                {"not": {"pred": "lives-in-water", "args": ["?x"]}},
            ],
            "actions": [
                {"action": "add", "fact": {"pred": "is-terrestrial-mammal", "args": ["?x"]}}
            ],
        }

        inf.add_rules([rule1, rule2])
        inf.run()

        # Check classifications
        assert len(inf.query("is-aquatic-mammal", ["dolphin"])) == 1
        assert len(inf.query("is-terrestrial-mammal", ["cat"])) == 1
        assert len(inf.query("is-aquatic-mammal", ["cat"])) == 0
        assert len(inf.query("is-terrestrial-mammal", ["dolphin"])) == 0


class TestFluentAPI:
    """Test the fluent/chainable API."""

    @pytest.mark.integration
    def test_fluent_interface_complete(self):
        """Test complete inference using fluent interface."""
        results = (
            FuzzyInfer()
            .add_fact(Fact("is-bird", ["tweety"], 0.9))
            .add_fact(Fact("is-yellow", ["tweety"], 1.0))
            .add_rule(
                RuleBuilder()
                .when("is-bird", ["?x"])
                .with_degree_greater_than(0.8)
                .then_add("has-wings", ["?x"])
                .build()
            )
            .add_rule(
                RuleBuilder()
                .when("is-bird", ["?x"])
                .when("is-yellow", ["?x"])
                .then_add("is-canary", ["?x"])
                .with_degree_multiplied_by(0.95)
                .build()
            )
            .run()
            .query("is-canary", ["tweety"])
        )

        assert len(results) == 1
        assert results[0].degree == pytest.approx(0.855)  # 0.9 * 0.95

    @pytest.mark.integration
    def test_context_manager_session(self):
        """Test context manager for inference sessions."""
        with FuzzyInfer.session(max_iterations=50) as session:
            session.add_facts([Fact("A", ["x"], 1.0), Fact("B", ["y"], 0.8)])

            session.add_rule(
                {
                    "cond": [{"pred": "A", "args": ["?x"]}],
                    "actions": [{"action": "add", "fact": {"pred": "C", "args": ["?x"]}}],
                }
            )

            session.run()

            results = session.query("C", ["x"])
            assert len(results) == 1
            assert results[0].degree == 1.0

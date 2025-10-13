#!/usr/bin/env python3
"""
Comprehensive examples of the FuzzyInfer v2.0 Fluent API.

This demonstrates the beautiful, Pythonic interface for fuzzy inference
with method chaining, operator overloading, and functional programming patterns.
"""

import json
from pathlib import Path

from fuzzy_infer.fluent import (
    FluentKB,
    FuzzySession,
    Pipeline,
    fuzzy,
    when,
    then,
    stream_session,
)


def example_1_beautiful_chaining():
    """Beautiful method chaining for elegant inference."""
    print("\n" + "=" * 60)
    print("Example 1: Beautiful Method Chaining")
    print("=" * 60)

    # Everything flows naturally
    results = (
        FluentKB()
        .fact("is-bird", ["robin"], 0.9)
        .fact("is-bird", ["eagle"], 1.0)
        .fact("is-bird", ["penguin"], 0.95)
        .fact("can-swim", ["penguin"], 1.0)
        .fact("is-flightless", ["penguin"], 0.98)
        .rule(
            when=("is-bird", "?x"),
            then=("can-fly", "?x", 0.9),
            name="birds-can-fly"
        )
        .rule(
            when=("is-flightless", "?x"),
            then=("can-fly", "?x", 0.1),
            name="flightless-override",
            priority=100  # Higher priority overrides
        )
        .infer()
        .where("can-fly")
    )

    print(f"Flying creatures found: {len(results)}")
    for fact in results:
        print(f"  - {fact.args[0]} can fly with confidence {fact.degree:.2%}")


def example_2_session_context_manager():
    """Context manager for clean session management."""
    print("\n" + "=" * 60)
    print("Example 2: Session Context Manager")
    print("=" * 60)

    with FuzzySession() as session:
        # Add facts using tuple notation
        session.facts(
            ("is-mammal", ["dog"], 1.0),
            ("is-mammal", ["cat"], 1.0),
            ("is-mammal", ["whale"], 0.95),
            ("lives-in-water", ["whale"], 1.0),
            ("has-fur", ["dog"], 0.98),
            ("has-fur", ["cat"], 0.99),
        )

        # Add rules with natural syntax
        session.rule(
            when=("is-mammal", "?x"),
            then=("warm-blooded", "?x", 0.99)
        ).rule(
            when=("has-fur", "?x"),
            then=("cuddly", "?x", 0.8)
        )

        # Inference runs automatically at context exit
        # But we can run it explicitly if needed
        session.infer()

        # Query with filtering
        warm = session.query("warm-blooded").having_degree('>', 0.9)
        print(f"Warm-blooded creatures: {[f.args[0] for f in warm]}")

        cuddly = session.where("cuddly")
        if cuddly:
            print(f"Cuddly animals: {[f.args[0] for f in cuddly]}")


def example_3_operator_overloading():
    """Using operator overloading for natural rule syntax."""
    print("\n" + "=" * 60)
    print("Example 3: Operator Overloading")
    print("=" * 60)

    kb = FluentKB()

    # Use subscript notation for patterns
    kb.facts(
        ("temperature", ["room-1"], 0.8),  # 80% hot
        ("humidity", ["room-1"], 0.6),     # 60% humid
        ("temperature", ["room-2"], 0.3),  # 30% hot (cool)
        ("humidity", ["room-2"], 0.2),     # 20% humid (dry)
    )

    # Natural pattern matching with operators
    # Pattern: if temperature > 0.7 then turn on AC
    temp_pattern = kb["temperature"]["?room"] >= 0.7
    ac_action = ("ac-on", "?room", 0.95)

    # Create rule with >> operator
    kb.rule(
        when=temp_pattern,
        then=ac_action,
        name="temperature-control"
    )

    # Another rule using pattern matching
    humid_pattern = kb["humidity"]["?room"] > 0.5
    dehumidifier_action = ("dehumidifier-on", "?room", 0.9)

    kb.rule(
        when=humid_pattern,
        then=dehumidifier_action,
        name="humidity-control"
    )

    kb.infer()

    # Check what's on
    ac_on = kb.where("ac-on")
    dehumidifier_on = kb.where("dehumidifier-on")

    print(f"AC turned on in: {[f.args[0] for f in ac_on]}")
    print(f"Dehumidifier on in: {[f.args[0] for f in dehumidifier_on]}")


def example_4_functional_style():
    """Functional programming patterns with lambdas."""
    print("\n" + "=" * 60)
    print("Example 4: Functional Style")
    print("=" * 60)

    # Quick fuzzy KB creation
    kb = fuzzy(
        ("age", ["alice"], 0.3),    # Young (30% old)
        ("age", ["bob"], 0.7),      # Middle-aged (70% old)
        ("age", ["charlie"], 0.95), # Elderly (95% old)
        ("active", ["alice"], 0.9),
        ("active", ["bob"], 0.6),
        ("active", ["charlie"], 0.3),
    )

    # Add computed rules
    kb.rule(
        when=("age", "?person"),
        then=lambda facts: [
            ("life-stage", facts["?person"], "young", 1.0 - facts.degree),
            ("life-stage", facts["?person"], "old", facts.degree)
        ]
    )

    kb.infer()

    # Functional query with map
    young_people = (
        kb.query("life-stage")
        .where(lambda f: f.args[1] == "young" and f.degree > 0.5)
        .map(lambda f: f.args[0])
    )

    print(f"Young people: {young_people}")

    # Chain multiple operations
    health_scores = (
        kb.where("active")
        .having_degree('>', 0.5)
        .map(lambda f: {
            "person": f.args[0],
            "activity": f.degree,
            "health": f.degree * 0.8 + 0.2  # Health score formula
        })
    )

    print("Health scores:")
    for score in health_scores:
        print(f"  {score['person']}: {score['health']:.2%}")


def example_5_pipeline_builder():
    """Complex inference pipelines."""
    print("\n" + "=" * 60)
    print("Example 5: Pipeline Builder")
    print("=" * 60)

    # Build a complex pipeline
    pipeline = (
        Pipeline()
        .facts_from([
            ("sensor-reading", ["temp-1"], 0.75),
            ("sensor-reading", ["temp-2"], 0.82),
            ("sensor-reading", ["temp-3"], 0.45),
            ("sensor-reading", ["humidity-1"], 0.6),
        ])
        .transform(lambda kb: kb.rule(
            when=("sensor-reading", "?sensor"),
            then=("needs-attention", "?sensor", 0.8)
        ))
        .filter_facts(lambda f: f.degree > 0.5)  # Only keep high confidence facts
        .infer()
        .transform(lambda kb: print(f"Total facts after inference: {len(kb.all_facts())}"))
    )

    # Execute the pipeline
    result_kb = pipeline.run()

    # Check what needs attention
    attention = result_kb.where("needs-attention")
    print(f"Sensors needing attention: {[f.args[0] for f in attention]}")


def example_6_advanced_querying():
    """Advanced query capabilities."""
    print("\n" + "=" * 60)
    print("Example 6: Advanced Querying")
    print("=" * 60)

    kb = FluentKB()

    # Add animal facts
    animals = [
        ("species", ["rex"], "dog", 1.0),
        ("species", ["fluffy"], "cat", 1.0),
        ("species", ["tweety"], "bird", 0.95),
        ("size", ["rex"], "large", 0.8),
        ("size", ["fluffy"], "small", 0.9),
        ("size", ["tweety"], "tiny", 1.0),
        ("friendly", ["rex"], 0.9),
        ("friendly", ["fluffy"], 0.6),
        ("friendly", ["tweety"], 0.8),
    ]

    for fact in animals:
        if len(fact) == 3:
            kb.fact(fact[0], fact[1], fact[2])
        else:
            kb.fact(fact[0], fact[1], fact[3])

    # Complex queries with chaining
    result = (
        kb.where("friendly")
        .having_degree('>', 0.7)
        .map(lambda f: {
            "pet": f.args[0],
            "friendliness": f.degree,
            "species": kb.query("species", [f.args[0]]).first.args[1]
            if kb.query("species", [f.args[0]]) else "unknown"
        })
    )

    print("Friendly pets:")
    for pet in result:
        print(f"  {pet['pet']} ({pet['species']}): {pet['friendliness']:.0%} friendly")

    # Export results
    json_data = kb.where("species").to_json()
    print(f"\nSpecies data (JSON): {json_data[:100]}...")


def example_7_rule_composition():
    """Composing complex rules."""
    print("\n" + "=" * 60)
    print("Example 7: Rule Composition")
    print("=" * 60)

    with FuzzySession() as kb:
        # Add weather data
        kb.facts(
            ("temperature", ["seattle"], 0.4),  # Cool
            ("precipitation", ["seattle"], 0.8),  # Rainy
            ("temperature", ["phoenix"], 0.95),  # Hot
            ("precipitation", ["phoenix"], 0.1),  # Dry
            ("temperature", ["miami"], 0.8),  # Warm
            ("precipitation", ["miami"], 0.6),  # Humid
        )

        # Compose rules for weather patterns
        kb.rule(
            when=[("temperature", "?city"), ("precipitation", "?city")],
            then=lambda facts: [
                ("weather-type", facts["?city"], "tropical")
                if facts[0].degree > 0.7 and facts[1].degree > 0.5
                else ("weather-type", facts["?city"], "desert")
                if facts[0].degree > 0.8 and facts[1].degree < 0.3
                else ("weather-type", facts["?city"], "temperate")
            ]
        )

        # More specific rules
        kb.rule(
            when=("precipitation", "?city"),
            then=("needs-umbrella", "?city", lambda d: d * 0.9)
        ).rule(
            when=("temperature", "?city"),
            then=("needs-sunscreen", "?city", lambda d: d * 0.85 if d > 0.7 else 0)
        )

        kb.infer()

        # Query recommendations
        for city in ["seattle", "phoenix", "miami"]:
            weather = kb.query("weather-type", [city])
            umbrella = kb.query("needs-umbrella", [city])
            sunscreen = kb.query("needs-sunscreen", [city])

            print(f"\n{city.title()}:")
            if weather:
                print(f"  Weather: {weather.first.args[1]}")
            if umbrella and umbrella.first.degree > 0.5:
                print(f"  Bring umbrella ({umbrella.first.degree:.0%} chance)")
            if sunscreen and sunscreen.first.degree > 0.5:
                print(f"  Wear sunscreen ({sunscreen.first.degree:.0%} needed)")


def example_8_streaming():
    """Stream processing for real-time inference."""
    print("\n" + "=" * 60)
    print("Example 8: Stream Processing")
    print("=" * 60)

    # Simulate streaming sensor data
    def sensor_stream():
        """Generate stream of sensor readings."""
        import random
        import time

        sensors = ["temp-1", "temp-2", "pressure-1", "humidity-1"]
        for i in range(10):
            sensor = random.choice(sensors)
            value = random.random()
            yield ("sensor-reading", [sensor, f"t{i}"], value)
            time.sleep(0.1)  # Simulate real-time

    # Process stream with pipeline
    pipeline = Pipeline()
    pipeline.rules_from([
        {
            "name": "high-reading-alert",
            "when": ("sensor-reading", "?sensor", "?time"),
            "then": ("alert", "?sensor", 0.9),
            "condition": lambda f: f.degree > 0.8
        }
    ])

    print("Processing sensor stream...")
    alerts = []

    # Process each sensor reading
    for fact_tuple in sensor_stream():
        kb = fuzzy(fact_tuple)
        kb.rule(
            when=("sensor-reading", "?s", "?t"),
            then=("processed", "?s", 1.0)
        )

        if fact_tuple[2] > 0.8:  # High reading
            kb.fact("alert", fact_tuple[1][:2], 0.95)
            alerts.append(fact_tuple[1][0])

        kb.infer()
        print(f"  Processed: {fact_tuple[1][0]} = {fact_tuple[2]:.2f}")

    if alerts:
        print(f"\nAlerts triggered for: {alerts}")


def example_9_attribute_access():
    """Natural attribute access patterns."""
    print("\n" + "=" * 60)
    print("Example 9: Natural Attribute Access")
    print("=" * 60)

    kb = FluentKB()

    # Use attribute access for predicates (underscores become hyphens)
    kb.facts(
        ("is_person", ["alice"], 1.0),
        ("is_person", ["bob"], 1.0),
        ("has_skill", ["alice", "python"], 0.9),
        ("has_skill", ["alice", "javascript"], 0.7),
        ("has_skill", ["bob", "java"], 0.85),
        ("has_skill", ["bob", "python"], 0.6),
    )

    # Natural pattern matching with attribute access
    # kb.is_person["?x"] creates a pattern for is-person(?x)
    person_pattern = kb.is_person["?x"]
    python_pattern = kb.has_skill["?x", "python"] >= 0.8

    kb.rule(
        when=[person_pattern, python_pattern],
        then=("python_expert", "?x", 0.95),
        name="identify-python-experts"
    )

    kb.infer()

    experts = kb.where("python_expert")
    if experts:
        print(f"Python experts: {[f.args[0] for f in experts]}")

    # Query with natural syntax
    skills = kb.where("has_skill").with_args("alice", "python")
    if skills:
        print(f"Alice's Python skill: {skills.first.degree:.0%}")


def main():
    """Run all examples."""
    print("=" * 60)
    print("FuzzyInfer v2.0 - Beautiful Fluent API Examples")
    print("=" * 60)

    examples = [
        example_1_beautiful_chaining,
        example_2_session_context_manager,
        example_3_operator_overloading,
        example_4_functional_style,
        example_5_pipeline_builder,
        example_6_advanced_querying,
        example_7_rule_composition,
        example_8_streaming,
        example_9_attribute_access,
    ]

    for example in examples:
        try:
            example()
        except Exception as e:
            print(f"Error in {example.__name__}: {e}")

    print("\n" + "=" * 60)
    print("All examples completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()
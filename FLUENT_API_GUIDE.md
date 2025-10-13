# FuzzyInfer v2.0 - Fluent API Guide

A beautiful, Pythonic API for fuzzy inference that feels like working with modern Python libraries like pandas, requests, or SQLAlchemy.

## Quick Start

```python
from fuzzy_infer.fluent import FluentKB, FuzzySession, fuzzy, when, then

# Beautiful inference pipeline
with FuzzySession() as session:
    session.facts(
        ("is-bird", ["robin"], 0.9),
        ("is-bird", ["eagle"], 1.0)
    ).rule(
        when=("is-bird", "?x"),
        then=("can-fly", "?x", 0.95)
    ).infer()

    flying = session.query("can-fly")
    print(f"Found {len(flying)} flying creatures")
```

## Core Concepts

### 1. **FluentKB** - The Knowledge Base

The central class providing a chainable interface for all operations:

```python
kb = (
    FluentKB()
    .fact("is-mammal", ["dog"])
    .fact("is-mammal", ["cat"])
    .rule(
        when=("is-mammal", "?x"),
        then=("warm-blooded", "?x", 0.99)
    )
    .infer()
)

# Query results
warm_blooded = kb.where("warm-blooded")
```

### 2. **FuzzySession** - Context Manager

Automatic inference and resource management:

```python
with FuzzySession() as session:
    session.facts(
        ("temperature", ["room-1"], 0.8),
        ("humidity", ["room-1"], 0.6)
    ).rule(
        when=("temperature", "?room"),
        then=("needs-cooling", "?room", 0.9)
    )
    # Inference runs automatically at context exit
```

### 3. **Pipeline** - Complex Workflows

Build sophisticated inference pipelines:

```python
pipeline = (
    Pipeline()
    .facts_from("sensors.jsonl")
    .transform(lambda kb: kb.add_rules(rules))
    .filter_facts(lambda f: f.degree > 0.5)
    .infer()
    .transform(lambda kb: kb.save("results.jsonl"))
)

result = pipeline.run()
```

## Method Chaining

Everything returns `self` for beautiful chaining:

```python
results = (
    FluentKB()
    .fact("is-bird", ["sparrow"], 0.9)
    .fact("has-wings", ["sparrow"], 1.0)
    .fact("is-small", ["sparrow"], 0.95)
    .rule(
        when=("is-bird", "?x"),
        then=("can-fly", "?x", 0.9)
    )
    .rule(
        when=("is-small", "?x"),
        then=("needs-little-food", "?x", 0.85)
    )
    .infer()
    .where("can-fly")
    .having_degree('>', 0.8)
)
```

## Pattern Matching

### Subscript Notation

Use natural Python syntax for patterns:

```python
kb = FluentKB()

# Pattern matching with subscript
temp_pattern = kb["temperature"]["?room"]  # Matches temperature(?room)
high_temp = kb["temperature"]["?room"] >= 0.7  # With degree constraint

# Create rules with patterns
kb.rule(
    when=high_temp,
    then=("ac-on", "?room", 0.95)
)
```

### Attribute Access

Even more natural with attribute access:

```python
# Underscores become hyphens
kb.is_mammal["?x"]  # Matches is-mammal(?x)
kb.has_skill["?person", "python"]  # Matches has-skill(?person, python)
```

## Query DSL

Powerful, chainable query operations:

```python
# Basic query
results = kb.query("is-animal")

# Chained filtering
dogs = (
    kb.where("species")
    .with_args("dog")
    .having_degree('>', 0.8)
    .map(lambda f: f.args[0])
)

# Advanced operations
high_confidence = results.having_degree('>=', 0.9)
first_result = results.first
max_degree = results.max_degree
as_json = results.to_json()
```

## Operator Overloading

Natural syntax with operators:

```python
# Degree comparisons
pattern = kb["temperature"]["?x"] > 0.8
pattern = kb["humidity"]["?x"] <= 0.5

# Rule creation with >>
rule = kb["is-bird"]["?x"] >> ("can-fly", "?x", 0.9)

# Logical operations
cold = kb["temperature"]["?x"] < 0.3
dry = kb["humidity"]["?x"] < 0.4
desert = cold & dry  # AND operation
tropical = ~desert  # NOT operation
```

## Helper Functions

### Quick KB Creation

```python
# Create KB with facts in one line
kb = fuzzy(
    ("is-cat", ["fluffy"], 1.0),
    ("has-fur", ["fluffy"], 0.95),
    ("likes-fish", ["fluffy"], 0.8)
)
```

### Pattern Helpers

```python
# Create patterns for rules
condition = when("is-mammal", "?x")
action = then("warm-blooded", "?x", 0.99)

kb.rule(when=condition, then=action)
```

## Functional Programming

### Lambda Rules

```python
kb.rule(
    when=("age", "?person"),
    then=lambda facts: [
        ("life-stage", facts["?person"], "young", 1.0 - facts.degree),
        ("life-stage", facts["?person"], "old", facts.degree)
    ]
)
```

### Map and Filter

```python
# Functional operations on results
names = kb.where("person").map(lambda f: f.args[0])
seniors = kb.where("age").where(lambda f: f.degree > 0.7)
```

## Real-World Examples

### IoT Sensor Management

```python
with FuzzySession() as kb:
    # Add sensor readings
    kb.facts(
        ("sensor", ["temp-1"], 0.75),
        ("sensor", ["humidity-1"], 0.60),
        ("sensor", ["pressure-1"], 0.45)
    )

    # Rules for alerts
    kb.rule(
        when=kb["sensor"]["?s"] > 0.7,
        then=("alert", "?s", 0.9),
        name="high-reading-alert"
    ).rule(
        when=kb["sensor"]["?s"] < 0.3,
        then=("maintenance", "?s", 0.8),
        name="low-reading-check"
    )

    alerts = kb.infer().where("alert")
    for alert in alerts:
        print(f"Alert: {alert.args[0]} at {alert.degree:.0%}")
```

### Animal Classification

```python
kb = (
    FluentKB()
    .facts(
        ("has-fur", ["rex"], 1.0),
        ("barks", ["rex"], 0.95),
        ("has-wings", ["tweety"], 1.0),
        ("tweets", ["tweety"], 0.9)
    )
    .rule(
        when=[("has-fur", "?x"), ("barks", "?x")],
        then=("is-dog", "?x", 0.95)
    )
    .rule(
        when=[("has-wings", "?x"), ("tweets", "?x")],
        then=("is-bird", "?x", 0.9)
    )
    .infer()
)

# Check classifications
for animal in ["rex", "tweety"]:
    dog = kb.query("is-dog", [animal])
    bird = kb.query("is-bird", [animal])

    if dog:
        print(f"{animal} is a dog ({dog.first.degree:.0%})")
    elif bird:
        print(f"{animal} is a bird ({bird.first.degree:.0%})")
```

### Weather Prediction

```python
pipeline = (
    Pipeline()
    .facts_from([
        ("temperature", ["seattle"], 0.4),
        ("precipitation", ["seattle"], 0.8),
        ("temperature", ["phoenix"], 0.95),
        ("precipitation", ["phoenix"], 0.1)
    ])
    .transform(lambda kb: kb.rule(
        when=[("temperature", "?city"), ("precipitation", "?city")],
        then=lambda t, p: (
            ("weather", "?city", "rainy", 0.9) if p > 0.7 else
            ("weather", "?city", "sunny", 0.95) if p < 0.3 else
            ("weather", "?city", "cloudy", 0.7)
        )
    ))
    .infer()
)

weather = pipeline.run().where("weather")
```

## Stream Processing

Process continuous streams of facts:

```python
def sensor_stream():
    """Generate sensor data."""
    import random
    while True:
        yield ("sensor", [f"s{random.randint(1,10)}"], random.random())

# Process stream
with stream_session() as kb:
    for fact in sensor_stream():
        kb.fact(*fact)

        if fact[2] > 0.9:  # High reading
            kb.fact("alert", fact[1], 0.95)

        kb.infer(max_iterations=1)

        alerts = kb.where("alert")
        if alerts:
            print(f"Alert: {alerts.first}")
```

## Best Practices

### 1. Use Context Managers for Sessions

```python
with FuzzySession() as kb:
    # Your inference logic here
    pass  # Auto-cleanup and inference
```

### 2. Chain Methods for Readability

```python
# Good - clear flow
results = (
    kb.facts(data)
    .rules(rules)
    .infer()
    .where("target")
)

# Avoid - harder to follow
kb.facts(data)
kb.rules(rules)
kb.infer()
results = kb.where("target")
```

### 3. Use Helper Functions

```python
# Good - clear intent
kb.rule(
    when=when("is-bird", "?x"),
    then=then("can-fly", "?x", 0.9)
)

# Also good - but more verbose
kb.rule(
    when=("is-bird", "?x"),
    then=("can-fly", "?x", 0.9)
)
```

### 4. Leverage Query Chaining

```python
# Powerful filtering
experts = (
    kb.where("has-skill")
    .with_args("python")
    .having_degree('>', 0.8)
    .map(lambda f: {"name": f.args[0], "level": f.degree})
)
```

## Integration with Existing Code

The fluent API wraps the core `FuzzyInfer` engine:

```python
# Access underlying engine if needed
kb = FluentKB()
engine = kb.engine  # Direct access to FuzzyInfer

# Mix fluent and traditional APIs
kb.fact("is-mammal", ["dog"])
engine.add_fact(Fact("has-fur", ["dog"], 0.95))
kb.infer()
```

## Export and Serialization

```python
# Save to JSONL
kb.save("knowledge.jsonl")

# Load from JSONL
kb = FluentKB().load("knowledge.jsonl")

# Export query results
results = kb.where("species").to_json()
print(results)  # JSON string

# Convert to dict
facts_dict = kb.where("animal").to_dict()
```

## Performance Tips

1. **Use pipelines for complex workflows** - They optimize execution order
2. **Filter early** - Use degree constraints in patterns
3. **Batch operations** - Add multiple facts/rules at once
4. **Stream processing** - For real-time data, use streaming mode

## Conclusion

The FuzzyInfer v2.0 fluent API brings modern, Pythonic design to fuzzy inference. It's designed to be:

- **Intuitive** - Natural Python syntax
- **Chainable** - Everything flows
- **Powerful** - Full inference capabilities
- **Beautiful** - Code that's a joy to write and read

Start with simple examples and gradually explore advanced features. The API grows with your needs, from simple fact-rule pairs to complex streaming pipelines.

Happy inferring!
# Fluent API

::: fuzzy_infer.fluent
    options:
      show_root_heading: true
      show_source: true
      heading_level: 2

## Overview

The `fuzzy_infer.fluent` module provides a modern, Pythonic interface for fuzzy inference with method chaining, operator overloading, and functional programming patterns.

## Quick Reference

```python
from fuzzy_infer.fluent import FluentKB, FuzzySession, fuzzy, when, then

# Beautiful chaining
results = (
    FluentKB()
    .fact("is-bird", ["robin"], 0.9)
    .rule(when=("is-bird", "?x"), then=("can-fly", "?x", 0.85))
    .infer()
    .where("can-fly")
)

# Context manager
with FuzzySession() as session:
    session.facts(("is-bird", ["robin"], 0.9))
    session.rule(when=("is-bird", "?x"), then=("can-fly", "?x"))
    results = session.query("can-fly")

# Quick creation
kb = fuzzy(
    ("is-bird", ["robin"], 0.9),
    ("is-bird", ["eagle"], 1.0)
)
```

## Core Classes

### FluentKB

::: fuzzy_infer.fluent.FluentKB
    options:
      show_root_heading: false
      members:
        - __init__
        - fact
        - facts
        - rule
        - rules
        - infer
        - query
        - where
        - clear
        - save
        - load

#### Examples

```python
from fuzzy_infer.fluent import FluentKB

# Method chaining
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
for fact in warm_blooded:
    print(f"{fact.args[0]} is warm-blooded ({fact.degree:.0%})")

# Pattern matching with subscript
kb = FluentKB()
kb.fact("temperature", ["room-1"], 0.8)
temp_pattern = kb["temperature"]["?room"] >= 0.7
kb.rule(when=temp_pattern, then=("ac-on", "?room", 0.95))

# Save/load
kb.save("knowledge.jsonl")
loaded_kb = FluentKB().load("knowledge.jsonl")
```

### FuzzySession

::: fuzzy_infer.fluent.FuzzySession
    options:
      show_root_heading: false
      members:
        - __init__
        - __enter__
        - __exit__
        - fact
        - facts
        - rule
        - rules
        - infer
        - query
        - where

#### Examples

```python
from fuzzy_infer.fluent import FuzzySession

# Auto-inference on context exit
with FuzzySession() as session:
    session.facts(
        ("is-bird", ["robin"], 0.9),
        ("is-bird", ["eagle"], 1.0)
    )
    session.rule(
        when=("is-bird", "?x"),
        then=("can-fly", "?x", 0.95)
    )
    # Inference runs automatically here
    flying = session.query("can-fly")

# Manual inference control
with FuzzySession(auto_infer=False) as session:
    session.fact("is-bird", ["robin"], 0.9)
    session.infer()  # Explicit
    results = session.query("can-fly")
```

### FluentQueryResult

::: fuzzy_infer.fluent.FluentQueryResult
    options:
      show_root_heading: false
      members:
        - where
        - having_degree
        - with_args
        - map
        - to_dict
        - to_json
        - first
        - degrees
        - max_degree
        - min_degree

#### Examples

```python
# Query with chaining
results = (
    kb.where("species")
    .with_args("dog")
    .having_degree('>', 0.8)
)

# Functional operations
names = kb.where("person").map(lambda f: f.args[0])

# Degree filtering
high_conf = kb.query("is-mammal").having_degree('>=', 0.9)

# Get first result
first = kb.query("can-fly", ["tweety"]).first
if first:
    print(f"Confidence: {first.degree}")

# Get statistics
results = kb.where("temperature")
print(f"Max degree: {results.max_degree}")
print(f"Min degree: {results.min_degree}")
print(f"All degrees: {results.degrees}")

# Convert to JSON
json_str = results.to_json()
dict_list = results.to_dict()
```

### Pipeline

::: fuzzy_infer.fluent.Pipeline
    options:
      show_root_heading: false
      members:
        - facts_from
        - rules_from
        - transform
        - filter_facts
        - infer
        - run

#### Examples

```python
from fuzzy_infer.fluent import Pipeline

# Complex workflow
pipeline = (
    Pipeline()
    .facts_from("sensors.jsonl")
    .rules_from("rules.jsonl")
    .transform(lambda kb: kb.fact("extra", ["data"], 0.5))
    .filter_facts(lambda f: f.degree > 0.6)
    .infer()
)

result_kb = pipeline.run()

# Multi-stage processing
pipeline = (
    Pipeline()
    .facts_from([
        ("temperature", ["room-1"], 0.8),
        ("humidity", ["room-1"], 0.6)
    ])
    .transform(lambda kb: kb.rule(
        when=("temperature", "?r"),
        then=("hot", "?r", 0.9)
    ))
    .infer()
)
```

## Helper Functions

### fuzzy()

::: fuzzy_infer.fluent.fuzzy
    options:
      show_root_heading: false

```python
from fuzzy_infer.fluent import fuzzy

# Quick KB creation
kb = fuzzy(
    ("is-cat", ["fluffy"], 1.0),
    ("has-fur", ["fluffy"], 0.95),
    ("likes-fish", ["fluffy"], 0.8)
)

# Returns FluentKB ready for chaining
results = fuzzy(
    ("is-bird", ["robin"], 0.9)
).rule(
    when=("is-bird", "?x"),
    then=("can-fly", "?x", 0.85)
).infer().where("can-fly")
```

### when() and then()

::: fuzzy_infer.fluent.when
    options:
      show_root_heading: false

::: fuzzy_infer.fluent.then
    options:
      show_root_heading: false

```python
from fuzzy_infer.fluent import when, then

# Create pattern helpers
condition = when("is-mammal", "?x")
action = then("warm-blooded", "?x", 0.99)

kb.rule(when=condition, then=action)

# Multiple conditions
kb.rule(
    when=[
        when("is-bird", "?x"),
        when("has-wings", "?x")
    ],
    then=then("can-fly", "?x", 0.9)
)
```

### stream_session()

::: fuzzy_infer.fluent.stream_session
    options:
      show_root_heading: false

```python
from fuzzy_infer.fluent import stream_session

# Streaming inference
def sensor_stream():
    import random
    while True:
        yield ("sensor", [f"s{random.randint(1,10)}"], random.random())

with stream_session() as kb:
    for fact in sensor_stream():
        kb.fact(*fact)
        if fact[2] > 0.9:
            kb.fact("alert", fact[1], 0.95)
        kb.infer(max_iterations=1)
        alerts = kb.where("alert")
        if alerts:
            print(f"Alert: {alerts.first}")
```

## Operator Overloading

### Subscript Access

```python
# Pattern creation
kb = FluentKB()
pattern = kb["temperature"]["?room"]  # Matches temperature(?room)

# With arguments
pattern = kb["has-skill"]["?person", "python"]

# Attribute access (underscores → hyphens)
pattern = kb.is_mammal["?x"]  # Matches is-mammal(?x)
```

### Comparison Operators

```python
# Degree constraints
high_temp = kb["temperature"]["?x"] > 0.8
low_temp = kb["temperature"]["?x"] <= 0.3
exact = kb["confidence"]["?x"] == 0.95

# Use in rules
kb.rule(when=high_temp, then=("ac-on", "?x", 0.95))
```

### Rule Creation with >>

```python
# Natural rule syntax
rule = kb["is-bird"]["?x"] >> ("can-fly", "?x", 0.9)

# Equivalent to:
kb.rule(
    when=("is-bird", "?x"),
    then=("can-fly", "?x", 0.9)
)
```

### Logical Operators

```python
# AND conditions
cold = kb["temperature"]["?x"] < 0.3
dry = kb["humidity"]["?x"] < 0.4
desert = cold & dry

# NOT operation
not_hot = ~kb["temperature"]["?x"]
```

## Complete Examples

### Animal Classification

```python
from fuzzy_infer.fluent import FluentKB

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
    dog = kb.query("is-dog", [animal]).first
    bird = kb.query("is-bird", [animal]).first

    if dog:
        print(f"{animal} is a dog ({dog.degree:.0%})")
    elif bird:
        print(f"{animal} is a bird ({bird.degree:.0%})")
```

### IoT Sensor Management

```python
from fuzzy_infer.fluent import FuzzySession

with FuzzySession() as kb:
    kb.facts(
        ("sensor", ["temp-1"], 0.75),
        ("sensor", ["humidity-1"], 0.60),
        ("sensor", ["pressure-1"], 0.45)
    )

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

### Functional Style

```python
from fuzzy_infer.fluent import fuzzy

kb = fuzzy(
    ("age", ["alice"], 0.3),    # Young
    ("age", ["bob"], 0.7),      # Middle-aged
    ("age", ["charlie"], 0.95)  # Elderly
)

kb.rule(
    when=("age", "?person"),
    then=lambda facts: [
        ("life-stage", facts["?person"], "young", 1.0 - facts.degree),
        ("life-stage", facts["?person"], "old", facts.degree)
    ]
)

kb.infer()

young_people = (
    kb.query("life-stage")
    .where(lambda f: f.args[1] == "young" and f.degree > 0.5)
    .map(lambda f: f.args[0])
)

print(f"Young people: {young_people}")
```

## Best Practices

### 1. Use Context Managers

```python
# Good - automatic cleanup
with FuzzySession() as kb:
    kb.facts(data)
    results = kb.query("target")

# Avoid - manual management
kb = FluentKB()
kb.facts(data)
# ... might forget to clean up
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

# Also good but more verbose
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

## Type Hints

```python
from fuzzy_infer.fluent import FluentKB, FluentQueryResult, FuzzySession
from typing import List

def process_kb(kb: FluentKB) -> FluentQueryResult:
    return kb.infer().where("result")

def with_session() -> List[Fact]:
    with FuzzySession() as session:
        session.fact("test", ["data"])
        return session.query("test").facts
```

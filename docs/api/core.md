# Core Module API

::: fuzzy_infer.core
    options:
      show_root_heading: true
      show_source: true
      heading_level: 2
      members:
        - FuzzyInfer
        - InferenceResult

## Overview

The `fuzzy_infer.core` module contains the main inference engine implementing forward-chaining fuzzy logic reasoning.

## Quick Reference

```python
from fuzzy_infer import FuzzyInfer, Fact, Rule

# Create engine
inf = FuzzyInfer(max_iterations=100)

# Add facts
inf.add_fact(Fact("is-bird", ["tweety"], 0.9))
inf.add_facts([
    Fact("has-wings", ["tweety"], 1.0),
    Fact("can-fly", ["eagle"], 0.95)
])

# Add rules
inf.add_rule(bird_rule)
inf.add_rules([rule1, rule2, rule3])

# Run inference
result = inf.run()

# Query results
facts = inf.query("can-fly")
tweety = inf.query("can-fly", ["tweety"])

# Context manager
with FuzzyInfer.session() as inf:
    inf.add_facts(facts)
    inf.run()
```

## Class Methods

### FuzzyInfer

::: fuzzy_infer.core.FuzzyInfer
    options:
      show_root_heading: false
      members:
        - __init__
        - session
        - add_fact
        - add_facts
        - add_rule
        - add_rules
        - query
        - run
        - clear
        - get_all_facts
        - get_all_rules

## InferenceResult

::: fuzzy_infer.core.InferenceResult
    options:
      show_root_heading: false

## Examples

### Basic Usage

```python
from fuzzy_infer import FuzzyInfer, Fact, Rule

inf = FuzzyInfer()

# Add facts
inf.add_fact(Fact("is-mammal", ["dog"], 0.95))
inf.add_fact(Fact("has-fur", ["dog"], 1.0))

# Add rule
inf.add_rule(Rule(
    name="mammals-warm-blooded",
    conditions=[{"pred": "is-mammal", "args": ["?x"]}],
    actions=[{"action": "add", "fact": {"pred": "warm-blooded", "args": ["?x"], "deg": 0.99}}]
))

# Run and query
inf.run()
print(inf.query("warm-blooded", ["dog"]))
```

### With Context Manager

```python
with FuzzyInfer.session(max_iterations=50) as inf:
    inf.add_facts([
        Fact("is-bird", ["robin"], 0.9),
        Fact("has-wings", ["robin"], 1.0)
    ])
    inf.add_rule(birds_fly_rule)
    result = inf.run()
    print(f"Completed in {result.iteration} iterations")
```

### Fluent API

```python
results = (
    FuzzyInfer()
    .add_fact(Fact("is-bird", ["eagle"], 1.0))
    .add_rule(bird_rule)
    .run()
    .query("can-fly")
)
```

# Models API

::: fuzzy_infer.models
    options:
      show_root_heading: true
      show_source: true
      heading_level: 2

## Overview

The `fuzzy_infer.models` module provides data classes for representing facts, rules, conditions, and actions in the fuzzy inference system.

## Classes

### Fact

::: fuzzy_infer.models.Fact
    options:
      show_root_heading: false
      members: true

#### Examples

```python
from fuzzy_infer import Fact

# Create facts
fact1 = Fact("is-bird", ["tweety"], 0.9)
fact2 = Fact("temperature", ["room-1", "hot"], 0.75)
fact3 = Fact("is-tall", ["john"])  # degree defaults to 1.0

# Convert to/from dict
fact_dict = fact1.to_dict()
# {'pred': 'is-bird', 'args': ['tweety'], 'deg': 0.9}

new_fact = Fact.from_dict(fact_dict)

# Pattern matching
pattern = Fact("is-bird", ["?x"], 1.0)
matches, bindings = fact1.matches_pattern(pattern)
# matches=True, bindings={'?x': 'tweety'}
```

### Rule

::: fuzzy_infer.models.Rule
    options:
      show_root_heading: false
      members: true

#### Examples

```python
from fuzzy_infer import Rule

# Simple rule
rule = Rule(
    name="birds-fly",
    conditions=[
        {"pred": "is-bird", "args": ["?x"]}
    ],
    actions=[
        {"action": "add", "fact": {"pred": "can-fly", "args": ["?x"], "deg": 0.9}}
    ]
)

# Rule with degree constraints
rule = Rule(
    name="confident-classification",
    conditions=[
        {"pred": "is-mammal", "args": ["?x"], "deg": "?d", "deg-pred": [">", "?d", 0.7]}
    ],
    actions=[
        {"action": "add", "fact": {"pred": "warm-blooded", "args": ["?x"], "deg": "?d"}}
    ]
)

# Rule with priority
rule = Rule(
    name="exception-rule",
    priority=100,
    conditions=[{"pred": "is-penguin", "args": ["?x"]}],
    actions=[{"action": "add", "fact": {"pred": "can-fly", "args": ["?x"], "deg": 0.1}}]
)

# Convert to/from dict
rule_dict = rule.to_dict()
new_rule = Rule.from_dict(rule_dict)
```

### Condition

::: fuzzy_infer.models.Condition
    options:
      show_root_heading: false
      members: true

#### Examples

```python
from fuzzy_infer.models import Condition

# Simple condition
cond = Condition(
    predicate="is-bird",
    args=["?x"]
)

# Condition with degree variable
cond = Condition(
    predicate="is-mammal",
    args=["?x"],
    degree_var="?d"
)

# Condition with degree constraint
cond = Condition(
    predicate="confidence",
    args=["?x"],
    degree_var="?d",
    degree_constraint=[">", "?d", 0.8]
)

# Negated condition
cond = Condition(
    predicate="is-cold",
    args=["?room"],
    negated=True
)

# Convert to dict
cond_dict = cond.to_dict()
```

### Action

::: fuzzy_infer.models.Action
    options:
      show_root_heading: false
      members: true

#### Examples

```python
from fuzzy_infer.models import Action

# Add action
action = Action(
    action="add",
    fact={"pred": "can-fly", "args": ["?x"], "deg": 0.9}
)

# Add with computed degree
action = Action(
    action="add",
    fact={"pred": "result", "args": ["?x"], "deg": ["*", "?d", 0.85]}
)

# Modify action
action = Action(
    action="modify",
    fact={"pred": "confidence", "args": ["?x"], "deg": ["*", "?d", 1.1]}
)

# Retract action
action = Action(
    action="retract",
    predicate="temporary",
    args=["?x"]
)

# Convert to dict
action_dict = action.to_dict()
new_action = Action.from_dict(action_dict)
```

### RuleBuilder

::: fuzzy_infer.models.RuleBuilder
    options:
      show_root_heading: false
      members: true

#### Examples

```python
from fuzzy_infer.models import RuleBuilder

# Fluent rule construction
rule = (
    RuleBuilder("carnivore-rule")
    .when("eats-meat", ["?x"])
    .when("has-teeth", ["?x"], min_degree=0.5)
    .then_add("is-carnivore", ["?x"], degree=0.9)
    .with_priority(10)
    .build()
)

# Multiple conditions
rule = (
    RuleBuilder("flying-bird")
    .when("is-bird", ["?x"], degree_var="?d1")
    .when("has-wings", ["?x"], degree_var="?d2")
    .then_add("can-fly", ["?x"], degree=["*", ["min", "?d1", "?d2"], 0.9])
    .build()
)

# Multiple actions
rule = (
    RuleBuilder("complex-inference")
    .when("input", ["?x"])
    .then_add("output1", ["?x"], degree=0.8)
    .then_add("output2", ["?x"], degree=0.9)
    .then_modify("confidence", ["?x"], degree=["*", "?d", 1.2])
    .build()
)
```

## Type Hints

```python
from typing import Dict, List, Any, Optional
from fuzzy_infer.models import Fact, Rule, Condition, Action

# Fact type hints
def process_fact(fact: Fact) -> None: ...

# Rule type hints
def add_rules(rules: List[Rule]) -> None: ...

# Condition type hints
def check_condition(cond: Condition, bindings: Dict[str, Any]) -> bool: ...

# Action type hints
def execute_action(action: Action, bindings: Dict[str, Any]) -> Optional[Fact]: ...
```

## JSON Serialization

All models support JSON serialization:

```python
import json
from fuzzy_infer import Fact, Rule

# Fact
fact = Fact("is-bird", ["tweety"], 0.9)
json_str = json.dumps(fact.to_dict())
# '{"pred": "is-bird", "args": ["tweety"], "deg": 0.9}'

loaded_fact = Fact.from_dict(json.loads(json_str))

# Rule
rule = Rule(
    name="test-rule",
    conditions=[{"pred": "is-bird", "args": ["?x"]}],
    actions=[{"action": "add", "fact": {"pred": "can-fly", "args": ["?x"]}}]
)
json_str = json.dumps(rule.to_dict())
loaded_rule = Rule.from_dict(json.loads(json_str))
```

# JSONL Module API

The `fuzzy_infer.jsonl` module provides JSONL (JSON Lines) serialization for facts and rules, enabling Unix-style streaming and composability.

## Module Reference

::: fuzzy_infer.jsonl
    options:
      show_root_heading: true
      show_source: true
      heading_level: 2
      members:
        - JSONLStream
        - KnowledgeBaseIO
        - FactItem
        - RuleItem

## Quick Start

```python
from fuzzy_infer.jsonl import JSONLStream, KnowledgeBaseIO
from fuzzy_infer import FuzzyInfer, Fact, Rule
import sys

# Save a knowledge base
kb = FuzzyInfer()
kb.add_fact(Fact("is-bird", ["robin"], 0.9))
KnowledgeBaseIO.save(kb, "kb.jsonl")

# Load a knowledge base
kb2 = KnowledgeBaseIO.load("kb.jsonl")

# Stream processing
stream = JSONLStream(sys.stdin)
for obj in stream.parse():
    if isinstance(obj, Fact):
        print(f"Fact: {obj}")
    elif isinstance(obj, Rule):
        print(f"Rule: {obj}")
```

## Classes

### JSONLStream

::: fuzzy_infer.jsonl.JSONLStream
    options:
      show_root_heading: false
      members: true
      heading_level: 3

### KnowledgeBaseIO

::: fuzzy_infer.jsonl.KnowledgeBaseIO
    options:
      show_root_heading: false
      members: true
      heading_level: 3

### FactItem

::: fuzzy_infer.jsonl.FactItem
    options:
      show_root_heading: false
      members: true
      heading_level: 3

### RuleItem

::: fuzzy_infer.jsonl.RuleItem
    options:
      show_root_heading: false
      members: true
      heading_level: 3

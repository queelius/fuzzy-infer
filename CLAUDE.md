# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

FuzzyInfer is a Unix-composable fuzzy logic inference engine with JSONL-based streaming. It implements forward-chaining production rules with fuzzy degrees of belief, designed for Unix pipelines (stdin/stdout, one-JSON-per-line).

## Commands

```bash
# Tests (coverage is enforced at 90%, reports auto-generated)
pytest                              # All tests with coverage
pytest tests/test_core.py           # Single test file
pytest tests/test_core.py::test_name  # Single test
pytest -xvs                        # Verbose, stop on first failure
pytest -m "not slow"               # Skip slow tests

# Code quality
black fuzzy_infer/ tests/ --line-length 100
ruff check fuzzy_infer/ tests/
mypy fuzzy_infer/

# Install
pip install -e ".[dev,cli]"        # Dev install with CLI deps
```

pytest is configured in `pyproject.toml` with `--cov=fuzzy_infer --cov-fail-under=90` by default. Coverage omits `cli.py` and `__init__.py`.

## Architecture

```
fuzzy_infer/
  core.py        # FuzzyInfer engine: forward chaining, fact storage, query, run
  models.py      # Dataclasses: Fact, Rule, Condition, Action, RuleBuilder
  fluent.py      # FluentKB, FuzzySession, Pipeline, PatternMatcher (chainable API)
  jsonl.py       # JSONL streaming I/O: JSONLStream, KnowledgeBaseIO, FactItem, RuleItem
  exceptions.py  # Exception hierarchy rooted at FuzzyInferError
  cli.py         # Click-based CLI: fact, infer, query, filter, diff, validate
tests/
  test_core.py, test_models.py, test_fluent_api.py, test_jsonl.py,
  test_integration.py, test_streaming_v2.py
```

### Data flow

Facts are stored in `FuzzyInfer.facts` as `Dict[Tuple[str, Tuple], Fact]` keyed by `(predicate, tuple(args))`. Duplicate facts use fuzzy-OR (keep max degree). Rules sorted by priority (descending) on insertion.

The inference loop (`core.py:run`) is brute-force forward chaining:
1. For each rule, `_satisfies_conditions` calls `_match_all_conditions` to find ALL matching variable bindings (not just first)
2. Each unique (rule, bindings) pair fires at most once (tracked via `_rule_history`)
3. Actions add/remove/modify facts
4. Loop until no new facts or max iterations exceeded

### Two API layers

**Core API** (`FuzzyInfer`): Direct engine with `add_fact`, `add_rule`, `run`, `query`, `ask`. Accepts both objects and dicts. Returns self for chaining.

**Fluent API** (`FluentKB`, `FuzzySession`): Wraps `FuzzyInfer` with method chaining, tuple-based fact/rule syntax, `PatternMatcher` with operator overloading (`>>` for rules, comparison ops for degree constraints), `Pipeline` for multi-step workflows. `FluentQueryResult` wraps query results with filtering/mapping.

### CLI design

Click-based, Unix-philosophy: each command does one thing, reads from stdin or `--kb` file, writes JSONL to stdout. Commands: `fact` (emit), `infer` (run engine), `query` (pattern match), `filter` (degree/predicate), `diff` (compare KBs), `validate` (check JSONL).

### Serialization

Pure JSONL. Facts: `{"type":"fact","pred":"...","args":[...],"deg":0.8}`. Rules: `{"type":"rule","name":"...","cond":[...],"actions":[...],"priority":50}`. The `_inferred` field marks derived facts.

### Key patterns

- Variables use `?x` notation in args; `?d` for degree binding
- Degree constraints: `[">" , "?d", 0.5]` — evaluated in `_evaluate_degree_constraint`
- Degree expressions in actions: `["*", 0.9, "?d"]` — evaluated in `_calculate_degree`, clamped to [0,1]
- `RuleBuilder` fluent builder: `.when().with_degree_greater_than().then_add().with_degree_multiplied_by().build()`
- Conditions support `negated`, `or_conditions`, `and_conditions` for logical composition
- `Fact.__eq__` compares predicate+args only (not degree); `__hash__` includes degree

### Gotcha: Fact equality vs hashing

`Fact.__eq__` ignores degree (two facts with same predicate+args are equal regardless of degree), but `__hash__` includes degree. This means sets of Facts can contain "duplicate" facts with different degrees.

# CLI Module API

::: fuzzy_infer.cli
    options:
      show_root_heading: true
      show_source: true
      heading_level: 2

## Overview

The `fuzzy_infer.cli` module provides command-line interface functionality for fuzzy inference operations.

## Commands

### run

Execute fuzzy inference on JSONL input.

```bash
fuzzy-infer run [OPTIONS] [RULES_FILE] [FACTS_FILE]
```

**Arguments:**
- `RULES_FILE`: Path to JSONL file containing rules (optional)
- `FACTS_FILE`: Path to JSONL file containing facts (optional, defaults to stdin)

**Options:**
- `--max-iterations N`: Maximum inference iterations (default: 100)
- `--output, -o FILE`: Write output to file instead of stdout
- `--format FORMAT`: Output format: jsonl (default), json
- `--verbose, -v`: Enable verbose logging
- `--help`: Show help message

**Examples:**

```bash
# Run from stdin
cat facts.jsonl | fuzzy-infer run rules.jsonl

# Run with both files
fuzzy-infer run rules.jsonl facts.jsonl

# Increase iteration limit
fuzzy-infer run --max-iterations 200 rules.jsonl facts.jsonl

# Save output to file
fuzzy-infer run rules.jsonl facts.jsonl -o results.jsonl
```

### query

Query facts matching a predicate.

```bash
fuzzy-infer query [OPTIONS] PREDICATE [ARGS...]
```

**Arguments:**
- `PREDICATE`: Predicate name to query
- `ARGS`: Optional argument values to match

**Options:**
- `--min-degree N`: Minimum degree threshold (0.0 to 1.0)
- `--max-degree N`: Maximum degree threshold (0.0 to 1.0)
- `--format FORMAT`: Output format: jsonl (default), json, text
- `--limit N`: Limit number of results
- `--help`: Show help message

**Examples:**

```bash
# Query all mammals
fuzzy-infer query "is-mammal" < knowledge.jsonl

# Query specific animal
fuzzy-infer query "is-mammal" "dog" < knowledge.jsonl

# Filter by degree
fuzzy-infer query "is-bird" --min-degree 0.8 < facts.jsonl

# Limit results
fuzzy-infer query "species" --limit 10 < large_kb.jsonl

# JSON output
fuzzy-infer query "temperature" --format json < sensors.jsonl
```

### fact

Create a fact from command-line arguments.

```bash
fuzzy-infer fact [OPTIONS] PREDICATE ARGS... [DEGREE]
```

**Arguments:**
- `PREDICATE`: Predicate name
- `ARGS`: One or more argument values
- `DEGREE`: Degree value (optional, defaults to 1.0)

**Options:**
- `--format FORMAT`: Output format: jsonl (default), json
- `--help`: Show help message

**Examples:**

```bash
# Create fact with default degree
fuzzy-infer fact "is-bird" "robin"
# {"type":"fact","pred":"is-bird","args":["robin"],"deg":1.0}

# Create with specific degree
fuzzy-infer fact "is-bird" "robin" 0.9
# {"type":"fact","pred":"is-bird","args":["robin"],"deg":0.9}

# Multiple arguments
fuzzy-infer fact "temperature" "room-1" "hot" 0.75

# Pipe to inference
fuzzy-infer fact "is-bird" "robin" 0.9 | fuzzy-infer run rules.jsonl
```

### facts

List all facts from input.

```bash
fuzzy-infer facts [OPTIONS]
```

**Options:**
- `--predicate PRED`: Filter by predicate name
- `--format FORMAT`: Output format: jsonl (default), json, text
- `--sort-by FIELD`: Sort by field: predicate, degree
- `--help`: Show help message

**Examples:**

```bash
# List all facts
fuzzy-infer facts < knowledge.jsonl

# Filter by predicate
fuzzy-infer facts --predicate "is-mammal" < knowledge.jsonl

# JSON array output
fuzzy-infer facts --format json < knowledge.jsonl

# Sort by degree
fuzzy-infer facts --sort-by degree < knowledge.jsonl

# Text format
fuzzy-infer facts --format text < knowledge.jsonl
# is-bird(robin) = 0.9
# is-bird(eagle) = 1.0
```

### validate

Validate JSONL format and content.

```bash
fuzzy-infer validate [OPTIONS] [FILE]
```

**Arguments:**
- `FILE`: Path to JSONL file (optional, defaults to stdin)

**Options:**
- `--strict`: Enable strict validation (check degrees, rules, etc.)
- `--show-errors`: Display detailed error messages
- `--help`: Show help message

**Examples:**

```bash
# Validate file
fuzzy-infer validate knowledge.jsonl

# Validate from stdin
cat facts.jsonl | fuzzy-infer validate

# Strict validation
fuzzy-infer validate --strict --show-errors knowledge.jsonl

# Use in pipeline
fuzzy-infer validate facts.jsonl && fuzzy-infer run rules.jsonl facts.jsonl
```

## Environment Variables

Configure CLI behavior with environment variables:

### FUZZY_INFER_MAX_ITERATIONS

Maximum inference iterations (default: 100).

```bash
export FUZZY_INFER_MAX_ITERATIONS=200
fuzzy-infer run rules.jsonl facts.jsonl
```

### FUZZY_INFER_LOG_LEVEL

Logging level: DEBUG, INFO, WARNING, ERROR, CRITICAL.

```bash
export FUZZY_INFER_LOG_LEVEL=DEBUG
fuzzy-infer run rules.jsonl facts.jsonl
```

### FUZZY_INFER_OUTPUT_FORMAT

Default output format: jsonl, json, text.

```bash
export FUZZY_INFER_OUTPUT_FORMAT=json
fuzzy-infer facts < knowledge.jsonl
```

## Configuration File

Create `~/.fuzzy-infer.json` for persistent settings:

```json
{
  "max_iterations": 100,
  "default_degree": 1.0,
  "output_format": "jsonl",
  "log_level": "INFO",
  "strict_validation": false
}
```

Configuration precedence (highest to lowest):
1. Command-line options
2. Environment variables
3. Configuration file
4. Default values

## Exit Codes

- `0`: Success
- `1`: General error
- `2`: Invalid input
- `3`: Validation error
- `4`: Inference error

## Logging

Control logging with `--verbose` flag or environment variable:

```bash
# Verbose output
fuzzy-infer --verbose run rules.jsonl facts.jsonl

# Debug logging
FUZZY_INFER_LOG_LEVEL=DEBUG fuzzy-infer run rules.jsonl facts.jsonl
```

Log format:
```
[2024-01-15 10:30:45] INFO: Loading rules from rules.jsonl
[2024-01-15 10:30:45] INFO: Loaded 5 rules
[2024-01-15 10:30:45] INFO: Running inference
[2024-01-15 10:30:46] INFO: Inference complete in 3 iterations
```

## Complete Examples

### Basic Inference Pipeline

```bash
#!/bin/bash
# inference_pipeline.sh

set -euo pipefail

# Configuration
RULES="animal_rules.jsonl"
FACTS="observations.jsonl"
OUTPUT="classifications.jsonl"

# Validate inputs
echo "Validating inputs..."
fuzzy-infer validate "$RULES" || exit 1
fuzzy-infer validate "$FACTS" || exit 1

# Run inference
echo "Running inference..."
fuzzy-infer run "$RULES" "$FACTS" > "$OUTPUT"

# Query results
echo "Querying mammals..."
fuzzy-infer query "is-mammal" < "$OUTPUT" > mammals.jsonl

echo "Querying birds..."
fuzzy-infer query "is-bird" < "$OUTPUT" > birds.jsonl

# Generate summary
echo "Summary:"
echo "  Total facts: $(fuzzy-infer facts < "$OUTPUT" | wc -l)"
echo "  Mammals: $(wc -l < mammals.jsonl)"
echo "  Birds: $(wc -l < birds.jsonl)"
```

### Streaming Sensor Data

```bash
#!/bin/bash
# sensor_monitor.sh

# Monitor sensor stream and trigger alerts
tail -f /var/log/sensors.log | \
  ./parse_sensors_to_jsonl.py | \
  fuzzy-infer run sensor_rules.jsonl | \
  fuzzy-infer query "alert" --min-degree 0.8 | \
  while IFS= read -r alert; do
    sensor=$(echo "$alert" | jq -r '.args[0]')
    confidence=$(echo "$alert" | jq -r '.deg')
    echo "[$(date)] ALERT: Sensor $sensor requires attention ($confidence)"
    ./send_notification.sh "$sensor" "$confidence"
  done
```

### Batch Classification

```bash
#!/bin/bash
# batch_classify.sh

# Classify all documents in directory
for doc in documents/*.txt; do
  echo "Processing: $doc"

  # Extract features → Classify → Save results
  ./extract_features.py "$doc" | \
    fuzzy-infer run classification_rules.jsonl | \
    fuzzy-infer query "category" | \
    jq --arg file "$doc" \
      '{file: $file, category: .args[1], confidence: .deg}' \
      >> classification_results.jsonl
done

# Aggregate results
echo "Classification complete. Generating summary..."
jq -s 'group_by(.category) | map({category: .[0].category, count: length})' \
  classification_results.jsonl > summary.json

cat summary.json
```

## Integration Examples

### With Python

```python
import subprocess
import json
from pathlib import Path

def run_inference(rules_file, facts_file):
    """Run fuzzy-infer CLI from Python."""
    result = subprocess.run(
        ["fuzzy-infer", "run", rules_file, facts_file],
        capture_output=True,
        text=True,
        check=True
    )
    return result.stdout

# Run inference
output = run_inference("rules.jsonl", "facts.jsonl")

# Parse results
for line in output.strip().split('\n'):
    item = json.loads(line)
    if item['type'] == 'fact':
        print(f"{item['pred']}({item['args']}) = {item['deg']}")
```

### With Shell Script

```bash
#!/bin/bash
# run_inference.sh

# Function to run inference with error handling
run_inference() {
    local rules=$1
    local facts=$2
    local output=$3

    if ! fuzzy-infer validate "$rules"; then
        echo "Error: Invalid rules file" >&2
        return 1
    fi

    if ! fuzzy-infer validate "$facts"; then
        echo "Error: Invalid facts file" >&2
        return 1
    fi

    if ! fuzzy-infer run "$rules" "$facts" > "$output" 2>errors.log; then
        echo "Error: Inference failed" >&2
        cat errors.log >&2
        return 1
    fi

    return 0
}

# Usage
run_inference rules.jsonl facts.jsonl results.jsonl
```

## Best Practices

### 1. Always Validate Inputs

```bash
fuzzy-infer validate input.jsonl || exit 1
fuzzy-infer run rules.jsonl input.jsonl
```

### 2. Use Pipelines for Complex Workflows

```bash
cat data.jsonl | \
  fuzzy-infer run rules1.jsonl | \
  fuzzy-infer run rules2.jsonl | \
  fuzzy-infer query "result"
```

### 3. Handle Errors Gracefully

```bash
if ! fuzzy-infer run rules.jsonl facts.jsonl > results.jsonl 2>errors.log; then
    echo "Inference failed:"
    cat errors.log
    exit 1
fi
```

### 4. Log Important Operations

```bash
echo "[$(date)] Starting inference" >> pipeline.log
fuzzy-infer run rules.jsonl facts.jsonl 2>> pipeline.log
echo "[$(date)] Inference complete" >> pipeline.log
```

### 5. Use Configuration Files

Create `~/.fuzzy-infer.json` to set defaults:

```json
{
  "max_iterations": 200,
  "log_level": "INFO"
}
```

## Summary

- CLI provides Unix-style interface to FuzzyInfer
- Commands: `run`, `query`, `fact`, `facts`, `validate`
- Configuration via environment variables or config file
- JSONL format for streaming and composability
- Integration with shell scripts and other tools
- Comprehensive error handling and validation

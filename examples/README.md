# FuzzyInfer Examples

This directory contains examples demonstrating the fuzzy-infer v2.0 system.

## Examples

### Basic Usage
- `basic_example.py` - Simple introduction to facts and rules
- `fuzzy_example.py` - Fuzzy logic features demonstration

### Fluent API
- `fluent_v2_examples.py` - Comprehensive fluent API examples

### Unix Philosophy
- `unix_demo.sh` - Unix pipe composability demonstration
- `demo_v2.sh` - Clean v2.0 architecture demo

### Data Files
- `animals.jsonl` - Sample JSONL knowledge base
- `knowledge_bases/` - Additional example knowledge bases

## Running Examples

### Python Examples
```bash
python examples/basic_example.py
python examples/fluent_v2_examples.py
```

### Shell Scripts
```bash
./examples/unix_demo.sh
./examples/demo_v2.sh
```

### JSONL Processing
```bash
cat examples/animals.jsonl | python -m fuzzy_infer.cli infer
```
#!/bin/bash

# FuzzyInfer Unix Pipeline Demo
cd "$(dirname "$0")/.."
export PYTHONPATH="${PWD}:${PYTHONPATH}"

echo "=== FuzzyInfer Unix Pipeline Demo ==="
echo

echo "1. Simple inference pipeline:"
echo "   cat animals.jsonl | fuzzy infer --incremental"
cat examples/animals.jsonl | python -m fuzzy_infer.cli infer --incremental | head -3
echo

echo "2. Query with filtering:"
echo "   ... | fuzzy query 'warm-blooded' | jq .deg"
cat examples/animals.jsonl | python -m fuzzy_infer.cli infer | python -m fuzzy_infer.cli query "warm-blooded" | jq .deg
echo

echo "3. Filtering by degree:"
echo "   ... | fuzzy filter --min-degree 0.95"
cat examples/animals.jsonl | python -m fuzzy_infer.cli infer --incremental | python -m fuzzy_infer.cli filter --min-degree 0.95 | wc -l
echo " facts with degree >= 0.95"
echo

echo "4. Using grep to find specific facts:"
echo "   ... | grep mammal"
cat examples/animals.jsonl | python -m fuzzy_infer.cli infer --incremental | grep mammal
echo

echo "5. Validating knowledge base:"
echo "   cat animals.jsonl | fuzzy validate --strict"
cat examples/animals.jsonl | python -m fuzzy_infer.cli validate 2>&1 | tail -1
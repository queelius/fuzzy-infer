#!/bin/bash

# FuzzyInfer v2.0 - Clean Unix-Compliant Demo

echo "=== FuzzyInfer v2.0 - Pure JSONL, Unix Philosophy ==="
echo
echo "Creating some facts..."
echo '{"type":"fact","pred":"is-bird","args":["robin"],"deg":1.0}' > /tmp/facts.jsonl
echo '{"type":"fact","pred":"is-bird","args":["sparrow"],"deg":0.9}' >> /tmp/facts.jsonl
echo '{"type":"fact","pred":"is-mammal","args":["dog"],"deg":1.0}' >> /tmp/facts.jsonl
echo '{"type":"fact","pred":"is-mammal","args":["cat"],"deg":1.0}' >> /tmp/facts.jsonl

echo
echo "Adding rules..."
echo '{"type":"rule","name":"birds-fly","cond":[{"pred":"is-bird","args":["?x"]}],"actions":[{"action":"add","fact":{"pred":"can-fly","args":["?x"],"deg":0.95}}],"priority":90}' >> /tmp/facts.jsonl
echo '{"type":"rule","name":"mammals-warm","cond":[{"pred":"is-mammal","args":["?x"]}],"actions":[{"action":"add","fact":{"pred":"warm-blooded","args":["?x"],"deg":1.0}}],"priority":90}' >> /tmp/facts.jsonl

echo
echo "1. Running inference:"
cat /tmp/facts.jsonl | python -m fuzzy_infer.cli infer --incremental | head -4

echo
echo "2. Query with pipes:"
cat /tmp/facts.jsonl | python -m fuzzy_infer.cli infer | python -m fuzzy_infer.cli query "can-fly"

echo
echo "3. Filter by degree:"
cat /tmp/facts.jsonl | python -m fuzzy_infer.cli infer --incremental | python -m fuzzy_infer.cli filter --min-degree 0.95

echo
echo "4. Works with standard Unix tools:"
cat /tmp/facts.jsonl | python -m fuzzy_infer.cli infer --incremental | grep warm | jq '.args[0]'
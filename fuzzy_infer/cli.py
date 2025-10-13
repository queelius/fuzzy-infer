#!/usr/bin/env python3
"""
FuzzyInfer CLI - Unix-philosophy compliant interface.

Each command does one thing well.
Reads from stdin, writes to stdout.
JSONL is the universal format.
"""

import sys
import json
import logging
from pathlib import Path
from typing import Iterator, Optional
import click

from fuzzy_infer.core import FuzzyInfer
from fuzzy_infer.models import Fact, Rule
from fuzzy_infer.jsonl import JSONLStream, KnowledgeBaseIO

# Configure logging to stderr only
logging.basicConfig(
    level=logging.WARNING,
    format='%(message)s',
    stream=sys.stderr
)


@click.group()
@click.option('--verbose', '-v', is_flag=True, help='Verbose stderr output')
@click.pass_context
def cli(ctx, verbose):
    """fuzzy - composable fuzzy inference for Unix."""
    ctx.ensure_object(dict)
    ctx.obj['verbose'] = verbose
    if verbose:
        logging.getLogger().setLevel(logging.INFO)


@cli.command()
@click.argument('predicate')
@click.argument('args', nargs=-1)
@click.option('--degree', '-d', type=float, default=1.0)
def fact(predicate, args, degree):
    """Output a fact as JSONL."""
    item = {
        'type': 'fact',
        'pred': predicate,
        'args': list(args),
        'deg': max(0.0, min(1.0, degree))
    }
    print(json.dumps(item, separators=(',', ':')))


@cli.command()
@click.option('--max-iter', '-m', default=100)
@click.option('--incremental', '-i', is_flag=True, help='Only output new facts')
@click.option('--kb', type=click.Path(exists=True), help='KB file path (default: stdin)')
def infer(max_iter, incremental, kb):
    """Run inference on KB (from file or stdin), output to stdout."""
    kb_engine = FuzzyInfer()
    initial_facts = set()

    # Read from file or stdin and load KB
    if kb:
        with open(kb) as f:
            stream = JSONLStream(f)
            for obj in stream.parse():
                if isinstance(obj, Fact):
                    kb_engine.add_fact(obj)
                    initial_facts.add(obj)
                elif isinstance(obj, Rule):
                    kb_engine.add_rule(obj)
    else:
        stream = JSONLStream(sys.stdin)
        for obj in stream.parse():
            if isinstance(obj, Fact):
                kb_engine.add_fact(obj)
                initial_facts.add(obj)
            elif isinstance(obj, Rule):
                kb_engine.add_rule(obj)

    # Run inference
    kb_engine.run(max_iterations=max_iter)

    # Output results
    output_stream = JSONLStream()

    if incremental:
        # Only new facts
        new_facts = []
        for fact in kb_engine.get_facts():
            if fact not in initial_facts:
                item = {
                    'type': 'fact',
                    'pred': fact.predicate,
                    'args': list(fact.args),
                    'deg': fact.degree,
                    '_inferred': True
                }
                new_facts.append(item)
        output_stream.write(iter(new_facts))
    else:
        # All facts
        all_items = []
        for fact in kb_engine.get_facts():
            item = {
                'type': 'fact',
                'pred': fact.predicate,
                'args': list(fact.args),
                'deg': fact.degree
            }
            if fact not in initial_facts:
                item['_inferred'] = True
            all_items.append(item)

        for rule in kb_engine.get_rules():
            # Convert conditions and actions to dicts
            conditions = [c.to_dict() for c in rule.conditions]
            actions = [a.to_dict() for a in rule.actions]

            item = {
                'type': 'rule',
                'name': rule.name,
                'cond': conditions,
                'actions': actions,
                'priority': rule.priority
            }
            all_items.append(item)

        output_stream.write(iter(all_items))


@cli.command()
@click.argument('pattern')
@click.option('--min-degree', '-m', type=float, help='Minimum degree')
@click.option('--kb', type=click.Path(exists=True), help='KB file path (default: stdin)')
def query(pattern, min_degree, kb):
    """Query facts matching pattern from KB (file or stdin)."""
    kb_engine = FuzzyInfer()

    # Read from file or stdin and load KB
    if kb:
        with open(kb) as f:
            stream = JSONLStream(f)
            for obj in stream.parse():
                if isinstance(obj, Fact):
                    kb_engine.add_fact(obj)
                elif isinstance(obj, Rule):
                    kb_engine.add_rule(obj)
    else:
        stream = JSONLStream(sys.stdin)
        for obj in stream.parse():
            if isinstance(obj, Fact):
                kb_engine.add_fact(obj)
            elif isinstance(obj, Rule):
                kb_engine.add_rule(obj)

    # Parse pattern
    parts = pattern.split()
    predicate = parts[0] if parts else None
    args = parts[1:] if len(parts) > 1 else None

    # Query
    results = kb_engine.query(predicate, args)

    # Filter by degree
    if min_degree is not None:
        results = [f for f in results if f.degree >= min_degree]

    # Output
    output_stream = JSONLStream()
    items = []
    for fact in results:
        item = {
            'type': 'fact',
            'pred': fact.predicate,
            'args': list(fact.args),
            'deg': fact.degree
        }
        items.append(item)

    output_stream.write(iter(items))


@cli.command()
@click.option('--predicate', '-p', help='Filter by predicate prefix')
@click.option('--min-degree', type=float, help='Minimum degree')
@click.option('--max-degree', type=float, help='Maximum degree')
def filter(predicate, min_degree, max_degree):
    """Filter facts from stdin based on criteria."""
    stream = JSONLStream(sys.stdin)
    output = JSONLStream()

    filtered = []
    for item in stream.read():
        if item.get('type') != 'fact':
            filtered.append(item)  # Pass through non-facts
            continue

        # Apply filters
        if predicate and not item.get('pred', '').startswith(predicate):
            continue

        deg = item.get('deg', 1.0)
        if min_degree is not None and deg < min_degree:
            continue
        if max_degree is not None and deg > max_degree:
            continue

        filtered.append(item)

    output.write(iter(filtered))


@cli.command()
@click.argument('file1', type=click.Path(exists=True))
@click.argument('file2', type=click.Path(exists=True))
def diff(file1, file2):
    """Show difference between two KB files."""
    kb1_facts = set()
    kb2_facts = set()

    # Load first KB
    with open(file1) as f:
        stream = JSONLStream(f)
        for item in stream.read():
            if item.get('type') == 'fact':
                # Create hashable representation
                key = (item['pred'], tuple(item.get('args', [])), item.get('deg', 1.0))
                kb1_facts.add(key)

    # Load second KB
    with open(file2) as f:
        stream = JSONLStream(f)
        for item in stream.read():
            if item.get('type') == 'fact':
                key = (item['pred'], tuple(item.get('args', [])), item.get('deg', 1.0))
                kb2_facts.add(key)

    # Output differences
    output = JSONLStream()

    # Facts only in kb1
    removed = []
    for pred, args, deg in kb1_facts - kb2_facts:
        item = {
            'type': 'fact',
            'pred': pred,
            'args': list(args),
            'deg': deg,
            '_diff': 'removed'
        }
        removed.append(item)

    # Facts only in kb2
    added = []
    for pred, args, deg in kb2_facts - kb1_facts:
        item = {
            'type': 'fact',
            'pred': pred,
            'args': list(args),
            'deg': deg,
            '_diff': 'added'
        }
        added.append(item)

    output.write(iter(removed + added))


@cli.command()
@click.option('--strict', is_flag=True, help='Strict validation')
def validate(strict):
    """Validate JSONL KB from stdin."""
    stream = JSONLStream(sys.stdin)
    output = JSONLStream()

    valid_items = []
    errors = []
    line_num = 0

    for item in stream.read():
        line_num += 1
        error = None

        # Validate structure
        if 'type' not in item:
            if strict:
                error = f"Line {line_num}: Missing type"
            else:
                item['type'] = 'fact'

        if item.get('type') == 'fact':
            if 'pred' not in item:
                error = f"Line {line_num}: Fact missing predicate"
            elif 'args' not in item:
                error = f"Line {line_num}: Fact missing args"
            else:
                deg = item.get('deg', 1.0)
                if not (0 <= deg <= 1):
                    error = f"Line {line_num}: Invalid degree {deg}"

        elif item.get('type') == 'rule':
            if 'cond' not in item:
                error = f"Line {line_num}: Rule missing conditions"
            elif 'actions' not in item:
                error = f"Line {line_num}: Rule missing actions"

        if error:
            errors.append(error)
            if strict:
                continue

        valid_items.append(item)

    # Output valid items
    output.write(iter(valid_items))

    # Report errors to stderr
    if errors:
        for err in errors:
            logging.error(err)
        if strict:
            sys.exit(1)

    if sys.stderr.isatty():
        logging.info(f"Validated {line_num} items, {len(errors)} errors")


if __name__ == '__main__':
    cli()
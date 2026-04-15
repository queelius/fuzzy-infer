# Fuzzy Inference Explorable Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build an interactive pedagogical blog post that teaches fuzzy inference through progressive Canvas 2D widgets, culminating in a creature builder with an LLM-generated rule slider.

**Architecture:** A new `packages/fuzzy-infer/` explorable in `~/github/beta/explorables`. TypeScript inference engine + Canvas 2D renderer + HTML controls, bundled via esbuild into a self-contained Hugo post with 5 embedded widgets. Python engine shown in prose.

**Tech Stack:** TypeScript, Canvas 2D, esbuild (IIFE), vitest, Hugo (ananke theme)

**Spec:** `~/github/beta/fuzzy-infer/docs/superpowers/specs/2026-03-16-fuzzy-inference-explorable-design.md`

**Working directory:** `~/github/beta/explorables`

---

## File Map

| File | Responsibility |
|------|---------------|
| `packages/fuzzy-infer/package.json` | Package metadata, deploy slug |
| `packages/fuzzy-infer/src/index.ts` | Entry point: DOMContentLoaded, mount widgets by ID |
| `packages/fuzzy-infer/src/engine.ts` | ~100-line fuzzy inference engine |
| `packages/fuzzy-infer/src/types.ts` | All shared types: Fact, Rule, Condition, Action, DegreeExpr, ActionFact, InferenceResult, NodePosition, EdgePosition, TreeLayout, WidgetConfig |
| `packages/fuzzy-infer/src/layout.ts` | Layered tree layout algorithm |
| `packages/fuzzy-infer/src/renderer.ts` | Canvas 2D: nodes, edges, animations, hit-testing |
| `packages/fuzzy-infer/src/controls.ts` | HTML overlay: trait toggles, degree slider, rule slider, step controls |
| `packages/fuzzy-infer/src/widgets/fact-explorer.ts` | Widget: single fact + degree slider |
| `packages/fuzzy-infer/src/widgets/rule-demo.ts` | Widget: one rule firing |
| `packages/fuzzy-infer/src/widgets/chain-demo.ts` | Widget: forward chaining stepper |
| `packages/fuzzy-infer/src/widgets/creature.ts` | Widget: creature builder + optional rule slider |
| `packages/fuzzy-infer/src/data/rules-10.ts` | Tier 0: ~10 hand-crafted animal classification rules |
| `packages/fuzzy-infer/src/data/rules-25.ts` | Tier 1: ~25 expanded rules (superset of tier 0) |
| `packages/fuzzy-infer/src/data/rules-100.ts` | Tier 2: ~100 LLM-generated, curated rules |
| `packages/fuzzy-infer/src/data/rules-500.ts` | Tier 3: ~500 LLM-generated rules |
| `packages/fuzzy-infer/src/styles.css` | Scoped CSS under `.fuzzy-*` classes |
| `packages/fuzzy-infer/post/index.md` | Hugo post template with inject markers |
| `packages/fuzzy-infer/python/fuzzy_infer.py` | Standalone Python engine (~100 lines, shown in prose) |
| `packages/fuzzy-infer/tests/engine.test.ts` | Engine unit tests |
| `packages/fuzzy-infer/tests/layout.test.ts` | Layout algorithm tests |
| `packages/fuzzy-infer/tests/data.test.ts` | Tier coherence tests |
| `packages/fuzzy-infer/tests/test_python_engine.py` | Python engine smoke test |

---

## Chunk 1: Foundation -- Package Scaffold + Inference Engine

### Task 1: Scaffold the package

**Files:**
- Create: `packages/fuzzy-infer/package.json`
- Create: `packages/fuzzy-infer/src/types.ts`

- [ ] **Step 1: Create package.json**

```json
{
  "name": "@explorables/fuzzy-infer",
  "version": "1.0.0",
  "description": "Interactive fuzzy inference explorable with progressive widgets",
  "deploy": {
    "slug": "2026-03-16-fuzzy-inference"
  }
}
```

- [ ] **Step 2: Create src/types.ts with all shared types**

Define `Fact`, `Rule`, `Condition`, `Action`, `DegreeExpr`, `ActionFact`, `InferenceResult`, `NodeType`, `NodePosition`, `EdgePosition`, `TreeLayout`, `WidgetConfig`. See spec for exact shapes.

- [ ] **Step 3: Verify typecheck passes**

Run: `cd ~/github/beta/explorables && npx tsc --noEmit`

- [ ] **Step 4: Commit**

```bash
git add packages/fuzzy-infer/
git commit -m "feat(fuzzy-infer): scaffold package with type definitions"
```

### Task 2: Inference engine -- core data operations

**Files:**
- Create: `packages/fuzzy-infer/src/engine.ts`
- Create: `packages/fuzzy-infer/tests/engine.test.ts`

- [ ] **Step 1: Write failing tests for fact storage and fuzzy-OR**

Test: add a fact, fuzzy-OR keeps max degree, does not downgrade, different args are different facts.

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd ~/github/beta/explorables && npx vitest run packages/fuzzy-infer/tests/engine.test.ts`

- [ ] **Step 3: Implement FuzzyEngine with addFact, getFacts, addRule, getRules, clear, clearFacts**

Key: facts stored in `Map<string, Fact>` keyed by `${pred}|${args.join(',')}`. Fuzzy-OR: keep max degree on duplicate.

- [ ] **Step 4: Run tests to verify they pass**

- [ ] **Step 5: Commit**

```bash
git add packages/fuzzy-infer/src/engine.ts packages/fuzzy-infer/tests/engine.test.ts
git commit -m "feat(fuzzy-infer): inference engine with fact storage and fuzzy-OR"
```

### Task 3: Pattern matching with variables

**Files:**
- Modify: `packages/fuzzy-infer/src/engine.ts`
- Modify: `packages/fuzzy-infer/tests/engine.test.ts`

- [ ] **Step 1: Write failing tests for matchCondition**

Test: exact match, variable binding, existing binding constraint, degree variable binding, degree constraint filtering.

- [ ] **Step 2: Run tests to verify new tests fail**

- [ ] **Step 3: Implement matchCondition on FuzzyEngine**

Iterates facts, matches predicate + args (supporting `?x` variables), binds `degVar`, evaluates `degConstraint` with comparison operators `>`, `<`, `>=`, `<=`, `==`, `!=`.

- [ ] **Step 4: Run tests to verify they pass**

- [ ] **Step 5: Commit**

```bash
git add packages/fuzzy-infer/src/engine.ts packages/fuzzy-infer/tests/engine.test.ts
git commit -m "feat(fuzzy-infer): pattern matching with variables and degree constraints"
```

### Task 4: Forward chaining and degree expressions

**Files:**
- Modify: `packages/fuzzy-infer/src/engine.ts`
- Modify: `packages/fuzzy-infer/tests/engine.test.ts`

- [ ] **Step 1: Write failing tests for evalDegree and run**

Test: literal degree, multiply expression, min expression, clamp to [0,1], single rule fires, chains across iterations, no duplicate firing, degree propagation through expressions, remove actions.

- [ ] **Step 2: Run tests to verify they fail**

- [ ] **Step 3: Implement evalDegree, run, satisfyConditions, applyAction**

`evalDegree`: resolves literal or `[op, ...operands]` with `*`, `+`, `-`, `/`, `min`, `max`. Clamps [0,1].
`run`: loop until no changes or max iterations. Track fired `Set<string>` by `${rule.name}|${JSON.stringify(bindings)}`.
`satisfyConditions`: chains `matchCondition` across conditions, accumulating bindings.
`applyAction`: resolves `?`-variables in args and degree expression, then adds or removes fact.

Also add `runOneIteration()` and `resetFired()` methods (needed by chain-demo widget).

- [ ] **Step 4: Run tests to verify they pass**

- [ ] **Step 5: Commit**

```bash
git add packages/fuzzy-infer/src/engine.ts packages/fuzzy-infer/tests/engine.test.ts
git commit -m "feat(fuzzy-infer): forward chaining, degree expressions, remove actions"
```

### Task 5: Tier 0 rule data

**Files:**
- Create: `packages/fuzzy-infer/src/data/rules-10.ts`
- Modify: `packages/fuzzy-infer/tests/engine.test.ts`

- [ ] **Step 1: Write failing integration tests**

Test: classifies zebra from hair+hooves+stripes, classifies bird from feathers, classifies carnivore from meat+claws, exports 8-12 rules.

- [ ] **Step 2: Create RULES_10 array**

~10 rules covering: mammal (hair), bird (feathers), carnivore (meat+claws), ungulate (mammal+hooves), zebra (ungulate+stripes), penguin (bird+cannot-fly), eagle (bird+carnivore), tiger (mammal+carnivore+stripes), giraffe (ungulate+long-neck), dolphin (mammal+aquatic).

- [ ] **Step 3: Run tests**

- [ ] **Step 4: Commit**

```bash
git add packages/fuzzy-infer/src/data/rules-10.ts packages/fuzzy-infer/tests/engine.test.ts
git commit -m "feat(fuzzy-infer): tier 0 animal classification rules with tests"
```

---

## Chunk 2: Rendering -- Layout + Canvas 2D

### Task 6: Tree layout algorithm

**Files:**
- Create: `packages/fuzzy-infer/src/layout.ts`
- Create: `packages/fuzzy-infer/tests/layout.test.ts`

- [ ] **Step 1: Write failing tests for layoutTree**

Test: returns nodes and edges, trait facts at layer 0, rules at layer 1, nodes within bounds, edges connect conditions to rules.

- [ ] **Step 2: Implement layoutTree**

`layoutTree(facts, rules, width, height) -> TreeLayout`. Assigns nodes to 4 layers (traits, rules, classifications, species). Spaces evenly within each layer. Creates edges from condition predicates to rules and from rules to action predicates.

- [ ] **Step 3: Run tests**

- [ ] **Step 4: Commit**

```bash
git add packages/fuzzy-infer/src/layout.ts packages/fuzzy-infer/tests/layout.test.ts
git commit -m "feat(fuzzy-infer): layered tree layout algorithm"
```

### Task 7: Canvas 2D renderer

**Files:**
- Create: `packages/fuzzy-infer/src/renderer.ts`

- [ ] **Step 1: Implement TreeRenderer class**

`constructor(canvas)`, `setLayout(layout)`, `resize()`, `start()`, `stop()`, `draw()`, `firePulse(fromId, toId)`, `hitTest(clientX, clientY)`.

Drawing: fact nodes as rounded rects (grey-to-green by degree), rule nodes as diamonds (amber when active), result nodes as larger rects. Edges as lines (dashed when inactive). Pulse particles travel along edges with ease-out. DPR-aware canvas sizing. ResizeObserver-friendly.

Must also implement:
- **Tree growth/shrink animation**: when rule set changes (tier slider), new nodes fade in with ~500ms stagger, edges draw themselves. Moving slider down fades nodes out. Track per-node opacity and animate via lerp each frame.
- **Tooltip on hover**: `hitTest` returns hovered node. Renderer creates/positions a DOM tooltip element (absolute-positioned div) showing full fact/rule definition on `mousemove`. Hidden on `mouseleave`.
- **Click to toggle**: in creature builder mode, clicking a fact node toggles it. Renderer emits an `onClick` callback with the node ID.

- [ ] **Step 2: Verify typecheck passes**

- [ ] **Step 3: Commit**

```bash
git add packages/fuzzy-infer/src/renderer.ts
git commit -m "feat(fuzzy-infer): Canvas 2D tree renderer with animations"
```

### Task 8: HTML controls

**Files:**
- Create: `packages/fuzzy-infer/src/controls.ts`

- [ ] **Step 1: Implement WidgetControls class**

Uses only safe DOM methods: `document.createElement`, `appendChild`, `textContent`. No use of `innerHTML` with dynamic content. Rebuilds controls by removing all child nodes and re-appending (use `while (el.firstChild) el.removeChild(el.firstChild)` pattern).

Provides: trait toggles (checkbox + label + degree), degree slider for selected trait, rule-count slider with 4 snap positions, step controls (reset/step/play buttons). Emits callbacks: `onChange(traits)`, `onRuleTierChange(tier)`, `onStep()`, `onPlay()`, `onReset()`.

- [ ] **Step 2: Verify typecheck passes**

- [ ] **Step 3: Commit**

```bash
git add packages/fuzzy-infer/src/controls.ts
git commit -m "feat(fuzzy-infer): HTML controls with safe DOM methods"
```

---

## Chunk 3: Widgets + Entry Point

### Task 9: Fact explorer widget

**Files:**
- Create: `packages/fuzzy-infer/src/widgets/fact-explorer.ts`

- [ ] **Step 1: Implement mountFactExplorer(container)**

Single fact node on canvas. Degree slider below. Dragging slider animates node fill and degree label. Static (no animation loop needed).

- [ ] **Step 2: Verify typecheck passes**

Run: `cd ~/github/beta/explorables && npx tsc --noEmit`

- [ ] **Step 3: Commit**

### Task 10: Rule demo widget

**Files:**
- Create: `packages/fuzzy-infer/src/widgets/rule-demo.ts`

- [ ] **Step 1: Implement mountRuleDemo(container)**

One fact, one rule diamond, one output fact. Toggle input on/off, adjust degree. Runs inference on change, updates layout node states.

- [ ] **Step 2: Verify typecheck passes**

Run: `cd ~/github/beta/explorables && npx tsc --noEmit`

- [ ] **Step 3: Commit**

### Task 11: Chain demo widget

**Files:**
- Create: `packages/fuzzy-infer/src/widgets/chain-demo.ts`

- [ ] **Step 1: Implement mountChainDemo(container)**

3 rules (mammal, carnivore, tiger). Step/play/reset controls. Each step calls `runOneIteration()`. Updates layout to highlight newly active nodes. Includes a **fact-list sidebar** (a DOM element beside the canvas) showing the growing KB -- each fact displayed as `pred(args) [deg]`, updated after each iteration.

- [ ] **Step 2: Verify typecheck passes**

Run: `cd ~/github/beta/explorables && npx tsc --noEmit`

- [ ] **Step 3: Commit**

### Task 12: Creature builder widget

**Files:**
- Create: `packages/fuzzy-infer/src/widgets/creature.ts`

- [ ] **Step 1: Implement mountCreature(container, options)**

Full creature builder. Trait toggles via WidgetControls. Canvas with TreeRenderer. Runs full inference on trait change. `options.scaled` enables rule tier slider and wires `onRuleTierChange` to swap the active rule set and re-run inference. IntersectionObserver pauses/resumes animation.

This widget is mounted **twice** in the post as two independent instances:
- `id="fuzzy-creature"` -- §4, 10 hand-crafted rules, no slider (`options.scaled = false`)
- `id="fuzzy-creature-scaled"` -- §5, all tiers, slider enabled (`options.scaled = true`)

- [ ] **Step 2: Verify typecheck passes**

Run: `cd ~/github/beta/explorables && npx tsc --noEmit`

- [ ] **Step 3: Commit**

### Task 13: Entry point and styles

**Files:**
- Create: `packages/fuzzy-infer/src/index.ts`
- Create: `packages/fuzzy-infer/src/styles.css`

- [ ] **Step 1: Create index.ts**

Follows explorables convention: check `document.readyState`, call `init()`. Init queries these 5 container IDs and mounts the corresponding widget:
- `fuzzy-fact-explorer` -> `mountFactExplorer(el)`
- `fuzzy-rule-demo` -> `mountRuleDemo(el)`
- `fuzzy-chain-demo` -> `mountChainDemo(el)`
- `fuzzy-creature` -> `mountCreature(el)` (no slider)
- `fuzzy-creature-scaled` -> `mountCreature(el, { scaled: true })` (with slider)

- [ ] **Step 2: Create styles.css**

Scoped under `.fuzzy-*` classes. Styles for toggles, sliders, buttons, creature layout (flex with `@media (max-width: 640px)` breakpoint to stack controls above canvas).

- [ ] **Step 3: Test the build**

Run: `cd ~/github/beta/explorables && node scripts/build.mjs fuzzy-infer`

- [ ] **Step 4: Commit**

---

## Chunk 4: Data, Python Engine, Post Template, Integration

### Task 14: Tier 1 rules

**Files:**
- Create: `packages/fuzzy-infer/src/data/rules-25.ts`
- Create: `packages/fuzzy-infer/tests/data.test.ts`

- [ ] **Step 1: Create RULES_25 as superset of RULES_10**

~15 additional rules: warm-blooded, cold-blooded, reptile traits, more species.

- [ ] **Step 2: Write tier coherence tests**

Test: tier 1 superset of tier 0, tier 1 has more rules, zebra/tiger classify correctly at both tiers.

- [ ] **Step 3: Commit**

### Task 15: Tier 2-3 rules (LLM-generated)

**Files:**
- Create: `packages/fuzzy-infer/src/data/rules-100.ts`
- Create: `packages/fuzzy-infer/src/data/rules-500.ts`
- Modify: `packages/fuzzy-infer/tests/data.test.ts`
- Modify: `packages/fuzzy-infer/src/widgets/creature.ts`

- [ ] **Step 1: Generate tier 2 and 3 rules using LLM**

Use Claude (sonnet or opus) with a structured prompt:
1. Include the full RULES_25 array as examples of the expected format
2. Request 75 additional rules (tier 2) covering edge cases, subspecies, habitat reasoning (~30 species)
3. Request 400 more rules (tier 3) covering obscure species, behavioral traits, diet specifics (~100+ species)
4. Validation: output must parse as valid `Rule[]` TypeScript, each tier must be a superset of the previous, no contradictory rules (same conditions leading to different species). Run the coherence tests to verify.

- [ ] **Step 2: Extend coherence tests for all 4 tiers**

- [ ] **Step 3: Wire all tiers into creature widget**

- [ ] **Step 4: Commit**

### Task 16: Python engine

**Files:**
- Create: `packages/fuzzy-infer/python/fuzzy_infer.py`
- Create: `packages/fuzzy-infer/tests/test_python_engine.py`

- [ ] **Step 1: Write ~100-line Python engine**

Same algorithm as engine.ts. Uses dict-based fact storage, pattern matching, forward chaining.

- [ ] **Step 2: Write pytest smoke test**

Test: zebra classification, fuzzy-OR behavior.

- [ ] **Step 3: Run Python tests**

Run: `cd ~/github/beta/explorables/packages/fuzzy-infer && python -m pytest tests/test_python_engine.py -v`

- [ ] **Step 4: Commit**

### Task 17: Hugo post template

**Files:**
- Create: `packages/fuzzy-infer/post/index.md`

- [ ] **Step 1: Create post template**

Front matter (title, date, tags, categories, linked_project). Six sections of prose with Python code blocks. Five widget containers (`<div id="fuzzy-*">`). Inject markers at end. First draft of ~3100 words covering facts, rules, chaining, animal classifier, LLM scaling, reflection.

Section 5 must include the **actual LLM prompt** used to generate tiers 2-3 — this is part of the pedagogical point (showing how LLMs can populate rule systems).

- [ ] **Step 2: Commit**

### Task 18: Build and verify

- [ ] **Step 1: Run full TypeScript test suite**

Run: `cd ~/github/beta/explorables && npx vitest run packages/fuzzy-infer/`

- [ ] **Step 2: Run typecheck**

Run: `cd ~/github/beta/explorables && npx tsc --noEmit`

- [ ] **Step 3: Build the package**

Run: `cd ~/github/beta/explorables && node scripts/build.mjs fuzzy-infer`

- [ ] **Step 4: Verify bundle size under 200KB**

- [ ] **Step 5: Run Python tests**

- [ ] **Step 6: Commit any fixes**

### Task 19: Deploy to metafunctor

- [ ] **Step 1: Deploy**

Run: `cd ~/github/beta/explorables && node scripts/deploy.mjs fuzzy-infer`

- [ ] **Step 2: Preview locally**

Run: `cd ~/github/repos/metafunctor && hugo server -D`

- [ ] **Step 3: Commit in metafunctor repo**

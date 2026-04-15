# Fuzzy Inference Explorable — Design Spec

## Overview

A pedagogical blog post for metafunctor.com that introduces fuzzy inference to newcomers through interactive Canvas 2D visualizations. The reader learns what fuzzy facts, rules, and forward chaining are by playing with progressively complex widgets embedded in the prose. The post culminates in a "creature builder" where toggling animal traits drives a live decision tree, and a rule-count slider demonstrates how LLMs can populate rule systems at scale — reframing GOFAI as a neural-symbolic bridge rather than a relic.

**Target:** `packages/fuzzy-infer/` in the `explorables` monorepo at `~/github/beta/explorables`.

**Tech stack:** TypeScript, Canvas 2D, esbuild (IIFE bundle), vitest. Follows existing explorables conventions (inject markers, scoped CSS, no external runtime dependencies).

**Rendering:** Canvas 2D (not PixiJS). The visualizations — rounded rectangles, diamonds, lines, color transitions, edge pulses — are well within Canvas 2D capability. This avoids a ~150-200KB PixiJS dependency, keeps bundle size comparable to existing explorables, and aligns with the `fuzzy-soft-circuits` package which uses Canvas 2D for similar node-and-edge rendering.

## Post Structure

Six sections, five interactive widgets. Prose uses Python code snippets for readability; widgets run a TypeScript inference engine client-side.

| Section | Content | Widget | ~Words |
|---------|---------|--------|--------|
| §1 Facts & Degrees | What is a fuzzy fact? Degrees of belief vs boolean. | `fact-explorer` — single fact with degree slider | 400 |
| §2 Rules | If-then rules with fuzzy conditions and degree propagation. | `rule-demo` — one rule, toggle fact, adjust degree, watch it fire | 500 |
| §3 Forward Chaining | How rules cascade across iterations. | `chain-demo` — 3-4 rules, step/auto-play through iterations | 600 |
| §4 Animal Classifier | Full creature builder with hand-crafted KB. | `creature-builder` — trait toggles + animated decision tree (~10 rules) | 500 |
| §5 Scaling with LLMs | The GOFAI elephant. LLMs as rule generators. | `creature-builder` with rule-count slider (10→25→100→500) | 700 |
| §6 Reflection | Interpretability, neural-symbolic future. | None (prose only) | 400 |

**Total:** ~3,100 words + 5 interactive widgets.

## Package Structure

```
packages/fuzzy-infer/
├── src/
│   ├── index.ts              # Entry: queries widget containers by ID, mounts widgets
│   ├── engine.ts             # ~100-line fuzzy inference engine (standalone)
│   ├── layout.ts             # Tree layout algorithm (layered, deterministic positions)
│   ├── renderer.ts           # Canvas 2D drawing: nodes, edges, animations
│   ├── controls.ts           # HTML overlay controls (sliders, toggles)
│   ├── widgets/
│   │   ├── fact-explorer.ts  # §1 widget
│   │   ├── rule-demo.ts      # §2 widget
│   │   ├── chain-demo.ts     # §3 widget
│   │   └── creature.ts       # §4-5 widget (creature builder + rule slider)
│   ├── data/
│   │   ├── rules-10.ts       # Tier 0: hand-crafted basic taxonomy
│   │   ├── rules-25.ts       # Tier 1: hand-crafted expanded
│   │   ├── rules-100.ts      # Tier 2: LLM-generated, curated
│   │   └── rules-500.ts      # Tier 3: LLM-generated, lightly reviewed
│   └── styles.css            # Scoped widget CSS
├── post/
│   └── index.md              # Hugo post template with inject markers
├── python/
│   └── fuzzy_infer.py        # Standalone ~100-line Python engine (shown in prose)
├── tests/
│   ├── engine.test.ts        # Inference logic tests
│   ├── data.test.ts          # KB tier coherence tests
│   └── test_python_engine.py # Python engine smoke test (pytest)
├── dist/                     # Built output: index.md with injected JS/CSS
└── package.json
```

## Dual-Language Approach

**Python in prose:** Fenced code blocks showing the ~100-line standalone engine. Familiar syntax, serves as "readable pseudocode." The post includes a "here's the entire inference engine" moment. Source lives in `python/fuzzy_infer.py`. The Python file is the canonical source for code blocks in the post — the build step does not extract from it automatically, but the post's fenced blocks are manually kept in sync. The Python file has its own test (`tests/test_python_engine.py`, run via `pytest` in the package directory) to ensure it actually runs and produces correct results for the tier-0 KB. This prevents the code shown in prose from rotting.

**TypeScript in browser:** Same algorithm, bundled by esbuild into IIFE. Powers the Canvas 2D widgets. The reader never sees TypeScript unless they view source. Source lives in `src/engine.ts`.

Both engines implement the same core: fact storage keyed by `(predicate, args)`, pattern matching with `?`-variables, forward chaining loop with iteration tracking, fuzzy-OR for duplicate facts (max degree wins).

## Inference Engine (engine.ts)

Minimal standalone engine, ~100 lines. Not the full `fuzzy-infer` Python library — just enough for the widgets.

**Data types:**
- `Fact`: `{ pred: string, args: string[], deg: number }`
- `Rule`: `{ name: string, conditions: Condition[], actions: Action[], priority: number }`
- `Condition`: `{ pred: string, args: string[], degVar?: string, degConstraint?: [op, var, threshold] }`
- `Action`: `{ type: 'add' | 'remove', fact: { pred, args, deg } }` — `deg` accepts a literal number or a degree expression (see below)

**Core loop:**
1. Sort rules by priority (descending).
2. For each rule, find all variable bindings satisfying all conditions (`matchAllConditions`).
3. For each unique `(rule, bindings)` pair not yet fired, apply actions.
4. Repeat until no new facts or max iterations reached.

**Key behaviors:**
- Duplicate facts: fuzzy-OR (keep max degree).
- Variables: `?x` in condition args bind to fact args. `?d` binds to degree.

**Degree constraint operators:** `>`, `<`, `>=`, `<=`, `==`, `!=`. Format: `[op, varOrLiteral, threshold]`. Example: `['>', '?d', 0.5]` means "degree must exceed 0.5."

**Degree expressions in actions:** A degree value is either a literal `number` or an expression `[op, ...operands]`. Supported ops: `*`, `+`, `-`, `/`, `min`, `max`. Operands are literals or bound variables (`'?d'`). Expressions do not nest — one level only. Result clamped to [0,1]. Examples:
- `0.9` — literal degree
- `['*', 0.9, '?d']` — 90% of matched degree
- `['min', '?d1', '?d2']` — minimum of two bound degrees

## Layout (layout.ts)

Computes deterministic node positions for the tree. No physics simulation — positions are calculated once and updated only when the rule set changes (tier slider).

**Algorithm:** Layered graph layout. Nodes assigned to layers by type: layer 0 = trait facts, layer 1 = rules, layer 2 = classifications, layer 3 = species. Within each layer, nodes are spaced evenly. Edges route straight between layers (no spline routing needed for this tree depth).

**Interface:** `layoutTree(facts: Fact[], rules: Rule[]) → NodePosition[]` where `NodePosition = { id: string, x: number, y: number, layer: number, type: 'fact' | 'rule' | 'result' }`. The renderer consumes this array; it never computes positions itself.

## Renderer (renderer.ts)

Canvas 2D drawing module. Receives layout positions from `layout.ts`, draws nodes/edges, runs animations.

**Node types:**
- **Fact nodes:** Rounded rectangles. Fill color interpolates grey→green with degree. Inner glow pulses when active. Shows label + degree.
- **Rule nodes:** Diamond shape, smaller. Amber glow when firing. Edges from conditions in, edges to actions out.
- **Result nodes:** Larger rounded rectangles at bottom. Border thickness scales with confidence.

**Animations:**
- Rule firing: particle pulse travels along edges from input facts → rule → output fact. ~300ms ease-out.
- Degree change: node fill color smooth transition. ~200ms lerp.
- Tree growth (§5 slider): new nodes fade in, edges draw themselves. ~500ms staggered. Moving slider down fades them out.

**Responsive:** Canvas resizes to container width via ResizeObserver. Triggers re-layout.

**Interaction:** Hover (via canvas hit-testing by position) shows tooltip with full fact/rule definition. Click toggles fact nodes in creature builder.

## Controls (controls.ts)

HTML overlay on the canvas container. Not rendered inside the canvas — DOM elements positioned over/beside it.

- **Trait toggles:** Checkbox + label for each input trait. Clicking toggles the fact (degree 0↔1). Selected trait shows a degree slider below.
- **Degree slider:** Range input [0, 1] for fine-tuning the selected trait's degree.
- **Rule-count slider (§5 only):** Range input with 4 snap positions (10, 25, 100, 500). Label shows "hand-crafted" ↔ "LLM-generated" gradient.
- **Step controls (§3 only):** Play/pause, step forward, reset buttons for forward chaining iteration.

## Rule Tier System

Each tier is a **superset** of the previous — sliding up only adds rules, never removes.

| Tier | Count | Source | Coverage |
|------|-------|--------|----------|
| 0 | ~10 | Hand-crafted | Basic taxonomy: hair→mammal, feathers→bird, meat+claws→carnivore, ungulate+stripes→zebra. ~5 species. |
| 1 | ~25 | Hand-crafted | Adds: warm-blooded, cold-blooded, aquatic, nocturnal. Multi-condition rules. ~10 species. |
| 2 | ~100 | LLM-generated, curated | Edge cases: pangolin vs armadillo, subspecies hints, habitat reasoning. ~30 species. |
| 3 | ~500 | LLM-generated, lightly reviewed | Broad coverage: obscure species, behavioral traits, diet specifics. ~100+ species. |

Rule data is statically bundled as TypeScript arrays in `src/data/`. The blog post shows the actual LLM prompt used to generate tiers 2-3.

## Widget Modes

### fact-explorer (§1)
Single fact node on canvas. Degree slider below. Dragging the slider animates the node's fill color and degree label in real-time. Minimal — teaches one concept.

### rule-demo (§2)
One fact node, one rule diamond, one output fact node. Toggle the input fact on/off. Adjust its degree. When conditions are met, the rule fires: pulse animation along edges, output node lights up with propagated degree. When conditions fail (degree below threshold or fact off), output node goes dark.

### chain-demo (§3)
3-4 rules forming a small chain (e.g., has-hair→is-mammal, eats-meat+has-claws→is-carnivore, is-mammal+is-carnivore→species:tiger). Step controls let the reader advance one iteration at a time or auto-play. Each iteration highlights which rules fire and what facts are added. A small fact-list sidebar shows the growing KB.

### creature-builder (§4-5)
Full decision tree visualization. Trait toggles on the side, Canvas 2D tree in the main area. Toggling traits triggers full inference; the tree animates to show the result. The creature-builder is mounted twice in the post: once in §4 (10 hand-crafted rules, no slider) and once in §5 (with the rule-count slider). These are independent instances — no shared state. Sliding between tiers in §5 triggers a tree growth/shrink animation as nodes appear/disappear.

## Testing

- **engine.test.ts:** Unit tests for the TypeScript inference engine — fact storage, pattern matching with variables, forward chaining convergence, degree propagation, fuzzy-OR behavior.
- **data.test.ts:** Tier coherence — each tier is a superset of the previous. No contradictory rules across tiers. Key species (zebra, penguin, eagle, tiger) classify correctly at all tiers.

## Integration with Explorables

Follows existing conventions for inject markers, scoped CSS, and IIFE bundling. Differs from existing packages in one way: **multiple widget instances per post** (existing packages have one root element per post).

**Mounting strategy:** Each widget container is a `<div>` with an `id` attribute: `id="fuzzy-fact-explorer"`, `id="fuzzy-rule-demo"`, `id="fuzzy-chain-demo"`, `id="fuzzy-creature"`, `id="fuzzy-creature-scaled"`. The entry point `src/index.ts` queries each by ID on DOMContentLoaded and mounts the appropriate widget class. Each widget gets its own Canvas element and its own engine instance — no shared state between widgets. The creature-builder appears twice (§4 without rule slider, §5 with), as two independent instances with different configs.

**Lifecycle:** Widgets use IntersectionObserver to pause their `requestAnimationFrame` loop when off-screen. Only the visible widget(s) run their render loop. This is important because 5 canvases running simultaneously would be wasteful.

**Build pipeline:**
- `post/index.md` contains `<!-- inject:style -->` and `<!-- inject:script -->` markers.
- esbuild bundles engine + renderer + layout + all rule tier data into a single IIFE. No PixiJS — pure Canvas 2D, so the bundle stays small.
- Build/deploy via existing `scripts/build.mjs` and `scripts/deploy.mjs`.

## Out of Scope

- The full `fuzzy-infer` Python library API (this teaches concepts, not the library).
- Backward chaining, explanation system, KB merging.
- Server-side inference or API calls.
- Visual creature assembly (body parts, silhouettes) — we use trait toggles only.
- Scrollytelling or fixed-position canvas.

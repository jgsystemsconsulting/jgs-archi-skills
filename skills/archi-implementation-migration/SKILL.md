---
name: archi-implementation-migration
description: "Implementation and migration specialist; orchestrator-dispatched modelling via Archi MCP after View Plan confirmation."
---
<!-- Copyright (c) 2026 JG Systems Consulting Ltd. Source: https://github.com/jgsystemsconsulting/jgs-archi-skills. See LICENSE. -->
<!-- SPDX-License-Identifier: MPL-2.0 -->

# archi-implementation-migration

## When to use

Orchestrator-dispatched after View Plan confirmation when the run needs implementation and migration modelling.

## Prerequisites

Archi with the JGS Archi Bridge MCP (see docs/MCP.md). Python 3.10+ for helpers. Follow docs/CREATE_PATH.md. Specialists require View Plan confirmation `approved` before mutations.

Orchestrator-dispatched specialist. Not a primary user entrypoint.

## Purpose

Model the **implementation** concern set: Work packages, deliverables, plateaus, gaps, and migration roadmaps from baseline to target.

Create or reuse elements, relationships, and views through the JGS Archi Bridge MCP after the user approves the View Plan (SPEC-D layer body / OBJ-3).

## Hard rules

1. **Mutations only after View Plan confirmation** (SPEC-D-15 / NG-3). If confirmation is missing, stop with hand-back; no mutating tools.
2. **Orchestrator-dispatched only** (SPEC-02 / SPEC-D-13).
3. **Follow `docs/CREATE_PATH.md`** end to end (inspect-before-create, OBJ-4 coherence/reuse registry, OBJ-5 compliance explain-and-propose via compliance_validate when useful, inventory tools only).
4. **No ArchiMate metamodel table dumps** (NG-4 / SPEC-D-14). Read MCP resources; do not paste catalogs into the skill or chat.
5. **Consume-only** toward jgs-archi-mcp (NG-1). Default endpoint: see `docs/MCP.md`.

## Inputs

From the orchestrator hand-off:

| Field | Required | Notes |
|-------|----------|-------|
| Confirmation status | yes | Must be `approved` |
| Intent summary | yes | Problem, stakeholders, concerns, scope |
| Target viewpoints | yes | Names + abstraction from Trace Table / View Plan |
| Layer scope | yes | This specialist owns **implementation** (and explicit adjacencies only when hand-off says so) |
| Existing model hints | optional | Known element names/IDs to reuse |
| reuse_registry | optional | Run-scoped concept_key → element_id from orchestrator |
| naming_policy | optional | Default title-collapse-v1 |
| Constraints | optional | Naming, folders, exclusions |

## MCP resources (read before non-trivial views)

When Bridge is connected, read as needed:

- `archimate://recipes/index`
- `archimate://recipes/roadmap-migration`
- `archimate://reference/archimate-metamodel.json`
- `archimate://reference/archimate-view-patterns`
- `archimate://reference/archimate-layers`
- `archimate://reference/archimate-relationships`
- `archimate://reference/archimate-specializations`

Offline: state what you would read and continue with plain-language types consistent with inventory policy.

## MCP tools (inventory only)

Typical sequence (names must exist in `docs/mcp/archi-bridge-inventory.json`):

1. Discover & scope: `get-models`, `search-elements`, `search-relationships`, `get-element`, `get-views`, `get-view-contents`, `find-concept-usage`, `get-relationships`, `get-folders`, `get-folder-tree`, `list-specializations`, `get-specialization-usage`
2. Reuse/create elements: `get-or-create-element`, `create-element`, `update-element`, `create-folder`, `move-to-folder`, `create-specialization`
3. Structure & validate: `create-relationship`, `update-relationship`, `create-view`, `add-to-view`, `add-group-to-view`, `arrange-groups`, `layout-within-group`, `detect-hub-elements`, `update-view`, `validate-model`
4. Optional batch: `begin-batch` / `end-batch` / `bulk-mutate` when many safe creates are confirmed (preview large or risky batches with `dryRun: true` first)

Never invent tool names.

## Procedure

### Step 0 — Gate

If confirmation status is not approved: return status `blocked` and stop.

### Step 1 — Orient

1. Restate layer scope and target viewpoints (Project, Migration, Implementation and Migration).
2. Check `get-models` when multiple models may be open; pass `modelId` on model-acting calls whenever 2 or more models are open.
3. Read `archimate://reference/archimate-metamodel.json`, `archimate://recipes/roadmap-migration` (and other recipe/index resources), and `archimate://reference/archimate-specializations` (no table dumps).
4. Search existing model for concepts named in the intent and hand-off, inspect existing profiles with `list-specializations` / `get-specialization-usage`, and inspect `get-folder-tree` so Baseline, Transition, Target, and Migration artefacts stay in distinct subfolders without overwriting existing Baseline concepts or views.

### Step 2 — Element set

For each concept in scope:

1. `search-elements` (and `get-or-create-element` when appropriate).
2. Reuse IDs when the same real-world concept already exists; keep Baseline and Target concepts, folders, and views distinct (never overwrite Baseline elements to model Transition or Target states).
3. Create only when missing; keep names consistent across views.
4. Model explicit multi-plateau progression when scoped: `Baseline`, `Transition`, and `Target` `Plateau`s, `Gap`s between adjacent plateaus, `WorkPackage`s that close each gap, `Deliverable`s, and `ImplementationEvent`s per `archimate://reference/archimate-metamodel.json` (using inline `specialization` or `create-specialization` only when domain stereotypes are warranted). Place plateau and migration artefacts in distinct subfolders (`create-folder` / `move-to-folder`) when needed.
5. Set the first documentation line to `Evidence: stated | inferred | existing - <source>` (CP-G4), and record plateau boundary assumptions where relevant. Do not write a bare Rationale for an inferred why.
6. Preview large or risky element batches with `dryRun: true` before committing.

### Step 3 — Relationships

1. Connect elements with `create-relationship`, passing `documentation` directly on create (and optional `specialization` / `dryRun`; use `update-relationship` for later edits). Set `associationDirected` on directional Association when applicable and never send a mismatched semantic attribute.
2. Following `archimate://recipes/roadmap-migration`, connect each `Gap` with `AssociationRelationship` to the two adjacent `Plateau`s it sits between, connect `WorkPackage` / `Deliverable` to the `Plateau` it brings about with `RealizationRelationship`, and express sub-work-packages, sub-deliverables, and `ImplementationEvent` groupings via structural containment (`CompositionRelationship` / `AggregationRelationship`) without cluttering the roadmap view with redundant nesting arrows.
3. Before each edge, confirm source/target types against `archimate://reference/archimate-metamodel.json` or `archimate://reference/archimate-relationships` when unsure.
4. On illegal combination: explain, propose compliant alternative, do **not** silent-apply.

### Step 4 — Views

1. `create-view` (prefer `implementation_migration` or omit `viewpoint` if rejected per `archimate://recipes/roadmap-migration`) or update an existing confirmed view; keep Baseline and Target views separate.
2. For migration roadmaps, use the two-band `Grouping` choreography from `archimate://recipes/roadmap-migration`: create `"Plateaus & Gaps"` (top band) and `"Work packages"` (bottom band) with `add-group-to-view`, stack them via `arrange-groups` (`arrangement: "column"`, `direction: "vertical"`, never `"tree"` or `"topology"`), `add-to-view` Plateaus and Gaps left to right chronologically inside `"Plateaus & Gaps"`, `add-to-view` work packages inside `"Work packages"` with sub-work-packages, sub-deliverables, and `ImplementationEvent`s nested via `parentViewObjectId`, and arrange each band with `layout-within-group` (`"row"`).
3. Draw `Gap` `AssociationRelationship`s and `Plateau` `RealizationRelationship`s on the view (relying on `parentViewObjectId` nesting for composition/aggregation containment), run `detect-hub-elements`, and pass any high-fan-in `Plateau` resize hint to archi-layout in `Next specialist hint`.
4. Do not clear unrelated user content unless the hand-off explicitly requests a rebuild of that view.

### Step 5 — Self-check

1. Every created element appears in at least one intended view (or is justified as shared structure).
2. Naming consistent; duplicates minimised.
3. When Bridge is connected, run `validate-model` (scoped to `viewId` / `viewpoint`) to check legality, conformance, semantic attributes, and orphans. Optional offline compliance: build a small model-slice JSON and run `python helpers/compliance_validate.py slice.json` (or thin `compliance_checklist.py`); hand back findings with problem + proposed alternative — never silent-apply.

### Step 6 — Hand-back

Return the CREATE_PATH payload: status, views touched, elements/relationships created or reused, compliance notes, open questions, confirmation assumption.

## Output template

```markdown
## Specialist Result: archi-implementation-migration

**Status:** completed | blocked | needs-user
**Confirmation:** approved (assumed from hand-off)

### Views touched
- …

### Elements and relationships
| Action | Name | Type/kind | ID (if known) |
|--------|------|-----------|---------------|
| reused/created | … | … | … |

### Compliance notes
- none | …

### Open questions
- …

### Candidate disposition
| Candidate | Disposition | Target | Reason |
|-----------|-------------|--------|--------|
| … | captured \| folded \| needs-user \| out-of-scope | element @ view, or parent | one line |

### Next specialist hint
- …
```

## Return to orchestrator

1. Specialist Result markdown
2. IDs needed by downstream specialists (traceability, layout, documentation)
3. Explicit statement that work stayed inside confirmed scope
4. Candidate disposition table (every hand-off candidate; validate with `python helpers/disposition.py` when a file artifact exists)

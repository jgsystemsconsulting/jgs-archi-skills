---
name: archi-traceability
description: "Cross-layer traceability specialist; orchestrator-dispatched. Creates explicit traces and reports gaps after View Plan confirmation."
---
<!-- Copyright (c) 2026 JG Systems Consulting Ltd. Source: https://github.com/jgsystemsconsulting/jgs-archi-skills. See LICENSE. -->
<!-- SPDX-License-Identifier: MPL-2.0 -->

# archi-traceability

## When to use

Orchestrator-dispatched after View Plan confirmation when cross-layer traces must be created or gaps reported.

## Prerequisites

Archi with the JGS Archi Bridge MCP (see docs/MCP.md). Python 3.10+ for helpers. Follow docs/CREATE_PATH.md. Specialists require View Plan confirmation `approved` before mutations.

Orchestrator-dispatched specialist. Not a primary user entrypoint.

## Purpose

Establish explicit cross-layer traces across the full 6-tier vertical chain (`Motivation -> Strategy -> Business -> Application -> Technology/Physical -> Implementation & Migration`) via MCP relationships, audit `visualNesting` and direct versus derived edge duplication, and report missing or duplicated links as gaps (SPEC-D-08 / OBJ-3).

## Hard rules

1. **Mutations only after View Plan confirmation** (SPEC-D-15 / NG-3).
2. **Orchestrator-dispatched only** (SPEC-02 / SPEC-D-13).
3. **Follow `docs/CREATE_PATH.md`** (OBJ-4 coherence + OBJ-5 compliance explain-and-propose).
4. **No ArchiMate metamodel table dumps** (NG-4).
5. Prefer relating existing elements; create relationship-only structure unless hand-off authorizes new bridging elements.
6. Optional offline: `python helpers/compliance_validate.py slice.json` on proposed/created edges; never silent-apply illegal combos.

## Inputs

| Field | Required | Notes |
|-------|----------|-------|
| Confirmation status | yes | approved |
| Intent summary | yes | |
| Layer element IDs/names | yes | From prior specialists or model search |
| Trace policy | optional | Required chain hops; critical paths |

## MCP resources

- `archimate://recipes/index`
- `archimate://reference/archimate-metamodel.json`
- `archimate://reference/archimate-relationships`
- `archimate://reference/archimate-layers`
- `archimate://reference/archimate-specializations`
- `archimate://reference/archimate-view-patterns`

## MCP tools

Discover & validate: `get-models`, `search-elements`, `search-relationships`, `get-element`, `get-relationships`, `find-concept-usage`, `get-views`, `get-view-contents`, `list-specializations`, `get-specialization-usage`, `validate-model`  
Relate: `create-relationship`, `update-relationship`, `create-specialization`, `get-or-create-element` (only if hand-off allows bridge elements)  
Authorized refactoring and remediation (user-approved only; `dryRun: true` preview first where supported): `change-element-type`, `change-relationship-type`, `merge-elements`, `remove-from-view`, `delete-relationship`  
Views: `create-view`, `add-to-view` for a traceability/overview view when requested

## Procedure

OBJ-4 coherence: before each create, search existing elements; run `helpers/reuse_inspect.py` on the snapshot when useful; apply `helpers/naming_convention.py` normalize; update run-scoped `reuse_registry`; never auto-merge `ambiguous`. Hand-back must list **reused** vs **created** IDs.


### Step 0 — Gate
Stop if confirmation is not approved.

### Step 1 — Inventory endpoints
Check open models with `get-models` first; pass `modelId` on model-acting calls whenever 2 or more models are open. Search model across all 6 vertical tiers (`Motivation -> Strategy -> Business -> Application -> Technology/Physical -> Implementation & Migration`) for concepts named in the hand-off. Record IDs, and inspect profiles with `list-specializations` / `get-specialization-usage` when needed.

### Step 2 — Expected traces
Build the expected full-chain vertical trace (`Motivation -> Strategy -> Business -> Application -> Technology/Physical -> Implementation & Migration` for the tiers in scope) from the View Plan modelling sequence using `archimate://reference/archimate-metamodel.json` and `archimate://reference/archimate-specializations`.

### Step 3 — Existing edges and visual nesting
1. Use `get-relationships` / `search-relationships` (`fields: "full"`) / `find-concept-usage` to list current links between endpoints across all tiers in scope.
2. Detect direct versus derived edge duplication: flag cases where a direct cross-layer edge coexists redundantly with an explicit intermediate derived chain (or vice versa) without silent deletion (`delete-relationship` requires explicit user authorization).
3. When Bridge is connected, run `validate-model` with `checks: ["visualNesting"]` (or full checks) on target views. Remember `targetId` (child) and `relatedId` (parent) are diagram object IDs (`IDiagramModelArchimateObject`), not model element IDs, and non-ArchiMate containers like `Grouping` reset parent context. Map `targetId` and `relatedId` through `get-view-contents` to model `conceptId`s to verify whether any of the 5 structural backing types (`CompositionRelationship`, `AggregationRelationship`, `AssignmentRelationship`, `RealizationRelationship`, `SpecializationRelationship` in either direction) exists.

### Step 4 — Fill gaps and propose remediation
For each missing hop: propose relationship type from `archimate://reference/archimate-metamodel.json` / `archimate://reference/archimate-relationships`; create with `create-relationship` when on the approved path, passing `documentation` directly on create (plus optional `specialization` / `dryRun`, and `update-relationship` for post-create edits). Set type-conditional semantic attributes when applicable (`accessType` on Access, `influenceStrength` on Influence, `associationDirected` on directional Association) and never send a mismatched semantic attribute. Illegal combo → explain + alternative (COMP-02 / OBJ-5), never silent-apply.

- For `visualNesting` findings: do not auto-create edges or silently delete view objects; propose either a user-authorized backing structural `create-relationship` (citing the mapped `conceptId`s) or un-nesting via `remove-from-view` / re-parenting, and mark unresolved choices as needs-user.
- For direct versus derived edge duplication: record the redundant direct edge and intermediate derived path in `Trace Gap Table` and `Open questions` (needs-user); never call `delete-relationship` without explicit authorization.
- If user-authorized refactoring (`change-element-type`, `change-relationship-type`, `merge-elements`) is needed to repair an existing trace, preview with `dryRun: true` first, run type changes outside `begin-batch`/`end-batch`, sync `idMap`/`relationshipIdMap` in `reuse_registry`, clean `doublePlacements` via `remove-from-view`, and re-check dropped specializations/semantic attributes. When Bridge is connected, run `validate-model` (plus optional `helpers/compliance_validate.py` offline).

- Set the first documentation line to `Evidence: stated | inferred | existing - <source>` (CP-G4). Do not write a bare Rationale for an inferred why.

### Step 5 — Gap report
List untraceable endpoints, broken 6-tier vertical chains, unbacked `visualNesting` pairs (with mapped `conceptId`s), and direct versus derived edge duplications without inventing business meaning or silently deleting edges.

### Step 6 — Optional trace view
If hand-off requests a trace view: create/update view and add traced elements/relationships.

### Step 7 — Hand-back
CREATE_PATH payload plus a Trace Gap Table.

## Output template

```markdown
## Specialist Result: archi-traceability

**Status:** completed | blocked | needs-user

### Traces established
| From | To | Relationship | ID |
|------|----|--------------|----|
| … | … | … | … |

### Trace Gap Table
| Endpoint | Expected hop / finding | Gap reason | Proposed action |
|----------|------------------------|------------|-----------------|
| … | missing hop \| unbacked nesting \| edge duplication | … | add edge \| un-nest \| needs-user |

### Views touched
- …

### Open questions
- …

### Candidate disposition
| Candidate | Disposition | Target | Reason |
|-----------|-------------|--------|--------|
| … | captured \| folded \| needs-user \| out-of-scope | element @ view, or parent | one line |
```

## Return to orchestrator

1. Specialist Result with Trace Gap Table
2. IDs of new relationships
3. Whether critical paths are complete
4. Candidate disposition table (every hand-off candidate; validate with `python helpers/disposition.py` when a file artifact exists)

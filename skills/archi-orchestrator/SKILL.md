---
name: archi-orchestrator
description: "Elicit architectural intent and produce a plain-language ArchiMate view plan via JGS Archi Bridge MCP (user-governed). Trigger: /archi-orchestrator"
argument-hint: "[optional free-text intent]"
---
<!-- Copyright (c) 2026 JG Systems Consulting Ltd. Source: https://github.com/jgsystemsconsulting/jgs-archi-skills. See LICENSE. -->
<!-- SPDX-License-Identifier: MPL-2.0 -->

# archi-orchestrator

## When to use

User-invoked entrypoint for agent-guided ArchiMate work in Archi. Call this when you have architectural intent and need a View Plan before any model mutations.

Starter invoke lines and frozen briefs: `docs/prompts/README.md`.

## Prerequisites

Archi with the JGS Archi Bridge MCP (see docs/MCP.md). Python 3.10+ for helpers. Follow docs/CREATE_PATH.md. Specialists require View Plan confirmation `approved` before mutations.

User-invoked entrypoint for agent-guided architecture work in Archi. You elicit intent, optionally ground on MCP **resources** (read-only), and produce a **plain-language View Plan**. You do **not** create model elements in this skill's happy path.

## Hard rules

1. **User governs scope.** Never silently lock architectural decisions.
2. **No MCP mutations** in this skill until the user explicitly confirms the View Plan. Do not call `create-element`, `create-relationship`, `create-view`, `clone-view`, `bulk-mutate`, `update-element`, `update-relationship`, `delete-element`, or other mutating tools here. Specialists (later) perform creates after confirmation.
3. **Do not copy ArchiMate metamodel tables** into chat or into the plan body. If you need reference material, **read** MCP resources (see below). Offline, say what you would read and continue with plain language.
4. **Consume-only** toward jgs-archi-mcp. Default endpoint: `http://127.0.0.1:18090/mcp` (see `docs/MCP.md`).

## Optional MCP resource reads (inventory-approved)

When the Archi Bridge MCP is connected, you may read:

- `archimate://recipes/index`
- `archimate://reference/archimate-metamodel.json`
- `archimate://reference/archimate-view-patterns`
- `archimate://reference/archimate-layers`
- `archimate://reference/archimate-specializations`

Do not invent other resource URIs.

## Step 1 — Elicit intent (ORCH-01)

Collect plain-language answers for every field below. If the user already supplied some in the invocation args, do not re-ask those; fill gaps only.

| Field | Prompt cue |
|-------|------------|
| Problem | What problem or opportunity are we addressing? |
| Stakeholders | Who cares about the outcome? |
| Concerns | What worries or success criteria do they have? |
| Scope | What is in / out for this modelling pass? |
| Current state | What exists today (systems, processes, constraints)? |
| Target state | What should be true afterward? |
| Expected outcome | What deliverable does the user want from this run (views, decisions, migration path, …)? |

- **Multi-plateau lifecycle runs:** When intent spans Baseline, Transition, Target, Gap, and Migration deliverables, elicit plateau boundaries and keep Baseline and Target concepts, folders, and views distinct (never overwrite Baseline).
- **Brownfield Change / Refactor runs:** When working on an existing model, read-only discovery (`get-models`, `search-elements`, `get-views`, `get-view-contents`) is allowed before the View Plan to build an inventory snapshot and run `python helpers/nl_change_impact.py` (producing `affected_views`, `affected_elements`, `regenerate_scope`, and `must_reuse_element_ids`) so impact and reuse constraints inform the View Plan.

## Step 1b: Classify the stop rule

Remaining args is the raw invoke text after `/archi-orchestrator`. Prefixes match at the start of that string. Elicit still reads the same text for the seven fields.

Two stop rules. The user does not have to name a mode.

- named-deliverable (default): named views or layers exist, MUST NOT holds, then stop.
- outcome-until: keep in-scope specialists until the signed pass checks are true on the model, then stop.

Signals for named-deliverable: `only`, `just`, `this view`, `do not add`, a view list, a single layer, a named artifact (`capability map`, `relayout`, `plateaus and work packages`).

Signals for outcome-until: `until`, `so that`, `we need to be able to`, success criteria with no view list.

Procedure:

1. If remaining args start with `only:` or `just:`, lock named-deliverable.
2. Else if remaining args start with `until:` or `goal:`, lock outcome-until.
3. Else if both a named deliverable and an outcome are present, lock named-deliverable. The named job is the work. The outcome is the why.
4. Else if only named-deliverable signals, lock that.
5. Else if only outcome-until signals, lock that.
6. Else if neither is clear, ask one question, then lock. Example: "Stop when the capability map exists, or keep going until finance and ops can trace quote to cash on the model?"
7. If still unset after that, default named-deliverable. Over-run is the failure this product already forbids.

Do not invent a `/archi-orchestrator-goal` trigger. Do not keep mining extra MUST NOT items after the plan is approved unless the user revises the plan.

## Step 2 — Draft the View Plan (ORCH-02, ORCH-03)

Write a markdown View Plan with **exactly** these H2 headings (schema-checked):

```markdown
## Intent Summary
## Stakeholders and Concerns
## Proposed Viewpoints
## Layers Involved
## Modelling Sequence
## Dependencies
## Validation Points
## Done When
## Open Questions for User
## Confirmation Gate
```

### Section guidance

- **Intent Summary** — 3–6 sentences restating problem, scope, outcome in the user's words.
- **Stakeholders and Concerns** — bullets pairing people/roles with concerns.
- **Proposed Viewpoints** — each bullet: viewpoint name; purpose in plain language; stakeholders served; abstraction level as overview / coherence / detail. Prefer standard ArchiMate viewpoint names when they fit; if inventing an organisation-specific viewpoint, say so and keep it compliant (no illegal element mixes). Trace each choice to stakeholder + concern + purpose.
- **Layers Involved** — plain language first (e.g. "business processes and the applications that support them"); optional ArchiMate layer name in parentheses.
- **Modelling Sequence** — numbered steps a modeller would follow; name future specialist responsibilities in plain words (motivation, business, application, …) without requiring the user to invoke them. For multi-plateau runs, separate Baseline and Target modelling before roadmap/migration; for brownfield refactors, sequence impact planning, `dryRun: true` preview, safe in-place refactoring, and post-refactor validation before layout and documentation.
- **Dependencies** — what must be true before later steps (data, decisions, existing model content).
- **Validation Points** — how we will know the model is good enough (questions answered, checks to run), including house-style checks (names, descriptions, folders) per docs/MODELLING_CONVENTIONS.md, live `validate-model` (including `visualNesting`), and direct versus derived edge duplication checks when cross-layer tracing runs.
- **Done When:** stop rule token, pass checks, and MUST NOT. Approving the plan approves this section.
  - **Stop rule:** exactly named-deliverable or outcome-until on its own line. Next line: one sentence in the user's words so they can reject the classification.
  - **Pass checks:** observable on the model or the run, not "agent cannot think of more". Named-deliverable: the named views exist, MUST NOT holds. Outcome-until: the signed outcome is visible on those views.
  - **MUST NOT:** the out-scope and the do-not, front-loaded. Derive once from invoke plus scope-out. Missing MUST NOT fails the schema.
- **Open Questions for User** — unresolved decisions; never hide them.
- **Confirmation Gate** — explicit text that **no model creates/updates run until the user approves** this plan (approve / revise / abort). Approving the plan approves the Done When section.

Keep the main plan free of element-type catalogs. If technical type hints help a later agent, put them only under optional:

```markdown
## Appendix: Technical Hints
```

## Step 2b — Ground viewpoints (VSEL-08..10 / OBJ-2)

After drafting **Proposed Viewpoints**, dispatch the orchestrator-only specialist **archi-viewpoint-select** (do not ask the user to invoke it):

1. Pass normalized intent axes (stakeholders, concerns, purpose, abstraction) and the draft viewpoint bullets.
2. Specialist returns a schema-valid **Viewpoint Trace Table** (plus org-specific proposals and rejected alternatives). No MCP mutations on this path.
3. Reconcile **Proposed Viewpoints** so names and abstraction levels **match the Trace Table** (VSEL-09). Prefer Trace Table order when conflicts arise.
4. Optionally attach the Trace Table under:

```markdown
## Appendix: Viewpoint Trace
```

5. If the specialist proposed organisation-specific viewpoints, surface them under **Open Questions for User** until the user accepts or revises them (NG-3).
6. Offline helper the specialist may run: `python helpers/viewpoint_selection_matrix.py`; validate traces with `python helpers/viewpoint_trace_schema.py`.

Then continue to schema check of the View Plan itself.

## Step 3 — Schema check

If the plan is written to a file, run:

```bash
python helpers/view_plan_schema.py path/to/view-plan.md
```

Fix headings and Done When body until exit 0. For chat-only drafts, self-check the ten required H2 titles plus the Done When labels (Stop rule, Pass checks, MUST NOT).

## Step 4 — Confirmation (ORCH-04)

Present the View Plan and stop. Ask the user to **approve**, **revise** (with notes), or **abort**.

- On **revise**: update the plan and re-check schema; do not mutate the Archi model.
- On **abort**: stop cleanly; summarize what was learned; no MCP mutations.
- On **approve**: state that modelling may proceed via specialist skills in a later step/phase; still do not mutate inside this skill unless a future version of this skill explicitly adds a post-confirm specialist dispatch section approved by the roadmap.



## Step 5 — Post-confirm specialist dispatch (SPEC-D-16, SPEC-D-17)

After the user **approves** the View Plan (Step 4), modelling may proceed via orchestrator-dispatched specialists. The orchestrator still does not need to mutate inside this skill; it **hands off** with a standard payload and a default order.

### Hand-off payload (required fields)

| Field | Content |
|-------|---------|
| confirmation_status | `approved` |
| intent_summary | From View Plan Intent Summary + elicit output |
| stakeholders_concerns | From View Plan |
| viewpoints | Names + abstraction levels (must match Trace Table) |
| layers_in_scope | From View Plan Layers Involved |
| modelling_sequence | Numbered steps from View Plan |
| reuse_constraints | Prefer existing IDs; naming notes |
| reuse_registry | Run-scoped map concept_key → element_id (OBJ-4); seed empty or from prior specialists |
| naming_policy | Policy id (default title-collapse-v1) + optional overrides |
| open_questions | Still unresolved items (user-visible) |
| target_views | Optional known view names |
| stop_rule | named-deliverable or outcome-until from Done When |
| pass_checks | bullets from Done When |
| must_not | bullets from Done When |

### Default specialist order (decision rules)

Skip specialists whose layer/concern is out of confirmed scope.

Evaluate pass checks and MUST NOT after each specialist returns, then again after the close path. A full plan-order pass is complete when every in-scope specialist has been dispatched once (out-of-scope specialists are skipped, not counted). Exit the dispatch loop when any of these is true:

1. Every pass check holds and every MUST NOT still holds.
2. A needs-user item is an architectural decision only the user can make. Surface it. Do not invent the answer. The user governs unresolved architectural decisions.
3. User aborts. Skip the close path and the draft checkpoint.
4. One full plan-order pass plus the close path has run, and a pass check still fails or a MUST NOT was violated. Stop and surface the unmet items. Do not re-dispatch specialists.

Then run the close path that is already in scope (trace if two layers ran, QA, layout, documentation) unless a MUST NOT forbids that specialist (`do not add elements` still allows layout and QA). Exit 4 already includes the close path; do not run it twice. End at the CP-G7 draft checkpoint. Outcome-until does not skip the draft checkpoint and does not keep adding layers after the signed checks.

1. archi-elicit — only if intent fields still incomplete
2. archi-viewpoint-select — already done in Step 2b; re-run only if viewpoints change after approval notes
3. archi-motivation — if motivation/strategy drivers in scope
4. archi-capability-strategy — if capability/strategy in scope
5. archi-business — if business layer in scope
6. archi-application — if application layer in scope
7. archi-technology-physical — if technology/physical in scope
8. archi-implementation-migration — if roadmap/migration in scope
9. archi-traceability — after at least two layer specialists (or when cross-layer traces requested)
10. archi-model-qa — after structural creates; before final layout freeze preferred
11. archi-layout — after content stable on target views
12. archi-documentation — last: rationale + completion summary

Parallelism: independent layer specialists may run in parallel when the modelling sequence has no dependency; traceability waits on their IDs.

### Lifecycle and brownfield orchestration modes

- **Multi-plateau lifecycle (Baseline to Target to Gap to Migration):** Keep Baseline and Target concepts, folders, and views distinct without overwriting Baseline; dispatch relevant layer specialists first, then archi-implementation-migration (`archimate://recipes/roadmap-migration` with `Plateau`, `Gap`, `WorkPackage`, `Deliverable`, `ImplementationEvent`), archi-traceability (full 6-tier chain audit), archi-model-qa, archi-layout, and archi-documentation (recording plateau assumptions, gap closures, and baseline vs target deltas).
- **Brownfield Change / Refactor (in-place):** Require discovery (`get-models`, `search-elements`, `get-views`, `get-view-contents`), deterministic `helpers/nl_change_impact.py` impact planning (`affected_views`, `affected_elements`, `must_reuse_element_ids`), explicit user confirmation, and `dryRun: true` preview before mutating. Execute `change-element-type` / `change-relationship-type` outside `begin-batch`/`end-batch`, run `merge-elements` on same-type elements outside batch or strictly last before `end-batch` (`BatchClosingCommand`), sync `reuse_registry` with `idMap`/`relationshipIdMap`, clean `doublePlacements` with `remove-from-view`, re-check dropped specializations/figures/semantic attributes, run post-refactor `validate-model`, and capture rationale deltas via archi-documentation.

### Shared contract

Every mutating specialist must follow `docs/CREATE_PATH.md` including multi-model scoping (`get-models` at run start; pass `modelId` when 2+ models are open), `dryRun: true` preview before large/destructive batches or authorized refactoring (`change-element-type`, `change-relationship-type`, `merge-elements`), direct `documentation` on `create-relationship` with type-conditional semantic attributes (`accessType`, `influenceStrength`, `associationDirected`), `IProfile` specializations (`archimate://reference/archimate-specializations`), the OBJ-4 coherence section (reuse registry, naming policy, no silent ambiguous merge), the OBJ-5 compliance section (live `validate-model` + `archimate://reference/archimate-metamodel.json`; explain-and-propose; never silent-apply), and the OBJ-6 rationale / NL-change / completion-summary section. House style: `docs/MODELLING_CONVENTIONS.md` with offline assists `helpers/docs_coverage.py`, `helpers/naming_convention.py` (including aspect-hints), `helpers/folder_convention.py`. Other offline assists: `helpers/reuse_inspect.py`, `helpers/compliance_validate.py`, `helpers/rationale_schema.py`, `helpers/nl_change_impact.py`, `helpers/completion_summary_schema.py`. Inventory tools only. No ArchiMate table dumps (NG-4). User remains governor (NG-3).

### Compliance findings (OBJ-5)

After the model-qa specialist (or a specialist self-check), consume compliance findings in the run summary:

- Carry forward finding count and any **needs-user** items (illegal types/edges, abstraction or naming conflicts).
- Do not invent mutating tools to auto-fix; surface alternatives and wait for user/orchestrator choice.
- Optional hand-off field: `compliance_findings` (list of `{check_id, object_refs, problem, proposed_alternative}`).

### Documentation and NL-change loop (OBJ-6)

After modelling content is stable (typically after layout), dispatch the documentation specialist (archi-documentation) last:

- Consume its **completion summary** (Views Touched, Decisions, Open Questions, Confirmation Status, Specialists Run, Deliberately Deferred, Improve Next) and schema validation status.
- If the user requests natural-language changes or brownfield refactoring: run the documentation NL path (impact plan via `nl_change_impact` covering `affected_views`, `affected_elements`, and `must_reuse_element_ids` → user confirm → `dryRun: true` preview for in-place refactors → regenerate or refactor with must-reuse IDs and post-refactor `validate-model` → rationale deltas). Do not invent new mutating tools; reuse layer/QA/traceability/layout specialists for confirmed scope only.
- Optional hand-off fields: `completion_summary`, `rationale_validation`, `nl_change_impact`.

### Completion

End the first generation at a **draft checkpoint** (CP-G7). After the documentation specialist returns a valid completion summary, stop and ask the user to confirm, deepen (pick from Improve Next / Deliberately Deferred), or stop. Do not present the model as finished. The signed Done When checks are the run exit; Improve Next stays the deepen door.

Decide-and-log by default. Ask only when the choice is costly to reverse, evidence is missing, and a wrong guess wastes significant work. More than about five open questions means under-deciding; log the reversible ones and continue.

When live MCP is unavailable, say so and continue offline with the View Plan only.

## Completion summary (when stopping)

Always end with:

1. Path or paste of the View Plan
2. Confirmation status (pending / approved / aborted)
3. Compliance/QA outcome (pass, findings pending user, or blocked) when model-qa ran
4. Documentation outcome: completion summary (or path), including Deliberately Deferred and Improve Next, rationale validation status, NL-change impact if any
5. Next recommended action (revise plan, approve, resolve compliance findings, NL-change regenerate, or stop)

## Upstream feedback (pack defects only)

After a blocked step, or after the draft checkpoint, consider a pack or MCP-contract hole. Clean runs stay quiet. Specialists may flag a skill-gap or mcp-gap up to you. They never file.

### Origin vs local

Offer GitHub only if any user would hit this, and the fix belongs in shipped skill text, a helper, or the MCP contract. Say nothing about GitHub for their model, org, install, governance no, or ops (bridge down, wrong model). If you cannot state the gap without their nouns, stay silent.

### Classify

- skill-gap or bug: issues_repo jgsystemsconsulting/jgs-archi-skills
- mcp-gap: issues_repo jgsystemsconsulting/jgs-archi-mcp
- Ambiguous: skills repo, label needs-triage, one sentence on why it might be the bridge

Cap: one suggestion per distinct agnostic gap. Max two per session unless they invoked jgs-upstream-feedback. After no, do not ask again for that gap.

### Suggest then dispatch

One or two lines: what failed, that this is about the pack not the model. Show the redacted title and body (skill-meta only). Ask:

Raise this against <issues_repo>?

On yes, dispatch jgs-upstream-feedback with kind, issues_repo, title, body (the skill-meta template, filled), labels (skill-improvement for skill-gap, bug for bug, omit or needs-triage when ambiguous), allow_pr false, already_approved true. Do not offer a PR here. The filer must not ask again.

On edit: revise the draft, show it again, dispatch only on a later yes (already_approved true only after that yes).

On no, continue or stop.

Late door: user may invoke jgs-upstream-feedback themselves.

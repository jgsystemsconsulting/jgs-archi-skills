<!-- Copyright (c) 2026 JG Systems Consulting Ltd. Source: https://github.com/jgsystemsconsulting/jgs-archi-skills. See LICENSE. -->
<!-- SPDX-License-Identifier: MPL-2.0 -->

# Live MCP smoke runbook

## What this is

A live end-to-end smoke of the skill-suite contract against a running JGS
Archi Bridge (v1.1.0 release, bundle `net.vheerden.archi.mcp_1.10.0`: 74 tools,
15 resources, ArchiMate 3.2 metamodel). It exercises all 12 specialist roles across all 6 ArchiMate domain
layers: elicitation and viewpoint selection, motivation, capability/strategy,
business, application, technology/physical with visual nesting,
implementation/migration two-band Grouping roadmap, cross-layer traceability,
model QA (`validate-model`, `dryRun`, `change-element-type`, `merge-elements`),
layout and note placement, documentation helpers, and PNG export. The smoke is
opt-in and manual; `python -m unittest discover` never runs it. Exit 0 means
every step passed. This runbook is the only public artifact of a run.

## Prerequisites

- Archi 5.7+ with the JGS Archi Bridge plugin installed.
- MCP server started inside Archi: MCP Server > Start MCP Server, endpoint
  `http://127.0.0.1:18090/mcp`.
- Python 3.10+ (standard library only).

## Scratch model

Create a model named exactly `JGS Skills Live Smoke` and save it to disk
(or open the scratch seed `live-smoke-out/JGS-Skills-Live-Smoke.archimate` via
`File -> Open Model...`). The script calls `get-models` to resolve the exact
`modelId` for `JGS Skills Live Smoke`, passes `modelId` on every addressable
tool call, and refuses to run if that model is not open, so a wrong name or
missing scratch model fails fast without mutating any co-open model.

Note on `export-view`: the `export-view` tool schema does not accept a
`modelId` parameter and exports by `viewId` from the active/bound model.
Ensure `JGS Skills Live Smoke` is opened via `File -> Open Model...` before
running when multiple models are open in Archi.

## The Ctrl+N footgun (MODEL_OPENED)

The bridge binds to the model that fired `MODEL_OPENED` last, or to the first
open model at server start. A model created in-session with Ctrl+N never
fires that event. Symptom: the smoke exits non-zero on the model-name guard
even though the scratch model looks active, because the bridge is still
targeting a different open model.

Fix: save the scratch model, close it, and reopen it so `MODEL_OPENED`
fires. Then confirm the binding before running.

## Approval Mode

Two supported paths:

1. Leave Approval Mode on and grant each mutation from the Pending Approvals
   dock as the run proceeds.
2. Turn Approval Mode off for the scratch run, then turn it back on
   afterwards.

Either way, finish the run with Approval Mode restored.

## Run

```bash
python tests/live_mcp_smoke.py
```

Optional: `--evidence-dir DIR` overrides the default evidence directory
`live-smoke-out/`. Outputs include `intent.json`, `view-plan.md`,
`viewpoint-trace.md`, `live-slice.json`, `inventory.json`, `rationale.md`,
`completion-summary.md`, `transcript.json`, and two exported view PNGs in the
evidence directory. The default directory is gitignored.

## Recorded live run summary (2026-12-17)

- **Endpoint & contract:** `JGS Archi Bridge v1.1.0`, `74` tools, `15`
  resources, `archimate://reference/archimate-metamodel.json` with
  `archimateStandard == "3.2"`.
- **Model scoping:** Resolved `JGS Skills Live Smoke` (`modelId` passed on all
  addressable calls); three co-open `jgs-archi-skills-we` models remained
  untouched (`dirty: false`).
- **Views & layout:** Exported `Live Smoke - Cross-Layer Architecture`
  (`25801` bytes, `19` elements, `19` connections, `0` overlaps, `0` edge
  crossings, `visualNesting` verified) and `Live Smoke - Migration Roadmap`
  (`10138` bytes, two-band `Grouping` layout, `8` elements, `6` connections,
  `0` overlaps, `0` edge crossings).
- **QA & helpers:** `validate-model` returned `0` errors across all 5 checks;
  `dryRun`, `change-element-type`, `merge-elements`, and all 7 offline helpers
  (`viewpoint_selection_matrix.py`, `view_plan_schema.py`,
  `viewpoint_trace_schema.py`, `compliance_validate.py`, `docs_coverage.py`,
  `rationale_schema.py`, `completion_summary_schema.py`) passed with exit `0`.

## If it fails

| Symptom | Cause | Fix |
|---------|-------|-----|
| Connection refused | MCP server not started | In Archi: MCP Server > Start MCP Server, then run again |
| Non-zero exit on the model-name guard | Wrong active model, or an unbound Ctrl+N model | Reopen the saved scratch model (see the footgun above); the guard message names the model it found |
| Steps stall or fail on timeout | Mutation approvals never granted | Grant from the Pending Approvals dock, or toggle Approval Mode off for the run |

The model-name guard is the intended fast failure. When in doubt, read its
message first.

## Evidence policy

Recorded runs and captured slices stay local. The default paths
(`live-smoke-out/`, `docs/evidence/`) are gitignored and must stay that way.
A custom `--evidence-dir` is not covered by .gitignore; do not commit it.
This runbook is the only public artifact of a smoke run.

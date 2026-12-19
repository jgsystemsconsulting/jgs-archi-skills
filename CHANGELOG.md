<!-- Copyright (c) 2026 JG Systems Consulting Ltd. Source: https://github.com/jgsystemsconsulting/jgs-archi-skills. See LICENSE. -->
<!-- SPDX-License-Identifier: MPL-2.0 -->

# Changelog

Single-source history for jgs-archi-skills. Tags are three-component semver
(`vMAJOR.MINOR.PATCH`).

## [Unreleased]

## [1.1.0] - 2026-12-18

- O6 public sites parity: aligned Bridge `v1.1.0` (`74` tools, `15` resources,
  ArchiMate `3.2` metamodel oracle, `validate-model`, `dryRun`), `14`-skill
  inventory, `25` viewpoints, bidirectional cross-repo and GitHub Pages links,
  Target/Migration and Brownfield replay links, and Moorfield Range Phase C
  (`docs/moorfield.html`) across `jgs-archi-skills`, `jgs-archi-skills-we`, and
  `jgs-archi-mcp-public-site`.
- O5 live E2E verification: upgraded `tests/live_mcp_smoke.py` to exercise all
  12 specialist roles across all 6 ArchiMate 3.2 layers against the live JGS
  Archi Bridge (74 tools, 15 resources, explicit `modelId` scoping via
  `get-models`, `visualNesting`, two-band `Grouping` roadmap, `validate-model`
  0-error gate, `dryRun`, `change-element-type`, `merge-elements`,
  `add-note-to-view`, `update-view`, PNG export, and all 7 offline helper
  gates), added offline unit tests in `tests/test_live_mcp_smoke.py`, and
  recorded the 2026-12-17 live run in `docs/live-mcp-smoke.md`.

- O3 lifecycle orchestration: multi-plateau Baseline-to-Target-to-Gap-to-Migration
  orchestration across `archi-orchestrator`, `archi-implementation-migration`
  (`archimate://recipes/roadmap-migration` two-band `Grouping` choreography,
  `Plateau`/`Gap`/`WorkPackage`/`Deliverable`/`ImplementationEvent` progression,
  and Baseline preservation), `archi-documentation` (plateau assumptions and
  baseline-vs-target rationale deltas), and `docs/CREATE_PATH.md`.
- Brownfield Change / Refactor workflow: `helpers/nl_change_impact.py` extended
  with backwards-compatible element-level matching (`affected_elements` and
  `view_ids` propagation to `affected_views`), paired with deterministic
  discovery, `dryRun: true` preview, batch-rule enforcement (`BATCH_ALREADY_ACTIVE`,
  `BatchClosingCommand`), `idMap`/`relationshipIdMap` sync, `doublePlacements`
  cleanup via `remove-from-view`, post-refactor `validate-model`, and refactor
  lineage capture.
- Full-chain traceability (`Motivation -> Strategy -> Business -> Application ->
  Technology/Physical -> Implementation & Migration`), `visualNesting` diagram
  object (`targetId`/`relatedId`) to `conceptId` mapping (with `Grouping` reset
  awareness), and direct-vs-derived edge duplication explain-and-propose checks
  in `archi-traceability`, `archi-model-qa`, and `docs/CREATE_PATH.md`.
- ArchiMate 3.2 and JGS Archi Bridge v1.1.0 alignment (bundle symbolic name
  `net.vheerden.archi.mcp_1.10.0`): MCP inventory and documentation updated to
  74 tools and 15 resources (`get-models`,
  `validate-model`, `change-element-type`, `change-relationship-type`,
  `merge-elements`, and `archimate://reference/archimate-metamodel.json`).
- Viewpoint selection matrix expanded from 12 to all 25 ArchiMate 3.2
  Appendix C / Archi viewpoints with `archi_id` mapping and canonical
  `overview` / `coherence` / `detail` abstraction tags (`mixed` and `both`
  retained as aliases).
- Shared modelling contract and specialists updated for live `validate-model`
  and `archimate-metamodel.json` conformance, direct `documentation` on
  `create-relationship`, type-conditional semantic attributes (`accessType`,
  `influenceStrength`, `associationDirected`), `IProfile` specializations,
  `dryRun` previews, multi-model `modelId` scoping, authorized refactoring
  tools, and accurate Capability / ValueStream cross-mapping legality.
- Papers and adoption pack lands in the tracked tree: `docs/papers/` markdown
  set, `docs/papers/landing.md`, both IEEE PDFs, both TeX sources, `soam.bib`,
  and the two build scripts, so README and companion links resolve on GitHub.
- `docs/papers/ieee/build.sh` and `build-long.sh` now call `pdflatex` and
  `bibtex` from PATH; the machine-local MiKTeX absolute paths are gone.
- TeX debris (`*.aux`, `*.bbl`, `*.blg`, `*.log`, `*.out` under
  `docs/papers/ieee/`), the `_preview/` scratch directory, both dated preview
  PDFs, and `docs/images/drafts/` are gitignored; the `soam-workshop.md`
  leftover and the internal FCL triage log are deleted, and the pack README
  drops the workshop link.
- `docs/papers/why-soam.md` honesty edit is now tracked: invoice-to-cash is
  first-contact only, the IEEE walks are the mill and the range, the TMS
  starter stays unexecuted.

## [1.0.2] - 2026-12-11

Accuracy and robustness pass over the pack and companion site, ahead of
public launch. No skill behaviour changes.

- Site: `why-soam.html` body version strings corrected to the current
  release; OpenClaw added to the Agents host grid; images constrained to
  container width (`site.css`).
- Release gates: site-version checks in `scripts/check_release.py` and CI
  now scan every `docs/*.html` page, not just `index.html`; malformed
  plugin JSON reports a mismatch instead of a traceback.
- Installer: empty or nonexistent `--skills-root` (and an unknown
  `--agent` combined with it) exits non-zero; dangling-symlink
  destinations refuse cleanly; Cursor installs no longer overwrite a
  hand-written `.mdc` file; `install.sh`/`install.ps1` no longer select
  the Windows `python3` Store stub over a real `python`.
- Helpers: stdin read as UTF-8 (no cp1252 crash or mojibake); wrong-shape
  JSON input returns a clean usage error; outline validators merge
  duplicate headings (empty duplicate), compliance checklist accepts
  numeric `1` from JSON; `SKILLS.md` index matches frontmatter, and the
  duplicate MCP resource listing in `archi-capability-strategy` is removed.
- Untracked npm-init `package.json` scaffold deleted; PR template added.

## [1.0.1] - 2026-09-08

The orchestrator now has a goal path. Same `/archi-orchestrator`. Start the
invoke with `goal:` or `until:` to lock outcome-until: keep going until the
signed outcome is visible on the model. Named deliverable stays the default.
Landing How you ask and skill-usage document both stop rules. Prompt card p15
is the copy-paste `until:` job.

- Done When on the View Plan: named-deliverable or outcome-until, signed pass
  checks, and MUST NOT. Approve signs the exit.
- Companion mill walk page (`docs/hatherley.html`) with five Hatherley Plate
  view exports. Author-run frozen brief. Refuse at the View Plan gate is the
  method.
- Companion GitHub Pages hub (altitudes, agents, how you ask, why, eval,
  examples, install) plus a six-layer guide written for a technology architect
- Hub names every install host (ZCode, Claude Code, Cursor, Gemini CLI,
  OpenAI Codex, GitHub Copilot CLI) and points pack feedback plus Discussions
  as the public room
- Companion Engagement page: standup, named viewpoint packages, and
  enablement, with no rate card on the page

## [1.0.0] - 2026-08-31

First public release. Agent-guided ArchiMate viewpoint creation in Archi via
the JGS Archi Bridge MCP.

- Orchestrator plus twelve specialists plus the jgs-upstream-feedback utility
- User-governed View Plan confirmation
- Shared CREATE_PATH contract with run gates CP-G1 through CP-G7, candidate
  disposition ledger, evidence line, layout footguns, draft first generation
- JGS modelling house style (`docs/MODELLING_CONVENTIONS.md`) with optional
  documentation evidence checks, aspect naming hints, and folder-placement
  checks. Language catalogs stay on the Archi Bridge MCP
- Starter prompt pack for `/archi-orchestrator`: 14 frozen use-case cards under
  `docs/prompts/`, schema checker `helpers/prompt_card_schema.py`
- Archify diagrams on Pages: cooperation architecture and modelling-run
  workflow under `docs/diagrams/`
- Offline helpers and unittest suite (stdlib only); live MCP smoke is opt-in
- Release Repo Standard (Base + RR-S): LICENSE, SECURITY.md, installers, host
  manifests, GitHub Pages landing page, CI integrity gate
- Licence-enquiry page linked from the landing page, README, and GitHub
  Release notes
- Paste-ready agent install prompt in the README covering both the Archi
  Bridge MCP and this skill pack. Same text in the Bridge README.

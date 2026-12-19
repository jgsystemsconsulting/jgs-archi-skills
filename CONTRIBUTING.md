<!-- Copyright (c) 2026 JG Systems Consulting Ltd. Source: https://github.com/jgsystemsconsulting/jgs-archi-skills. See LICENSE. -->
<!-- SPDX-License-Identifier: MPL-2.0 -->

# Contributing

This pack is MPL-2.0-licensed. See [LICENSE](LICENSE) for license terms and [TRADEMARKS.md](TRADEMARKS.md) for brand guidelines. Fork it, change skills for your own viewpoints,
and send a pull request if the change belongs upstream.

## Local setup

Python 3.10+, no extra packages.

```bash
python -m unittest discover -s tests -q
python helpers/validate_skill_mcp_refs.py
python scripts/check_release.py
```

`scripts/check_release.py` is the local release gate: required files,
forbidden tracked paths, leak sentinels, Python headers and SPDX, UTF-8 BOM
in parser-critical files, version consistency across the six version-bearing
sources, and SKILL.md frontmatter lint. `.github/workflows/validate.yml`
runs the equivalent checks inline as the CI authority; it reads files only
and never executes repo code. Both content scans skip `.github/`, so a
secret pasted into a workflow file would not trip either gate.

Live MCP checks need Archi plus the JGS Archi Bridge. They are opt-in:
`python tests/live_mcp_smoke.py`. Runbook:
[docs/live-mcp-smoke.md](docs/live-mcp-smoke.md).

## In-session issues

The orchestrator may offer to file an agnostic pack defect. Yes runs
`/jgs-upstream-feedback` as you (gh if logged in, else a pre-filled GitHub URL).
Local model pain is not an upstream issue.

MCP-contract holes file on jgsystemsconsulting/jgs-archi-mcp as issues.
Do not send plugin pull requests from this pack.

Skill pull requests still need a clone of this repo and one concern per PR.

## Pull requests

- One concern per PR.
- Keep skills consume-only toward jgs-archi-mcp. Do not copy ArchiMate
  metamodel tables into `SKILL.md`.
- Content-quality rules live in `docs/MODELLING_CONVENTIONS.md`. Do not fork a
  second naming chapter inside a specialist SKILL.md.
- User still governs architectural decisions.
- Match existing helper style: stdlib only.
- `skills/archi-viewpoint-select/SKILL.md` is digest-frozen; if you must
  change it, update `FROZEN` in `tests/test_specialist_contract.py`.
- New orchestrator shortcuts go in `docs/prompts/` as `pNN-slug.md` with the
  headings `helpers/prompt_card_schema.py` requires. Run
  `python helpers/prompt_card_schema.py docs/prompts` and
  `python -m unittest tests.test_prompt_catalog -q`.

## Licence on contributions

Under MPL-2.0, distributed modifications to existing files must remain under
MPL-2.0. By opening a pull request you license your contribution under MPL-2.0
in LICENSE, confirm you have the right to do so, and include a `Signed-off-by:`
line on commits (Developer Certificate of Origin).

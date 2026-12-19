## Summary

One concern. Link the issue if there is one.

## Type

- [ ] Skill
- [ ] Helper / tests
- [ ] Docs
- [ ] Installer
- [ ] Prompt card (`docs/prompts/pNN-*.md`)

## Checklist

- [ ] One concern only.
- [ ] Skills stay consume-only toward jgs-archi-mcp. No ArchiMate metamodel tables copied into `SKILL.md`.
- [ ] No second naming chapter in a specialist skill. Conventions stay in `docs/MODELLING_CONVENTIONS.md`.
- [ ] Helpers remain Python stdlib only.
- [ ] `skills/archi-viewpoint-select/SKILL.md` unchanged, or `FROZEN` in `tests/test_specialist_contract.py` updated.
- [ ] No new prompt card, or the card has the headings `helpers/prompt_card_schema.py` requires.
- [ ] This PR contains no model content, tokens, keys, or credentials.
- [ ] I have the right to license this contribution under the repo licence (MPL-2.0, see LICENSE) and commits include `Signed-off-by:` (DCO).

## Tests run

- [ ] `python -m unittest discover -s tests -q`
- [ ] `python helpers/validate_skill_mcp_refs.py`
- [ ] `python scripts/check_release.py` (if release files changed)

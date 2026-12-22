# Contributing to Inspector G

Thanks for helping make audits better. The most useful contributions are:

1. **Missed checks.** Something a real audit should have caught but the kit did not.
2. **False-alarm patterns.** A finding that was wrong, and how to recognise the safe case.
3. **Stack notes.** How a framework, ORM or provider really behaves (for example, "this ORM scopes queries by tenant automatically when X is set").
4. **Standard updates.** A newer version of OWASP, WCAG, a law or a framework advisory process.

**Never include client code, company names, URLs, secrets or personal data** in an issue or pull request. Describe the pattern only. The `audit-retro` skill drafts issues in this safe form for you.

## Rules for checklist items

- One item = one checkable statement, written so a junior developer understands it.
- Use the next free ID in that section (`FE-XSS-07`, `PRIV-DEL-07`). Never renumber or reuse IDs; old reports point to them. If an item is obsolete, mark it `(retired)` instead of deleting it.
- Name the source (standard, spec, advisory) in the checklist header or in the item.
- Prefer facts that do not go stale. For things that change (versions, advisories, thresholds), tell the auditor to look them up on the day of the audit.
- Do not remove an item because it produced a false alarm; add how to recognise the safe case.
- One owner per topic. If a check belongs to another skill, add it there and leave a pointer: `- OLD-ID (moved to <skill-name> NEW-ID)`. The validator checks that every pointer leads to a real item.

## Before you open a pull request

```
python3 scripts/validate_kit.py     # structure, IDs, manifests
python3 tests/run_tests.py          # helper scripts against fixtures
claude plugin validate .            # if you have Claude Code installed
```
CI runs the first two on every pull request.

If you change a helper script, add or update a planted problem in `tests/fixtures/` and a check in `tests/run_tests.py`.

Bump `version` in `.claude-plugin/plugin.json` and add a line to `CHANGELOG.md` for any release; plugin users only receive updates when the version changes.

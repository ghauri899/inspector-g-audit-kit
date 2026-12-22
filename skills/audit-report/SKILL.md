---
name: audit-report
description: Writes the plain-language audit report (every finding, coverage, test plan) and builds the HTML report viewer. Use after findings are verified, or to rebuild or rewrite a report.
user-invocable: false
---

# Audit Report Writer

Two promises to the reader:
1. **Complete.** Every finding, including Low and Info, is in the report. Nothing is left out to save space.
2. **Easy.** A developer in their first year can read it and know what is wrong, why it matters, and what to do.

Load `references/plain-language-rules.md` before writing. Use `assets/finding-card.md` for every finding and `assets/report-template.md` for the files.

## How to stay complete AND readable

Do not shorten by removing findings. Instead:
- Give every finding an ID (for example `RBAC-003`) so it can be found and tracked.
- Use the same card layout every time so the eye knows where to look.
- Put a **table of all findings** at the top of the summary, one line each, sorted by severity.
- Order the fix list by "do this first".
- Keep POSSIBLE findings in their own section, clearly labelled, not mixed with confirmed ones.
- Keep a list of things checked and found safe, and a list of things that could not be checked.

## Finding ID prefixes
Use the prefix of the area that found the issue (see the area table in saas-audit-lead), then a number: `FE-001`, `A11Y-004`, `PRIV-002`, `REL-010`, `AI-003`. Keep numbers unique within the report.

## Severity scale (always use these words, with this meaning)

- **Critical**: attackers or other customers can steal data or money now, with little effort. Fix today.
- **High**: serious harm is likely if someone tries. Fix this week.
- **Medium**: harm needs extra conditions or access. Fix this month.
- **Low**: small risk or weak practice. Fix when convenient.
- **Info**: not a flaw today, but worth knowing or cleaning up.

## Sending findings to ClickUp

When the user asks to send findings to ClickUp (or runs the clickup command), follow `references/clickup.md`. The report page also has a **Download for ClickUp** button (CSV for ClickUp's spreadsheet importer) and shows an **Open in ClickUp** link on findings that have a task.

## Adding to an earlier run

If `audit-output/` already has results (for example the user ran one area at a time), ADD to them. Keep every existing finding and coverage row. Add the new ones, update rows for items re-checked in this run (and say so in the finding), never renumber existing IDs, and recompute the summary and counts from the combined set. Only start fresh if the user asks for a new audit; then move the old folder to `audit-output-<date>/` first.

## Files to write (in audit-output/)

- `02-findings.md`: every finding card, Critical first.
- `03-summary.md`: plain summary, counts, table of all findings, top fixes, fix order.
- `01-coverage.md`: each checklist item with PASS, FAIL, POSSIBLE, NOT APPLICABLE, COULD NOT CHECK. Leave out items marked "(moved to ...)"; they are covered under their new ID.
- `04-not-checked.md`: what was not checked, why, and what is needed to check it.
- `05-test-plan.md`: for every Critical, High and Medium finding, the automated test the team should add so the problem cannot come back (what to test, the type of test, the expected result, and the finding ID). Use the "How to check the fix worked" part of each card. Group by test type: permission and tenant tests, money tests, API tests, end-to-end tests, accessibility tests, load tests.

## Make it easy to view

After the markdown files are written, build the one-page viewer:

```
python3 <this skill's folder>/scripts/view_report.py audit-output
```

This writes `audit-output/report.html` (no internet needed). Tell the user to open that file in a browser. It is a dashboard with an overview, findings list and detail pane, coverage, and progress tracking. The markdown files stay the source of truth; re-run the command after any edit. The script also accepts a parent folder holding many projects and builds an `audit-index.html`. It reads several layouts, but follow `assets/finding-card.md` exactly so nothing is missed, and do not rename the card fields. Never put evidence into the main files; keep it in `evidence/`.

Before finishing, run a self-check: count findings in the table, in the cards and in the coverage file. The numbers must match. Then reread three random cards pretending you are a new developer. If any sentence needs a dictionary, rewrite it.

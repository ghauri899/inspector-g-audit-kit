---
description: Send audit findings to ClickUp as tasks (one per finding, no duplicates, asks before creating)
argument-hint: [[PREFIX]] [finding IDs like FE-001, UX-004 | "critical and high"] [list name or link]
---

Send the findings in `audit-output/` to ClickUp. Follow `references/clickup.md` in the audit-report skill folder step by step: check the ClickUp connector, pick the list, find existing tasks so nothing is duplicated, show the plan and wait for a yes, then create or update the tasks and save the links in `audit-output/clickup.json`. Task names start with the prefix in square brackets from the arguments, for example `[INTERNAL]`; if none is given, use `[INTERNAL]`.

If there is no `audit-output/` folder, say so and suggest running `/inspector-g:quick` or `/inspector-g:audit` first.

User's choice of findings or list: $ARGUMENTS

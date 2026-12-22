# Send findings to ClickUp

Creates one ClickUp task per finding through the ClickUp connector (ClickUp's official MCP server), and keeps them in sync on later runs. Creating tasks reaches other people, so always show the plan and get a yes before writing anything.

## 0. Check the connector

Look for ClickUp tools in this session (names containing `clickup`, such as `clickup_create_task`). If there are none, stop and tell the user how to connect it once:

- **Terminal:** run `claude mcp add --transport http clickup https://mcp.clickup.com/mcp`, start Claude, type `/mcp` and sign in to ClickUp.
- **VS Code:** type `/mcp` in the Claude panel, click **Add server**, choose HTTP, URL `https://mcp.clickup.com/mcp`, then sign in.

Meanwhile they can use the report's **Download for ClickUp** button and ClickUp's **Import > Spreadsheet**.

## 1. Read the findings

Read `audit-output/02-findings.md` (and `03-summary.md` or `00-quick-scan.md` for findings that only appear in tables). Skip findings marked REJECTED. If the arguments list finding IDs (the report's **Send to ClickUp** page produces a command like `/inspector-g:clickup A11Y-005, FE-001, UX-004`), use exactly those IDs, whatever their severity, and say which IDs were not found. Otherwise the default selection is Critical, High and Medium, and the user can change it in words, for example "critical and high only" or "all".

## Ticket prefix

Every task name starts with a prefix in square brackets, so audit tasks are easy to find and filter. Take it from the first bracketed word in the arguments (the report's Send to ClickUp page puts it first, for example `/inspector-g:clickup [INTERNAL] A11Y-005, FE-001`), or from words like "prefix SECAUDIT". Remove any brackets the user typed, keep letters, digits, spaces, dots, dashes and underscores, at most 30 characters. **If no prefix is given, use `INTERNAL`.** Also add the prefix as a lowercase tag.

## 2. Pick the list

Read `audit-output/clickup.json` if it exists; it remembers the list used last time. Otherwise ask which ClickUp list to use (name or link) and resolve it with `clickup_get_list`. Recommend a private list for security findings, because tasks are visible to everyone with access to the list, including guests.

## 3. Find existing tasks (no duplicates)

Task names are `[<PREFIX>] [<ID>] <title>`, for example `[INTERNAL] [NEXT-001] Delete project action has no login check`. For each selected finding:
- If `clickup.json` has a task for this finding ID, it is an **update**.
- Otherwise search the list (`clickup_filter_tasks` with `list_ids`, all pages, closed tasks included) for a task whose name contains `[<ID>]` and that has the project tag (with any prefix, so changing the prefix never creates duplicates). If found, it is an **update**; record its task ID.
- Otherwise it is **new**.

## 4. Show the plan and ask

Show a short table: task name (with prefix), severity, priority, and NEW or UPDATE. Then ask in one line, for example: "Create 7 tasks and update 2 in the list 'Security backlog'?" Wait for a clear yes. If the user is not present, stop here and save the plan to `audit-output/clickup-plan.md`.

## 5. Create and update

For a **new** task, call `clickup_create_task` with:
- `name`: `[<PREFIX>] [<ID>] <plain title>`
- `markdown_description`: the full finding card (what is wrong, why it matters, evidence, how to fix it, how to check the fix worked), then a footer: `From the Inspector G audit of <project> on <date>. Finding <ID>.` Secrets and personal data must already be masked, as in the report; never add more.
- `priority`: Critical becomes `urgent`, High `high`, Medium `normal`, Low and Info `low`.
- `tags`: `inspector-g`, the prefix in lowercase, the project name in lowercase with dashes, the severity in lowercase, and the area (for example `security`, `frontend`, `ux`, `billing`).
- Do not set assignees, due dates, status or task type unless the user asks.

For an **update**, change only the description and priority, and only if they changed. Do not rename the task, even if its prefix differs from this run's prefix; mention it in the summary instead. Never change status, assignees or dates set by the team. If a re-audit no longer finds a problem that has an open task, add a comment ("Re-audit on <date>: no longer found") instead of closing the task, and list these for the user.

## 6. Save the links

Write `audit-output/clickup.json`:
```json
{ "list_id": "...", "list_name": "...", "workspace_id": "...",
  "tasks": { "NEXT-001": { "task_id": "...", "url": "https://app.clickup.com/t/...", "synced": "2026-12-22" } } }
```
Rebuild the report with `scripts/view_report.py`: each finding then shows an **Open in ClickUp** link. Finish with a one-line summary (created, updated, skipped) and the list name. Write each task as a link with its name as the link text, not as a bare URL.

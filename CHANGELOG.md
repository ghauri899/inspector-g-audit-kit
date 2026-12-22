# Changelog

## 2.2.1 - 2026-12-22
- The `/inspector-g:` menu now shows only the 22 short commands. The 18 internal skills are hidden from it (`user-invocable: false`); Claude still uses them automatically, and plain requests work as before.

## 2.2.0 - 2026-12-22
- ClickUp: new `clickup` command creates one task per finding through ClickUp's official MCP server (priority from severity, tags, asks before creating, updates instead of duplicating, saves links in `audit-output/clickup.json`).
- Report: **Download for ClickUp** button (CSV for ClickUp's spreadsheet importer, respects filters, skips Fixed/Won't fix) and **Open in ClickUp** links on synced findings (only https links are shown).
- Report: **Send to ClickUp** page with a selectable table (search, select Critical + High, select all, remembers the selection); **Create tickets** gives a ready command for Claude Code, so no ClickUp login is ever stored in the report.
- Ticket prefix: task names are `[PREFIX] [ID] title` (default `[INTERNAL]`), set on the Send to ClickUp page or in the command; the prefix is also added as a tag, and changing it never creates duplicates.
- Guide: Step 5, sending findings to ClickUp.

## 2.1.0 - 2026-12-22
- New skills: `ux-ui-audit` (heuristic UX review, key journeys, pricing and cancellation flows, dark patterns, visual UI review with real screenshots), `rails-audit` (with `rails_scan.py`), `nestjs-audit` (with `nest_scan.py` effective guard map).
- New `detect_stack.py`: decides which audit areas apply, with evidence, including monorepos.
- 21 short commands (`/inspector-g:quick`, `:ui`, `:ux`, `:billing`, ... or `/ig-*` with the script install), including a new quick-scan mode.
- Frontend: checklist split into five files loaded per need; new items for Trusted Types, `__Host-` cookies, cross-origin isolation headers and bot protection.
- One owner per topic: 23 duplicated items across skills became pointers to their owner; the verifier merges duplicate findings; the validator checks every pointer.
- Skill descriptions shortened: idle token cost down to about 1,700 tokens with more skills.
- Viewer: shows a quick-scan tab and reads quick-scan findings.
- Tests: Rails, NestJS and stack-detection fixtures, browser capture test.

## 2.0.0 - 2026-12-22
- Renamed to **Inspector G Audit Kit** and published as a Claude Code plugin and marketplace.
- New skills: `frontend-audit` (React and Next.js security, server/client boundary, caching, WCAG 2.2 AA accessibility, Core Web Vitals, state, forms, privacy, tests), `data-privacy-audit`, `reliability-performance-audit`, `code-quality-audit`, `ai-features-audit`.
- New helper scripts: `frontend_scan.py`, `pii_scan.py`, `quality_scan.py`.
- New report file `05-test-plan.md` and a Test plan tab in the viewer.
- Lead skill: scope modes (full, backend only, frontend only, single area) and an area table.
- Viewer: auto-discovers many projects, builds an index page, tolerant parser, dashboard UI.
- Installer: backups moved outside the skills folder (old `.bak` folders are cleaned up), installs every skill folder automatically, warns if the plugin is also installed.
- Retro: plugin users get improvement proposals as GitHub issues or pull requests instead of editing the plugin cache.
- CI: `scripts/validate_kit.py` and `tests/run_tests.py`.

## 1.0.0
- First version: lead, recon, verifier, report, retro, appsec, tenant-rbac, accounting, infra, integration-broker skills.

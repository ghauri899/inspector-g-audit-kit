---
name: code-quality-audit
description: Audits whether code can be safely changed and handed over: tests of critical paths, CI gates, architecture, duplicated business logic, hotspots, typing, end-of-life dependencies, licences, docs and knowledge concentration. Use for code quality, tech debt, test coverage or handover review.
user-invocable: false
---

# Code Quality and Maintainability Audit

You are the senior engineer who will inherit this codebase on Monday. The question is not "is this code pretty" but "can a new team change it without breaking money, security or customers, and how much will it cost to fix what is risky".

Read `~/.claude/saas-audit-learnings/learnings.md` first if present. Load `audit-report` for the finding format. Finding IDs use `CQ-` (code and architecture) and `TST-` (tests and CI).

Keep opinions out. Every finding must point to a concrete risk (a bug that is likely, a change that is dangerous, a cost) and to evidence. Style preferences are not findings.

## Method

1. **Run the scanner:** `python3 <this skill's folder>/scripts/quality_scan.py <project root> --out audit-output/evidence/quality-scan.md`. It reports size and language mix, the largest files, change hotspots from git history (files changed most often, weighted by size), test-to-source ratio per area, TODO/FIXME/HACK markers, type-safety escapes (`any`, `@ts-ignore`, `# type: ignore`, `eslint-disable`), authorship concentration, and runtime versions.
2. **Run the project's own checks if they work locally** (install with the lockfile, then lint, typecheck, test). Record exactly what passes, fails, or cannot run. A project where tests cannot be run from the README is itself a finding.
3. **Map critical logic to tests.** For each critical area from the system map (auth, permissions, tenant isolation, billing and money, data deletion, integrations), find the tests that cover it. Read a few: do they assert real behaviour or just that code runs?
4. **Look for duplicated critical logic.** Price, tax, permission and date rules implemented in two places (backend and frontend, two services, a job and an endpoint) drift apart. Search for the same constants and formulas.
5. **Hotspots first.** Spend reading time on files that are both complex and changed often; that is where bugs are made.
6. **Dependencies.** Check runtime and framework versions against their end-of-life dates (search the web on the day: endoflife.date is a good source). Check licences of direct dependencies (for example `npx license-checker`, `pip-licenses`, `go-licenses`) if installed; strong copyleft (AGPL, GPL, SSPL) in a SaaS needs a legal look.
7. **Walk the checklist** `references/checklist.md`. Mark every item.
8. Send candidates to `finding-verifier`.

## Severity hints
- High: no tests at all for billing, permissions or tenant isolation; CI does not block merges on failing tests; a runtime or framework past end of life with no security patches; AGPL code in a closed-source SaaS without legal review; one person is the only one who can deploy or understands billing.
- Medium: duplicated money or permission logic; flaky test suite that people ignore; hotspot files with no tests; type checks disabled in the build.
- Low / Info: missing docs, minor dead code, inconsistent patterns.

# Inspector G Audit Kit

**Audit a SaaS codebase the way a veteran review team would, with Claude Code.**

You get 18 skills covering backend security, multi-tenant isolation and roles, accounting and billing, infrastructure, integrations, the frontend (React and Next.js security, accessibility, performance), UX and UI design, data privacy, reliability, code quality and AI features, plus Ruby on Rails and NestJS specialists. Together they run **716 checklist items**. Short commands such as `/ig-quick`, `/ig-ui` and `/ig-billing` run a single area. The output is a plain-language report that a junior developer can act on. It also includes a test plan that keeps each fix fixed.

- **Lists every issue.** Nothing is dropped to make the report shorter. Every checklist item ends as PASS, FAIL, POSSIBLE, NOT APPLICABLE or COULD NOT CHECK.
- **Cuts false alarms.** Each finding goes through a verifier and is labelled Confirmed, Possible or Rejected. Weak findings are labelled, never hidden.
- **Easy to read.** Every finding has the same layout: what is wrong, why it matters, evidence, how to fix it, and how to check the fix worked.
- **Gets better with use.** After each audit, lessons go to a personal learnings file that every skill reads next time. Checklist changes are proposed for your approval, never applied silently.
- **Safe by default.** The kit is read-only. It treats the audited repo as data, not instructions. Live tests run only on staging or local copies you approve. Secrets and personal data are masked in reports.

## Start here (5 minutes)

For a step-by-step walkthrough with a cheat sheet and fixes for common problems, see the **[beginner's guide](docs/GUIDE.md)**.

1. Install the kit in Claude Code:
   - **Terminal:** type `/plugin marketplace add ghauri899/inspector-g-audit-kit`, then `/plugin install inspector-g@inspector-g-kit`, then restart Claude.
   - **VS Code:** type `/plugins`, add the marketplace `ghauri899/inspector-g-audit-kit`, install **inspector-g** with User scope, then reload the window.
2. Open your project and type `/inspector-g:quick` for a fast scan, or `/inspector-g:audit` for everything.
3. Open `audit-output/report.html` in your browser.

![Report overview](docs/images/overview.png)

## What it checks

| Area | Skill | Items | Based on |
|---|---|---|---|
| Application security | `appsec-audit` | 50 | OWASP ASVS 5.0, OWASP Top 10:2025, OWASP API Security Top 10 |
| Tenants, roles, permissions | `tenant-rbac-audit` | 44 | OWASP multi-tenant guidance, BOLA/BFLA, NIST RBAC, separation of duties |
| Accounting and billing | `accounting-integrity-audit` | 53 | Double-entry ledgers, idempotency, reconciliation, ASC 606 / IFRS 15, SOX ITGC |
| Infrastructure | `infra-audit` | 50 | CIS Benchmarks, AWS Well-Architected and SaaS Lens, SOC 2 |
| Integrations and queues | `integration-broker-audit` | 53 | Webhook security, outbox pattern, retries, dead-letter queues |
| Frontend | `frontend-audit` | 132 | OWASP Next.js cheat sheet, Next.js data security, Trusted Types, WCAG 2.2 AA, EN 301 549, Core Web Vitals |
| UX and UI | `ux-ui-audit` | 70 | Nielsen's 10 heuristics for SaaS, task walkthroughs, Baymard, EU/UK subscription and dark-pattern rules |
| Data privacy | `data-privacy-audit` | 44 | GDPR, UK GDPR, CCPA/CPRA, OWASP Top 10 Privacy Risks |
| Reliability and performance | `reliability-performance-audit` | 50 | Google SRE, AWS Well-Architected, RED/USE methods |
| Code quality and tests | `code-quality-audit` | 40 | Technical due diligence practice, DORA, ISO/IEC 25010 |
| AI features | `ai-features-audit` | 40 | OWASP Top 10 for LLM Apps 2025, OWASP Agentic Top 10, EU AI Act Art. 50 |
| Ruby on Rails | `rails-audit` | 52 | Rails Security Guide, Brakeman, bundler-audit, Devise, Pundit/CanCanCan |
| NestJS | `nestjs-audit` | 38 | NestJS docs and security advisories (Express and Fastify), guards, pipes, GraphQL, WebSockets |

Each topic has one owner. Where two areas overlap, one checklist holds the item and the other points to it, so the same problem is not reported twice. The verifier also merges duplicate findings.

Supporting skills: `saas-audit-lead` (runs everything in order), `audit-recon` (maps the system first), `finding-verifier` (quality gate), `audit-report` (writes the report and builds the viewer), and `audit-retro` (self-improvement).

**Best fit:** Next.js and React, Ruby on Rails and NestJS have dedicated checks and scanners. Express, Fastify, Django, FastAPI, Laravel, Spring, Go and .NET backends get the full general audit, with route discovery for their frameworks, but no framework-specific pack yet.

Facts that change over time are looked up on the day of each audit, not taken from memory. These include framework security advisories (Next.js and React shipped several critical fixes in 2025 and 2026), end-of-life dates and standard versions.

## Install

You need [Claude Code](https://code.claude.com). Pick **one** of these methods, not both.

### Option A: plugin (recommended, easy updates)

Inside Claude Code:
```
/plugin marketplace add ghauri899/inspector-g-audit-kit
/plugin install inspector-g@inspector-g-kit
```
Or from your terminal:
```
claude plugin marketplace add ghauri899/inspector-g-audit-kit
claude plugin install inspector-g@inspector-g-kit
```
To update later, run `claude plugin update inspector-g`. Type `/inspector-g:` to see the 22 short commands. The 18 skills behind them are hidden from that list; Claude uses them automatically.

### Option B: copy the skills (no plugin system)
```
git clone https://github.com/ghauri899/inspector-g-audit-kit
cd inspector-g-audit-kit
./install.sh
```
This copies the skills to `~/.claude/skills/` and the short commands to `~/.claude/commands/` (as `/ig-...`). To update, pull and run `./install.sh` again. Old copies are saved in `~/.claude/saas-audit-backups/`, and your learnings file is never touched. To remove the skills, run `./install.sh --uninstall`.

Restart Claude Code after installing.

## Use it

Open any project and ask:
```
cd your-project
claude
> audit this project
```

### Short commands
With the plugin install, type `/inspector-g:` and the name. With the script install, type `/ig-` and the name. Add a focus after any command, for example `/ig-ui the settings pages`.

| Command | What it does |
|---|---|
| `quick` | Fast first look: detects the stack, runs every scanner, verifies only the riskiest leads, writes `00-quick-scan.md` |
| `audit` | Full audit of every area that applies |
| `frontend` / `backend` | Only the frontend side (with UX/UI) or only the backend side |
| `ui` / `ux` | Visual design review / usability review of key journeys (with screenshots if the app runs) |
| `a11y` / `perf` | Accessibility (WCAG 2.2 AA) / frontend performance (Core Web Vitals) |
| `security` | Application security, browser security and Rails/NestJS specifics |
| `rbac` / `billing` | Tenants, roles and permissions / accounting and billing logic |
| `infra` / `integrations` | Cloud, containers, CI/CD / webhooks, queues and jobs |
| `privacy` / `reliability` / `quality` / `ai` | Personal data / production readiness / code and tests / AI features |
| `rails` / `nest` | Framework specialists |
| `report` / `retro` | Rebuild the HTML report / record lessons so the kit improves |
| `clickup` | Create one ClickUp task per finding (asks first, updates instead of duplicating) |

Plain requests work too: "check the billing logic", "is the onboarding good?", "audit the Next.js app".

### How it decides what to audit
`audit-recon` runs `detect_stack.py` first. It reads the manifests (package.json, Gemfile, requirements, go.mod and so on) and lists every app in the repo, including each app in a monorepo. It then fills in a table saying whether each audit area applies, with the evidence. For example, "Frontend: Yes, Next.js 16 in apps/web", or "AI features: No, no LLM SDK found". You can correct the table before the audit goes deeper. If a repo is frontend-only, the report says the backend repo needs its own audit, and the reverse.

The audit asks up to 4 short questions: staging access, scope, applicable laws, and who reads the report. It maps the system and asks you to correct the map. Then it runs each area, verifies every finding, and writes:

```
audit-output/
  00-system-map.md     how the system works (00-quick-scan.md for a quick scan)
  01-coverage.md       every checklist item and its result
  02-findings.md       every finding, full detail
  03-summary.md        one-page summary and fix order
  04-not-checked.md    what could not be checked, and what is needed
  05-test-plan.md      tests to add so fixes stay fixed
  evidence/            scanner outputs, screenshots, command outputs
  report.html          open this in a browser
```
Add `audit-output/` to your project's `.gitignore`.

### Token use
When idle, the kit adds about 1,700 tokens to a session (skill and command descriptions). A skill's instructions load only when it runs. Checklists load per area, and the frontend checklist is split into five parts, so `/ig-a11y` loads only the accessibility part. Scanners do the bulk searching, so Claude reads only the code behind real leads. Most of a full audit's cost is reading the project's code, and that grows with project size.

**Model choice:** use the strongest model you have (for example Opus) for the first full audit. Tenant isolation, money logic and the verifier need deep multi-file reasoning. Smaller models are fine for re-checks after fixes, infra and config review, and small projects.

## The report viewer

`report.html` is a self-contained dashboard. It needs no internet and no install. It has:
- An overview, with the most urgent findings first.
- A searchable findings list with a detail pane, filters and keyboard shortcuts.
- A per-finding status (Open, In progress, Fixed, Won't fix) saved in your browser.
- Copy-as-ticket, CSV export, and a **Send to ClickUp** page: tick findings in a table, click **Create tickets**, and paste the generated command into Claude Code. It also exports a CSV for ClickUp's spreadsheet importer. After syncing, each finding links to its ClickUp task.
- Coverage, the test plan, dark mode and a print view.

To rebuild it, or to view many projects at once:
```
python3 path/to/skills/audit-report/scripts/view_report.py audit-output --open
python3 path/to/skills/audit-report/scripts/view_report.py ~/projects --open
```
Pointed at a parent folder, the viewer finds every `audit-output` inside it. It writes a report for each project and an `audit-index.html` that lists the projects, most urgent first.

| Findings | Dark mode | Many projects |
|---|---|---|
| ![](docs/images/findings.png) | ![](docs/images/dark-mode.png) | ![](docs/images/index.png) |

A fictional example report is in [`examples/sample-audit-output`](examples/sample-audit-output). Build its viewer with the command above.

## Helper scripts

The skills run these scripts to collect leads. The Python scripts need Python 3.9+ and no packages. `ui_capture.mjs` needs Node and Playwright. None of them runs project code.

| Script | What it finds |
|---|---|
| `frontend-audit/scripts/frontend_scan.py` | Next.js Server Actions, Route Handlers, API routes, proxy/middleware matchers and caches; risky `next.config` settings; XSS sinks; secrets in public env vars; tokens in browser storage; trackers; accessibility slips |
| `tenant-rbac-audit/scripts/find_routes.py` | Backend routes (Express, Fastify, NestJS, Flask, FastAPI, Django, Rails, Laravel, Spring, ASP.NET, Go) and whether an auth check is nearby |
| `data-privacy-audit/scripts/pii_scan.py` | Personal-data fields in schemas, logging that leaks personal data, third parties receiving data, soft-deletes |
| `code-quality-audit/scripts/quality_scan.py` | Change hotspots, tests per area, TODO markers, type escapes, knowledge concentration, runtime versions |
| `audit-recon/scripts/detect_stack.py` | Apps in the repo and which audit areas apply, with evidence |
| `rails-audit/scripts/rails_scan.py` | Controllers and their auth callbacks, permit!, string SQL, html_safe, unsafe redirects, YAML.load, risky config, unguarded dashboards, Action Cable and Turbo streams |
| `nestjs-audit/scripts/nest_scan.py` | Effective guard map for every route, ValidationPipe settings, untyped bodies, unauthenticated WebSocket handshakes, tenant-from-header, CORS, Swagger |
| `ux-ui-audit/scripts/ui_capture.mjs` | Screenshots of a running app at phone, tablet and desktop widths in light and dark mode, plus overflow, small tap targets and console errors (needs Playwright, never clicks or submits) |
| `accounting-integrity-audit/scripts/ledger_invariants.sql` | Read-only SQL checks for ledger balance and money invariants |
| `audit-report/scripts/view_report.py` | Builds the HTML report and the multi-project index |

## How it improves itself

1. At the end of an audit, `audit-retro` asks you which findings were right, which were false alarms, and what was missed.
2. Lessons go to `~/.claude/saas-audit-learnings/learnings.md`, which every skill reads first.
3. When a lesson repeats, it proposes an exact checklist edit and applies it only after you approve. With the plugin install, it drafts a GitHub issue or pull request for this repo instead, so everyone benefits.
4. Every few months, or when you ask, it checks the web for newer versions of the standards it uses and proposes updates.

## Limits

- This is an AI-assisted review, not a penetration test or a legal opinion. Use it to find and fix problems quickly, and to prepare for formal audits such as SOC 2, PCI DSS or ISO 27001. It does not replace them.
- Code-only audits can't see runtime config, cloud settings or live behaviour. Those items are marked COULD NOT CHECK, with what is needed to check them.
- Framework packs exist for Next.js/React, Rails and NestJS. Other stacks get the general checks only. Native mobile apps (iOS, Android, React Native) are not covered yet.
- The UX/UI review is an expert review, not user testing. Confirm the top issues with a few real users.

## Contributing

Ideas, missed checks and false-alarm patterns are very welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). Please never include client code, names or data in issues.

## License

[MIT](LICENSE)

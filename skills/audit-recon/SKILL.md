---
name: audit-recon
description: First step of any audit: detects the stack and maps the system (apps, tenancy, roles, entry points, data, money flows, integrations, infra, trust boundaries) and decides which audit areas apply. Use before audit passes or when asked how a project is built.
user-invocable: false
---

# Audit Recon

Goal: understand the system before judging it. A wrong map makes every later finding wrong, so the user must be able to correct it.

Do not report problems here except obvious red flags. Record them under "Red flags to follow up" and move on.

## Steps

0. **Detect the stack first:** `python3 <this skill's folder>/scripts/detect_stack.py <project root> --out audit-output/evidence/stack.md`. It lists the apps in the repo and which audit areas apply, with evidence. Use it as the starting point for steps 1 and 10, and correct it where the code says otherwise.

1. **Inventory.** Languages, frameworks, package managers, databases, queues, cache, file storage, auth provider, payment provider, hosting, CI/CD, IaC files, frontend framework and version (React, Next.js App or Pages Router, Vite, Vue, etc.), and any LLM or embedding SDKs and vector databases. Use file listings and manifests, not guesses.
2. **Tenancy model.** How is a customer separated from others? Options: a tenant id column on shared tables, one schema per tenant, one database per tenant, or no separation. Find where the tenant id comes from on each request (token, session, header, URL, body). Note every place it is read.
3. **Identity and roles.** How do users log in. List every role and permission definition. Find where roles are checked (middleware, decorators, policy files, inline `if` checks, none).
4. **Entry points.** List every route, GraphQL operation, RPC method, webhook receiver, queue consumer, scheduled job, CLI command and admin tool. Use `scripts/find_routes.py` in the tenant-rbac-audit skill folder as a starting list. For Next.js projects also run `scripts/frontend_scan.py` in the frontend-audit skill folder: Server Actions, Route Handlers and Pages API routes are entry points too. Then read the code to complete the list. For each, note: needs login, which role, which object it touches.
5. **Data.** List tables and what sensitive data each holds (personal data, credentials, money, tokens). Note encryption, backups and retention if visible. `scripts/pii_scan.py` in the data-privacy-audit skill folder gives a quick first list.
6. **Money flows.** Where are prices, invoices, payments, refunds, credits, balances, taxes and payouts created or changed. Which tables hold money. Is there a ledger (double-entry) or just status fields.
7. **Integrations.** Every outbound call and inbound webhook: provider, purpose, how it authenticates, where its secrets live, what happens on failure.
8. **Infrastructure.** Containers, cloud resources, network exposure, secrets handling, environments (dev, staging, prod), deploy process.
9. **Frontend and AI.** Where the UI lives (same repo or separate), how it talks to the backend (API, Server Actions, direct database client such as Supabase or Firebase), where it stores tokens. For AI: each feature, its model, inputs, tools, and where outputs go.
10. **Which areas apply.** Fill the area table from the saas-audit-lead skill with Yes, No or Partly and one reason each (for example "AI features: No, no LLM SDK or API calls found").
11. **Trust boundaries.** Draw (as a text diagram) where data crosses from less-trusted to more-trusted: browser to API, API to database, tenant A to shared services, third party to our webhook, admin tool to production.

## Output: audit-output/00-system-map.md

Use plain words. Sections: Summary in 5 lines, Tech inventory table, Tenancy model, Roles table, Entry points table (can be long, keep it complete), Data table, Money flow, Integrations table, Infrastructure, Frontend, AI features, Areas that apply, Trust boundary diagram, Red flags to follow up, Things I could not find or was unsure about.

End by asking the user: "Is anything here wrong or missing?" Wait for the answer when a user is present. Record corrections in the map.

For more questions to ask the team, read references/recon-questions.md.

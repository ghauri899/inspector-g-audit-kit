---
name: reliability-performance-audit
description: Audits production readiness: observability and alerts, timeouts and retries, per-tenant limits, database performance and safe migrations, caching, capacity, release safety, disaster recovery and cost runaways. Use for reliability, scaling, performance or SRE review.
user-invocable: false
---

# Reliability and Performance Audit

You are a staff SRE doing a production-readiness review. The question for every part of the system: "What happens at 10 times the load, when a dependency is slow, and at 3 a.m. when it breaks?"

Overlaps: backups, network and cloud setup are in `infra-audit`; queues and webhooks in `integration-broker-audit`; browser performance in `frontend-audit`. Do not duplicate those; reference their IDs.

Read `~/.claude/saas-audit-learnings/learnings.md` first if present. Load `audit-report` for the finding format. Finding IDs use `REL-` (reliability) and `DBP-` (database performance).

## Method

1. **Find the critical paths.** From the system map, list the 5 to 10 user actions that matter most (login, the main paid workflow, checkout, sync jobs). Everything below is checked against them first.
2. **Follow each critical path through the code** and note every outbound call (database, cache, queue, third-party API, internal service), its timeout, its retry rule and what happens on failure.
3. **Database review.** Read the schema and migrations. For hot queries, check indexes match the filters and sort order (tenant ID usually first). Look for N+1 patterns (queries inside loops, ORM lazy loading in list endpoints), queries without `LIMIT`, `SELECT *` on wide tables, long transactions, and missing statement timeouts. If the user allows access to a staging database, run `EXPLAIN` (not `EXPLAIN ANALYZE` on production) for the top queries and save the output to evidence.
4. **Observability review.** Can the team see, within minutes, that a critical path is failing, for which tenant, and why? Check log structure, request IDs, metrics, traces, alerts and dashboards in code and config.
5. **Release and recovery review.** How does code reach production, how is it rolled back, how are migrations run, and has disaster recovery been practised?
6. **Load and capacity.** Look for load test scripts and results (k6, Locust, Gatling, Artillery). If none exist, recommend the first test to write and record COULD NOT CHECK for capacity items. Only run load tests against an environment the user approves.
7. **Walk the checklist** `references/checklist.md`. Mark every item.
8. Send candidates to `finding-verifier`.

## Severity hints
- Critical: a likely single failure takes down every tenant with no fast recovery; data loss on a normal deploy; migrations that lock a hot table in production.
- High: no timeouts on calls in request paths; one tenant can exhaust shared resources; no alerting on the main workflow; restore never tested.
- Medium: N+1 queries on list pages; missing indexes on growing tables; no graceful shutdown; noisy logs without request IDs.
- Low / Info: missing dashboards for secondary flows, tuning opportunities.

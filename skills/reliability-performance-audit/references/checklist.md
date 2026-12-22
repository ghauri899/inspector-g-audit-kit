# Reliability and performance checklist
Mark every item PASS / FAIL / POSSIBLE / NOT APPLICABLE / COULD NOT CHECK.
Sources: Google SRE book and workbook (SLOs, error budgets), AWS Well-Architected Reliability and Performance pillars, AWS SaaS Lens (noisy neighbour), the RED and USE methods, OpenTelemetry. Related items elsewhere: infra-audit RES-01..05 and MON-I01..05, integration-broker-audit FAIL and OBS items.

## Service levels
- REL-SLO-01 The critical user journeys are named, and each has a measurable target (availability, latency) agreed with the business. Customer-facing SLAs, if any, are achievable with current monitoring.
- REL-SLO-02 Error budgets or an equivalent rule decide when reliability work takes priority over features.

## Observability
- REL-OBS-01 Logs are structured (JSON or key-value), have levels, and include a request or trace ID, tenant ID and user ID (not personal data) on every line of a request.
- REL-OBS-02 Request IDs propagate across the app's own services and background jobs, and distributed tracing (OpenTelemetry or vendor) exists for multi-service systems. (Correlation across external integrations: integration-broker-audit OBS-01.)
- REL-OBS-03 Metrics exist for rate, errors and duration of every endpoint and job (RED), and for saturation of databases, pools, queues, CPU and memory (USE).
- REL-OBS-04 Alerts fire on user-visible symptoms of the critical journeys (error rate, latency, failed payments, stuck queues), go to an on-call person, and each alert has a runbook. Alerts are few enough that people do not ignore them.
- REL-OBS-05 Health endpoints separate liveness (process alive) from readiness (can serve traffic: database and key dependencies reachable). Health checks do not do heavy work.
- REL-OBS-06 Per-tenant visibility: the team can see errors and latency for one customer (needed for support and for spotting noisy neighbours).
- REL-OBS-07 Log volume and retention are controlled (sampling of debug logs, no logging of large payloads), so logging cost and noise stay bounded.

## Resilience in code
- REL-RSL-01 Every network call to internal services, databases and caches in a request path has an explicit timeout shorter than the request's own timeout. (Third-party API calls: integration-broker-audit FAIL-01.)
- REL-RSL-02 Retries for internal calls only on safe, idempotent operations, with backoff, jitter and a cap; no retry storms from retries at several layers. (Third-party retries: integration-broker-audit FAIL-02.)
- REL-RSL-03 Calls to dependencies that can fail or slow down are isolated (circuit breakers, bulkheads, separate pools), so one slow third party does not freeze the whole app.
- REL-RSL-04 Graceful degradation: when a non-critical dependency (recommendations, analytics, search) is down, the main workflow still works.
- REL-RSL-05 Graceful shutdown: on deploy or scale-in, the process stops taking new work, finishes or hands back in-flight requests and jobs, and closes connections (SIGTERM handled, drain time set).
- REL-RSL-06 Per-tenant and per-user rate limits and quotas protect shared resources (API, exports, imports, AI calls, background job slots, database connections). One customer's bulk job cannot slow everyone.
- REL-RSL-07 Inputs that drive work are bounded: page sizes, batch sizes, file sizes, export row counts, report date ranges, GraphQL query depth and cost.
- REL-RSL-08 Startup does not depend on every optional service being up; configuration errors fail fast with a clear message.
- REL-RSL-09 Scheduled jobs (cron) are safe when two copies run at once or when a run is missed (locks, idempotency, catch-up logic), and their failure alerts someone.
- REL-RSL-10 Long-running work is moved off the request path into background jobs with status the user can see.

## Database performance and safety
- DBP-01 Indexes exist for the filters, joins and sort orders of hot queries. In multi-tenant tables the tenant ID is the leading column of the main indexes.
- DBP-02 No N+1 query patterns in list endpoints, GraphQL resolvers (use batching such as DataLoader) or serializers.
- DBP-03 No unbounded queries: every list query has a limit; cursor (keyset) pagination is used for large tables instead of deep `OFFSET`.
- DBP-04 Statement timeouts and lock timeouts are set for the app's database user; long transactions are avoided; no network calls inside open transactions.
- DBP-05 Connection pools are sized for the number of app instances and serverless functions (or a pooler such as PgBouncer or RDS Proxy is used); pool exhaustion is monitored.
- DBP-06 Migrations are safe for a live system: backward compatible with the running code (expand, migrate, contract), no long locks on large tables (concurrent index builds, batched backfills), tested on production-sized data, and run separately from app start-up.
- DBP-07 Large tables have a growth plan: archiving, partitioning, or retention jobs.
- DBP-08 Read replicas, if used, are only used where slightly stale data is acceptable; read-after-write paths go to the primary.
- DBP-09 Slow query logging is enabled and someone looks at it.
- DBP-10 Search, reporting and analytics queries do not run on the primary transactional database at busy times, or are bounded.

## Caching
- REL-CCH-01 What is cached, for how long, and how it is invalidated is written down for the main caches.
- REL-CCH-02 Cache keys include the tenant (and user where needed). There is no way for a cache to serve one customer's data to another.
- REL-CCH-03 Cache stampede is prevented for expensive keys (locking, request coalescing, early refresh). The system still works, slowly, if the cache is empty or down.

## Capacity and scaling
- REL-CAP-01 A load test of the critical journeys exists and has been run recently, with results recorded (throughput, latency at p95 and p99, first bottleneck found).
- REL-CAP-02 Autoscaling rules are based on the real bottleneck metric, have sensible minimum and maximum values, and the database and third-party limits can handle the maximum.
- REL-CAP-03 Known hard limits are listed: database connections, third-party API rate limits, queue throughput, serverless concurrency, storage. Each has an alarm before it is reached.
- REL-CAP-04 Cold starts (serverless, scale-from-zero) do not break latency targets for critical paths.

## Release safety
- REL-REL-01 Deploys are automated and repeatable; anyone on the team can deploy and roll back by following written steps.
- REL-REL-02 Rollback is fast (minutes) and has been practised. Database changes do not block rollback.
- REL-REL-03 Risky changes ship behind feature flags or through canary or blue-green releases, with automatic rollback on error spikes where possible.
- REL-REL-04 Configuration and secrets changes are versioned and reviewed like code.
- REL-REL-05 Environments match closely enough (versions, settings) that "works on staging" means something.

## Disaster recovery and incidents
- REL-DR-01 Recovery time (RTO) and data-loss (RPO) targets are written down per critical system and match what customers were promised.
- REL-DR-02 A full disaster recovery exercise beyond a database restore (rebuild an environment from code, fail over a zone or region if promised) has been done, timed and written up. (Backups and restore tests: infra-audit RES-01, RES-02.)
- REL-DR-03 The system has no single point of failure for critical paths (one database instance, one zone, one person who knows how to deploy).
- REL-DR-04 Incident process: severity levels, who is in charge, how customers are told (status page), and blameless post-incident reviews with tracked follow-ups.
- REL-DR-05 Runbooks exist for the most likely failures (database full, queue backed up, third-party outage, certificate expiry, bad deploy).
- REL-DR-06 Expiring things are tracked with alerts: TLS certificates, domain names, API keys and OAuth tokens, payment provider credentials.

## Cost runaways
- REL-CST-01 Spend alarms exist per cloud account and for usage-billed services (AI APIs, email, SMS, logging, egress).
- REL-CST-02 Paths where one user action can create unbounded cost (AI calls, exports, image processing, webhook fan-out, retries) have limits.
- REL-CST-03 Cost per tenant can be estimated for the expensive resources, so unprofitable usage patterns are visible.

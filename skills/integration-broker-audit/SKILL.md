---
name: integration-broker-audit
description: Audits integrations and messaging: webhooks in and out, queues, retries, dead letters, idempotency, third-party credentials, contracts and observability. Use for webhook, queue, job or integration review.
user-invocable: false
---

# Integration and Broker Audit

Integrations fail in boring ways: a message arrives twice, arrives late, never arrives, or is forged. Your job is to find every place where that would hurt.

Read `~/.claude/saas-audit-learnings/learnings.md` first if present, and the integrations section of `audit-output/00-system-map.md`. Load `audit-report` for the finding format.

## Method

1. **Draw every flow.** For each integration write one line: source, destination, direction, trigger, data carried, how it authenticates, how it fails, who owns it. Put the table in `audit-output/integration-map.md`.
2. **Name the delivery promise.** For each flow decide what it really guarantees: at most once, at least once, or exactly once. "Exactly once" is almost never real. If the design relies on it, that is a finding. Real systems use at-least-once delivery plus idempotent handlers.
3. **Test the bad days on paper.** For each flow ask: What if the message is duplicated? Late? Out of order? Lost? What if the receiver is down for an hour? What if the payload is huge, malformed, or from an old schema version? What if a poison message always fails? What if the broker restarts mid-processing? What if our database commit succeeds but the publish fails, or the reverse?
4. **Check security of each entry.** Inbound webhooks: signature on the raw body, timestamp tolerance, replay protection, unique secret per source or tenant, secrets never logged, constant-time comparison. Outbound: allow-listed destinations, no tenant-supplied URLs fetched without SSRF protection, TLS verified.
5. **Check the tenant angle.** Credentials for each customer's connector are stored per tenant, encrypted, and used only for that tenant. Messages and queues carry the tenant, and consumers re-check it. One tenant's noisy or broken integration cannot block others.
6. **Check operations.** Can the team see what happened to any one message (trace id)? Are failures alerted? Can a failed or dead-lettered message be inspected and safely replayed?
7. Walk `references/checklist.md`, then send candidates to `finding-verifier`.

## Patterns to look for (and their absence)
- Transactional outbox for "save to database and publish an event".
- Idempotent receiver: a table of processed event ids with a unique constraint.
- Dead-letter queue per consumer with alerts and a replay tool.
- Retry with exponential backoff and jitter, and a retry limit.
- Circuit breaker and timeouts on every outbound call.
- Schema versioning and contract tests for events and APIs.
- Reconciliation job that compares our state with the other system's state.

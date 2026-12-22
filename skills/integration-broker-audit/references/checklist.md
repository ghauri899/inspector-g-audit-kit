# Integration and broker checklist
Mark every item PASS / FAIL / POSSIBLE / NOT APPLICABLE / COULD NOT CHECK. Sources: Enterprise Integration Patterns (Hohpe and Woolf), OWASP Webhook Security Cheat Sheet, OWASP API Top 10 (API10 unsafe consumption of APIs, API6 sensitive business flows).

## Design and delivery
- INT-01 Every flow is documented: source, destination, trigger, data, owner, failure behaviour.
- INT-02 The delivery guarantee of each flow is stated and the code matches it (at least once plus idempotent handling is the realistic choice).
- INT-03 Producers use a transactional outbox (or equivalent) so a database change and its event cannot get out of sync.
- INT-04 Consumers are idempotent: duplicates are detected using a stored event id with a unique constraint, or the operation is naturally repeatable.
- INT-05 Ordering needs are known. Where order matters, there is a sequence number, version check, or per-key ordering, and late or old events cannot overwrite newer state.
- INT-06 Long multi-step processes have a defined way to continue or undo after failure (saga or compensation) and a clear state machine.
- INT-07 Synchronous call chains are kept short; slow third parties do not block user requests.
- INT-08 A reconciliation job compares our data with each external system and reports differences.

## Failure handling
- FAIL-01 Timeouts on every outbound call.
- FAIL-02 Retries use exponential backoff with jitter and a maximum count.
- FAIL-03 Only safe, retryable errors are retried; permanent errors (bad request) go straight to review.
- FAIL-04 Every consumer has a dead-letter queue or parking table. Messages are never silently dropped.
- FAIL-05 Dead-letter contents are monitored, alert on growth, include the failure reason, and can be replayed safely.
- FAIL-06 Circuit breakers or backoff protect us from hammering a broken partner, and protect partners from us.
- FAIL-07 Poison messages cannot block a queue forever.
- FAIL-08 Back-pressure: queue depth, consumer lag and rate limits are monitored; unbounded queues do not exist.
- FAIL-09 Partner outages and rate limits (HTTP 429) are handled politely.
- FAIL-10 Broker restart or consumer crash mid-message does not lose or double-apply work (acknowledgement after processing).

## Inbound webhooks
- HOOK-01 Signature checked using the exact raw request body, before parsing.
- HOOK-02 Signature comparison is constant-time.
- HOOK-03 Timestamp is signed and checked within a short window to limit replay.
- HOOK-04 Event id is stored and duplicates ignored (idempotency also defends against replay).
- HOOK-05 A distinct secret per endpoint, partner or tenant; secrets can be rotated without downtime (old and new valid briefly).
- HOOK-06 Secrets and signature headers are not logged or returned in errors.
- HOOK-07 Endpoint is HTTPS only; IP allow-lists are only an extra layer, not the main control.
- HOOK-08 Handler answers quickly and processes work in the background; slow work does not trigger partner retries.
- HOOK-09 Payload is validated against a schema; unexpected fields and sizes are rejected.
- HOOK-10 The handler does not trust amounts, ids or statuses in the payload blindly; it confirms with the provider API or against our own records when money or access is involved.
- HOOK-11 Tenant identification does not require trying every tenant's secret in turn (a denial-of-service risk); use a tenant-specific URL or key id.
- HOOK-12 Webhook routes are exempt from login and CSRF only for that route, and the signature replaces them.

## Outbound calls and webhooks we send
- OUT-01 Destinations are allow-listed or checked against SSRF (no internal addresses, metadata endpoints, or odd redirects), especially when customers provide the URL.
- OUT-02 TLS certificates are verified; verification is never disabled.
- OUT-03 Our outgoing webhooks are signed, timestamped, carry event ids, and customers can rotate secrets.
- OUT-04 Responses from partners are treated as untrusted input and validated.
- OUT-05 Credentials sent to partners are minimum scope.
- OUT-06 Per-tenant outbound rate limits prevent one tenant's flood from affecting others.

## Credentials and tenant isolation
- CRED-01 Customer connector credentials (OAuth tokens, API keys) are encrypted at rest, per tenant where possible, and not visible to other tenants or to most staff.
- CRED-02 Token refresh is handled safely (no refresh storms; failed refresh surfaces to the tenant).
- CRED-03 Disconnecting an integration revokes tokens and deletes stored credentials.
- CRED-04 OAuth scopes requested are the minimum needed.
- CRED-05 Messages and jobs carry the tenant id and consumers verify it; shared queues cannot mix data between tenants.
- CRED-06 A failing or slow integration for one tenant cannot block the shared worker pool (fair scheduling, per-tenant concurrency limits).
- CRED-07 Logs and traces from integrations do not contain secrets or full personal or financial payloads.

## Contracts and change
- CON-I01 Events and API payloads have versions and schemas; breaking changes follow a documented process.
- CON-I02 Consumers tolerate extra fields; producers do not remove fields without notice.
- CON-I03 Contract tests or schema checks run in CI.
- CON-I04 Field mapping and transformation code is tested, including money, dates, time zones, currencies and nulls.
- CON-I05 Data sync does not overwrite newer data with older data, and conflict rules are written down.

## Observability and control
- OBS-01 Every message has a trace or correlation id across systems.
- OBS-02 Dashboards and alerts: failure rate, retry rate, lag, dead-letter size, oldest message age.
- OBS-03 Support can see the history of one message and replay it with an audit record of who did so.
- OBS-04 Admin tools to pause, resume or disable an integration exist and are access controlled and logged.
- OBS-05 Runbooks exist for common failures.

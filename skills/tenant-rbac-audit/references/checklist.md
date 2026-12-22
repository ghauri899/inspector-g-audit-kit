# Tenant isolation and RBAC checklist
Mark every item PASS / FAIL / POSSIBLE / NOT APPLICABLE / COULD NOT CHECK. Based on OWASP ASVS 5.0 (V8 Authorization), OWASP API Security Top 10 2023 (API1, API3, API5), OWASP Multi-Tenant and Authorization cheat sheets, AWS SaaS Lens, NIST RBAC.

## Tenant isolation
- TEN-01 Every tenant-owned table has a tenant key, not null, no default.
- TEN-02 Tenant id for each request comes from the verified session or token, not from client-supplied fields.
- TEN-03 Switching tenants (if allowed) re-checks membership every time.
- TEN-04 Every query on tenant data is tenant-scoped: reads, updates, deletes, counts, joins, aggregates, raw SQL, reports, exports.
- TEN-05 Child tables and join tables carry or inherit the tenant check (an invoice line cannot be reached without its invoice's tenant check).
- TEN-06 A second safety layer exists (row-level security, scoped repository, per-tenant schema or database).
- TEN-07 If Postgres row-level security is used: enabled on all tenant tables, FORCE applied, app role is not superuser and has no BYPASSRLS, tenant setting is transaction-local, and connection pooling cannot leak one tenant's setting to the next request.
- TEN-08 Cache keys, search indexes, queues, object storage paths and logs include the tenant.
- TEN-09 Background jobs and scheduled tasks carry an explicit tenant context.
- TEN-10 File upload and download paths cannot reach another tenant's files (path tricks, guessable URLs, signed URLs without owner check).
- TEN-11 Tenant deletion and data export are scoped and complete.
- TEN-12 (moved to reliability-performance-audit REL-RSL-06: per-tenant limits)
- TEN-13 Error messages, response sizes and timing do not reveal that another tenant's object exists.
- TEN-14 Support, admin and impersonation tools are tenant-aware, need strong auth, and are logged.

## Object-level access (BOLA / IDOR)
- OBJ-01 Every endpoint that takes an object id checks the caller may access that object.
- OBJ-02 The check happens on the server, in the same step as loading the object.
- OBJ-03 List, search, export, bulk and report endpoints filter by ownership.
- OBJ-04 Nested resources check the full chain (tenant, parent, child).
- OBJ-05 GraphQL: resolvers and nested fields check access; introspection and batching are controlled.
- OBJ-06 Ids in webhooks, signed links and email links cannot be swapped for another object.

## Property-level access
- PRP-01 Responses return only fields the caller may see (no extra internal fields, hashes, flags).
- PRP-02 Create and update endpoints reject fields the caller may not set (role, tenant_id, owner, price, status, balance). Check for mass assignment and "update everything from the body".
- PRP-03 Sensitive fields are masked for lower roles.

## Function-level access (BFLA) and roles
- RBAC-01 Every route has an explicit access rule; the default for a new route is deny.
- RBAC-02 Admin and internal endpoints are protected by role checks on the server, not just hidden in the UI.
- RBAC-03 Changing HTTP method (GET to PUT to DELETE) does not bypass a check.
- RBAC-04 Role and permission definitions are in one place, documented, and match what the UI shows.
- RBAC-05 Roles are based on job functions and follow least privilege; no "everyone is admin".
- RBAC-06 Role explosion check: count roles, look for near-duplicates and one-off exception roles.
- RBAC-07 Users cannot grant themselves or others more privilege than they hold; role changes need authorization and are logged.
- RBAC-08 Owner or last-admin cannot be removed or demoted by lower roles; the tenant always has an owner.
- RBAC-09 Invitations and sign-up cannot attach a user to the wrong tenant or role (email domain tricks, reused invite links, invite tokens not bound to email).
- RBAC-10 API keys, service accounts and tokens have scopes, owners, expiry, and cannot outrank their creator.
- RBAC-11 Permission changes take effect quickly: sessions and tokens do not keep old roles for long after removal.
- RBAC-12 Authorization logic is not copy-pasted inline across many files (a sign of missed spots); one shared enforcement point is used.
- RBAC-13 Policy engine (OPA, Cedar, OpenFGA or custom): policies are version-controlled, tested, default deny, and decisions can be explained and logged.

## Separation of duties (important for money and approvals)
- SOD-01 The person who creates a payment, refund, credit, vendor or price change cannot also approve it.
- SOD-02 The person who changes roles cannot also approve their own access.
- SOD-03 Developers do not have standing production write access to financial data.
- SOD-04 Conflicting role combinations are blocked or flagged (list them).

## Session and token basics that affect authorization
- AUTHZ-S01 Tokens carry only what is needed and are checked on every request (signature, expiry, audience, issuer).
- AUTHZ-S02 Logout, password change and role removal revoke access.
- AUTHZ-S03 Sensitive actions require recent re-authentication or MFA.

## Logging
- LOG-01 Access denials, role changes, impersonation and admin actions are logged with who, what, when, tenant.
- LOG-02 Logs cannot be edited by the people they record.

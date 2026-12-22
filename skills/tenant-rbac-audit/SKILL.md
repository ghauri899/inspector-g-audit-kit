---
name: tenant-rbac-audit
description: Audits tenant isolation, roles and permissions: cross-customer data access (BOLA/IDOR), property and function-level authorization, separation of duties, admin and impersonation tools. Use for RBAC, permissions, multi-tenant or access-control review.
user-invocable: false
---

# Tenant Isolation and RBAC Audit

This is where SaaS products fail most often, and scanners rarely catch it. You must reason about the code AND test with two identities when a safe environment exists.

Start by reading `~/.claude/saas-audit-learnings/learnings.md` if present, and `audit-output/00-system-map.md`. Load the `audit-report` skill for the finding card format.

## Method

1. **Build the permission matrix.** Run `python3 scripts/find_routes.py <project-path>` to list candidate routes (heuristic, may miss some). Complete it by reading the code. Create `audit-output/permission-matrix.md`: one row per entry point with columns: route or operation, who may call it (as coded), who SHOULD be able to call it (from team answers or common sense, mark guesses), where the check happens (file:line, or NONE), what object it touches, how tenant is enforced.
2. **Find the gaps.** Every row where the check is NONE, weaker than the intended rule, or only in the front end is a candidate finding.
3. **Trace the tenant id.** For each query that reads or writes tenant-owned data, confirm the tenant filter comes from the verified login, never from something the client can set. A tenant id in the URL, body or header is only a choice the user is requesting; the server must confirm they belong to it.
4. **Check the layers.** Isolation should not depend on every developer remembering a filter. Look for a second layer (database row-level security, a scoped query helper, separate schemas).
5. **Two-identity tests** (only on staging or local, with the user's OK). With account A in tenant 1 and account B in tenant 2, plus a low-role and an admin user in the same tenant, try: reading B's objects by id, changing B's objects, listing endpoints (do they leak counts or ids), exports, file downloads, search, background jobs, webhooks, and caches. Also try low-role calling admin functions. Save requests and responses to `audit-output/evidence/`.
6. **Walk the checklist** in `references/checklist.md`. Mark every item.
7. Hand all candidates to `finding-verifier`.

## Things veterans always check
- Object checks in lists and exports, not only in "get one" endpoints.
- Fields that should not be settable (role, tenant_id, price, is_admin) via mass assignment.
- IDs: sequential and guessable ids make attacks easy, but unguessable ids are NOT a fix for missing checks.
- Support or "impersonate user" tools and how they are logged.
- Caches, search indexes, file storage paths, and queues: do they include the tenant in the key.
- Background jobs that run without a user: which tenant do they act as.

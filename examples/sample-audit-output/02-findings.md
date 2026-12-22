# Findings

### [RBAC-001] Any customer can read any invoice

| | |
|---|---|
| **Severity** | Critical |
| **Confidence** | Confirmed |
| **Area** | Tenant and roles |
| **Where** | `src/routes/invoices.js:42` |
| **Related** | none |

**What is wrong (in plain words)**
The server returns an invoice for any id and never checks which customer owns it.

**Why it matters**
Customer A can open Customer B's invoice by changing the number in the address. Invoices hold names, addresses and amounts.

**How we know (evidence)**
Request `GET /invoices/1042` as tenant 1 returned an invoice from tenant 2. See `evidence/rbac-001.txt`.

**How to fix it**
1. Add the tenant to the query: `WHERE id = :id AND tenant_id = :tenant`.
2. Take the tenant from the login session, never from the request.
3. Add a test that logs in as two tenants.

**How to check the fix worked**
Log in as tenant 1 and request tenant 2's invoice. It must return 404.

**Fix effort**: Small

### [ACC-004] A refund can be bigger than the payment

| | |
|---|---|
| **Severity** | High |
| **Confidence** | Possible |
| **Area** | Accounting |
| **Where** | `billing/refunds.py:88` |
| **Related** | none |

**What is wrong (in plain words)**
Nothing checks that all refunds for a payment add up to at most the amount paid.

**Why it matters**
The company could pay out more than it received, and the books would not match the provider.

**How we know (evidence)**
No check found in `refunds.py`. A database constraint could exist; migrations were not provided.

**How to fix it**
1. Sum existing refunds inside the same transaction.
2. Reject the refund if the new total is above the payment.
3. Add a database check or lock to stop two refunds at the same time.

**How to check the fix worked**
Send two refunds that together exceed the payment. The second must fail.

**Fix effort**: Medium

### [SEC-007] Password reset links never expire

| | |
|---|---|
| **Severity** | High |
| **Confidence** | Confirmed |
| **Area** | Security |
| **Where** | `auth/reset.ts:30` |
| **Related** | none |

**What is wrong (in plain words)**
Reset tokens stay valid forever and can be used more than once.

**Why it matters**
An old email or leaked link lets someone take over an account months later.

**How we know (evidence)**
Token row has no `expires_at` and is not deleted after use.

**How to fix it**
1. Add an expiry (30 minutes).
2. Delete the token when used.
3. End other sessions after a reset.

**How to check the fix worked**
Use a reset link twice. The second use must fail.

**Fix effort**: Small

### [INT-003] Stripe webhook does not check the signature

| | |
|---|---|
| **Severity** | Critical |
| **Confidence** | Confirmed |
| **Area** | Integrations |
| **Where** | `webhooks/stripe.js:12` |
| **Related** | none |

**What is wrong (in plain words)**
Anyone who knows the URL can send a fake 'payment succeeded' message.

**Why it matters**
A fake message can mark an unpaid invoice as paid and unlock the service for free.

**How we know (evidence)**
The handler parses the body and updates the invoice without any signature check.

**How to fix it**
1. Verify the `Stripe-Signature` header using the raw body.
2. Reject messages older than 5 minutes.
3. Store event ids and ignore repeats.

**How to check the fix worked**
Send an unsigned request. It must return 400.

**Fix effort**: Small

### [INF-002] Database backups were never test-restored

| | |
|---|---|
| **Severity** | Medium |
| **Confidence** | Confirmed |
| **Area** | Infrastructure |
| **Where** | `infra/backup.tf` |
| **Related** | none |

**What is wrong (in plain words)**
Backups run every night but nobody has tried restoring one.

**Why it matters**
A backup that cannot be restored is the same as no backup.

**How we know (evidence)**
No restore runbook or test record found.

**How to fix it**
1. Restore last night's backup into a test database.
2. Write down how long it took.
3. Repeat every quarter.

**How to check the fix worked**
Keep the restore record in the repo.

**Fix effort**: Medium

### [SEC-011] Admin page hidden only in the menu

| | |
|---|---|
| **Severity** | Medium |
| **Confidence** | Possible |
| **Area** | Security |
| **Where** | `web/src/Menu.tsx:55` |
| **Related** | none |

**What is wrong (in plain words)**
The admin link is hidden for normal users, but the page itself may not check the role.

**Why it matters**
Hiding a link does not protect a page.

**How we know (evidence)**
Server route not located yet; check `/admin/*` handlers.

**How to fix it**
1. Add a role check to every `/admin` route on the server.

**How to check the fix worked**
Open `/admin` as a normal user.

**Fix effort**: Small

### [INF-009] Debug mode is on in the staging config

| | |
|---|---|
| **Severity** | Low |
| **Confidence** | Confirmed |
| **Area** | Infrastructure |
| **Where** | `config/staging.yml:4` |
| **Related** | none |

**What is wrong (in plain words)**
Debug mode shows detailed errors.

**Why it matters**
Error pages can leak file paths and settings.

**How we know (evidence)**
`debug: true` in staging.

**How to fix it**
1. Set `debug: false`.

**How to check the fix worked**
Trigger an error and check the page.

**Fix effort**: Small

### [ACC-010] Invoice numbers have gaps

| | |
|---|---|
| **Severity** | Info |
| **Confidence** | Possible |
| **Area** | Accounting |
| **Where** | `billing/numbering.py` |
| **Related** | none |

**What is wrong (in plain words)**
Numbers skip when an invoice is cancelled.

**Why it matters**
Some tax rules need gap-free numbers.

**How we know (evidence)**
Seen in test data only.

**How to fix it**
1. Ask the finance team whether gap-free numbering is required.

**How to check the fix worked**
Create and cancel an invoice.

**Fix effort**: Small


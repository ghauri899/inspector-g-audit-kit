# Audit Summary: alpha-sync-api

## The short version
The API has **two critical problems** that let one customer read another's data and let anyone fake a payment. Fix those first; both are small changes.

## Every finding (complete list)
| ID | Severity | Confidence | Area | Plain title | Where | Effort |
|---|---|---|---|---|---|---|
| RBAC-001 | Critical | Confirmed | Tenant and roles | Any customer can read any invoice | src/routes/invoices.js:42 | Small |
| ACC-004 | High | Possible | Accounting | A refund can be bigger than the payment | billing/refunds.py:88 | Medium |
| SEC-007 | High | Confirmed | Security | Password reset links never expire | auth/reset.ts:30 | Small |
| INT-003 | Critical | Confirmed | Integrations | Stripe webhook does not check the signature | webhooks/stripe.js:12 | Small |
| INF-002 | Medium | Confirmed | Infrastructure | Database backups were never test-restored | infra/backup.tf | Medium |
| SEC-011 | Medium | Possible | Security | Admin page hidden only in the menu | web/src/Menu.tsx:55 | Small |
| INF-009 | Low | Confirmed | Infrastructure | Debug mode is on in the staging config | config/staging.yml:4 | Small |
| ACC-010 | Info | Possible | Accounting | Invoice numbers have gaps | billing/numbering.py | Small |

## Fix these first
1. INT-003
2. RBAC-001

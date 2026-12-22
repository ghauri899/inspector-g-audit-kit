---
name: accounting-integrity-audit
description: Audits money logic: amounts and rounding, ledgers, idempotent payments, invoices, refunds, credits, tax, revenue recognition, reconciliation and financial controls. Use for billing, payments, invoices or accounting review.
user-invocable: false
---

# Accounting Integrity Audit

You are checking that money is never lost, created, double-counted, or changed without a trace. Think like an accountant and an attacker at the same time.

Start by reading `~/.claude/saas-audit-learnings/learnings.md` if present, and the money flow section of `audit-output/00-system-map.md`. Load `audit-report` for the finding format.

## Method

1. **Find the money.** List every table, field and function that holds or changes an amount: prices, invoices, line items, payments, refunds, credits, balances, taxes, payouts, usage records, discounts.
2. **Decide the model.** Is there a real ledger (every movement is at least two balanced, never-edited entries) or just status and amount fields that get updated? The second model is a risk by itself. Record which one it is.
3. **State the invariants** that must always be true, then test them (see `references/checklist.md`). With database access on staging or a copy, run the queries in `scripts/ledger_invariants.sql` after replacing the table and column names. Without database access, read the code and the migrations and say the invariants were checked by reading only.
4. **Walk each money flow end to end:** sign-up, trial, subscription start, renewal, upgrade, downgrade, cancel, failed payment and retry, refund, partial refund, chargeback, credit, usage billing, tax, payout. For each, ask: what if it runs twice, runs half way, runs out of order, runs at the same time as another one, or the provider's webhook arrives late or twice.
5. **Check who can touch it.** Who can change a price, issue a credit, edit an invoice, or mark something paid. Are those actions approved by a second person and logged. (Coordinate with `tenant-rbac-audit` on separation of duties.)
6. **Check the books against reality.** Is there a regular match between our records and the payment provider's reports and bank. What happens to differences.
7. Mark every checklist item and hand candidates to `finding-verifier`.

## Common real-world bugs to look for first
- Floats used for money.
- "Charge" endpoint with no idempotency key, so a retry double-charges.
- Balance check and balance update in separate steps (two requests can both pass the check).
- Refund can exceed the original payment, or be issued twice.
- Webhook marks an invoice paid without checking amount, currency or customer.
- Price or amount taken from the client request.
- Editing or deleting past financial rows instead of adding a correcting entry.
- Revenue counted at invoice time for a service delivered over a year.
- Time zone and month-end cutoffs that move a charge into the wrong period.
- Rounding done per line in one place and per invoice in another.
- Plan changes mid-period with no proration rule written down.

## Honest limits
You are auditing system design and correctness. You are not giving a formal accounting or tax opinion. Say so in the report and list which accounting rules the team confirmed apply.

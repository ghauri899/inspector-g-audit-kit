# Accounting integrity checklist
Mark every item PASS / FAIL / POSSIBLE / NOT APPLICABLE / COULD NOT CHECK.

## Money representation
- MON-01 Money is stored as integer minor units (cents) or a fixed-precision decimal, never float or double.
- MON-02 Every amount is stored with its currency code.
- MON-03 Arithmetic across different currencies is blocked or uses a stored exchange rate with a timestamp.
- MON-04 One documented rounding rule, used everywhere (per line vs per invoice, rounding mode).
- MON-05 Negative amounts, zero amounts and very large amounts are validated.
- MON-06 Amounts and prices are set by the server, never trusted from the client request.

## Ledger and double entry
- LED-01 Every money movement is recorded as balanced entries (total debits equal total credits).
- LED-02 The database or one central function refuses to save an unbalanced transaction.
- LED-03 Ledger entries are append-only: no updates, no deletes. Corrections are new reversing entries.
- LED-04 Account balances can be rebuilt exactly from entries. Stored balances match the rebuilt ones.
- LED-05 Each entry links to its cause (invoice, payment, refund, adjustment) and to who or what created it.
- LED-06 Chart of accounts is defined and each account has a type (asset, liability, equity, revenue, expense).
- LED-07 Customer funds held (prepaid credit, wallet) are tracked as a liability, not as revenue.
- LED-08 Period close exists: closed months cannot be changed except by a logged, approved adjustment.
- LED-09 If there is no ledger (only status fields): record this as a design finding, and list which invariants cannot be proven.

## Duplicate and concurrent actions
- IDM-01 Every create-payment, charge, refund, credit and payout action accepts an idempotency key, and repeated requests return the same result.
- IDM-02 A unique database constraint stops the same external event or payment id being recorded twice.
- IDM-03 Balance checks and updates happen in one atomic step (transaction with lock, or conditional update). Test: two simultaneous requests cannot both spend the same balance.
- IDM-04 Multi-step operations (charge, then record, then grant access) can be safely resumed or reversed if a step fails.
- IDM-05 Money-moving background jobs are safe to run twice.
- IDM-06 The "charge succeeded at provider but our database save failed" case is handled and reconciled.

## Invoices, refunds, credits
- INV-01 Invoice numbers are unique, sequential where law requires, and gap-free where required.
- INV-02 Issued invoices cannot be edited. Changes happen through credit notes.
- INV-03 Refund total cannot exceed amount paid; partial refunds tracked; double refund blocked.
- INV-04 Credits and discounts have expiry, caps, and cannot be stacked beyond rules.
- INV-05 Proration rules for upgrades, downgrades and cancels are written down and implemented the same way everywhere.
- INV-06 Failed payments follow a defined retry and dunning path, and access rules are clear.
- INV-07 Free trials, coupons and promo codes cannot be abused to get unlimited free service.
- INV-08 Usage metering: usage events are deduplicated, tied to a tenant, timestamped, and cannot be altered by the customer.

## Tax
- TAX-01 Tax is calculated from rules for the customer's place, using a maintained source.
- TAX-02 Tax is stored as its own line with rate and basis, not hidden in the price.
- TAX-03 Tax-exempt status needs evidence and an authorised approver.
- TAX-04 Records needed for tax reports are kept for the required years.

## Revenue recognition (if the business must follow GAAP or IFRS)
- REV-01 Billing and revenue recognition are separate. Cash received for a future service is held as deferred revenue (a liability).
- REV-02 Recognised revenue follows the service period (usually evenly over a subscription term), not the invoice date.
- REV-03 Contract changes (upgrade, downgrade, extension, partial refund) trigger a recalculation of the schedule, and the classification rule is documented.
- REV-04 Multi-part contracts (software plus setup plus support) have a documented way to split the price.
- REV-05 Usage-based and variable charges follow a documented estimate and true-up rule.
- REV-06 Every revenue journal can be traced back to a contract and an invoice.
- REV-07 Deferred revenue balance equals the sum of unrecognised schedule amounts.

## Reconciliation and reporting
- REC-01 Payments are matched against the provider's settlement reports on a schedule.
- REC-02 Unmatched items go to a visible queue with an owner and age.
- REC-03 Differences are written back as explicit adjustment entries, not fixed silently.
- REC-04 Subledger totals (invoices, customer balances) tie to the general ledger.
- REC-05 Reports (revenue, receivables, ageing) can be reproduced for any past date.

## Access, approvals and trail (financial IT controls)
- ACC-01 Roles that create and approve financial changes are separate people.
- ACC-02 Manual adjustments, price changes, credits and refunds above a limit need a second approver.
- ACC-03 Direct database edits to financial tables in production are blocked or fully logged.
- ACC-04 Audit trail records who, what, before and after, when, and why, and cannot be changed by the people it records.
- ACC-05 Changes to billing code and configuration go through reviewed, tracked changes, and developers cannot push straight to production alone.
- ACC-06 User access to financial functions is reviewed on a schedule and removed when people leave.
- ACC-07 Provider API keys and webhook secrets are stored securely, scoped to least privilege, and rotated.
- ACC-08 Backups of financial data are encrypted, restorable and tested.

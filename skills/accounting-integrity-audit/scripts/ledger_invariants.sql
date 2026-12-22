-- Ledger invariant checks. READ-ONLY queries.
-- Replace the placeholder names with the project's real tables and columns,
-- run on staging or a copy of production, never edit data with these.
-- Each query should return ZERO rows. Any row returned is a finding candidate.
--
-- Assumed shape (adapt as needed):
--   ledger_entries(id, transaction_id, account_id, direction, amount_minor, currency, created_at)
--       direction is 'debit' or 'credit'
--   accounts(id, tenant_id, type, balance_minor, currency)
--   payments(id, external_id, invoice_id, amount_minor, currency, status)
--   invoices(id, tenant_id, total_minor, currency, status)
--   refunds(id, payment_id, amount_minor)

-- 1. Unbalanced transactions (LED-01, LED-02)
SELECT transaction_id, currency,
       SUM(CASE WHEN direction = 'debit'  THEN amount_minor ELSE 0 END) AS debits,
       SUM(CASE WHEN direction = 'credit' THEN amount_minor ELSE 0 END) AS credits
FROM ledger_entries
GROUP BY transaction_id, currency
HAVING SUM(CASE WHEN direction = 'debit'  THEN amount_minor ELSE 0 END)
    <> SUM(CASE WHEN direction = 'credit' THEN amount_minor ELSE 0 END);

-- 2. Stored balance does not match entries (LED-04)
SELECT a.id, a.balance_minor AS stored,
       COALESCE(SUM(CASE WHEN e.direction = 'debit' THEN e.amount_minor ELSE -e.amount_minor END), 0) AS rebuilt
FROM accounts a
LEFT JOIN ledger_entries e ON e.account_id = a.id
GROUP BY a.id, a.balance_minor
HAVING a.balance_minor <> COALESCE(SUM(CASE WHEN e.direction = 'debit' THEN e.amount_minor ELSE -e.amount_minor END), 0);
-- NOTE: sign convention depends on account type. Adjust for liability and revenue accounts.

-- 3. Duplicate external payment ids (IDM-02)
SELECT external_id, COUNT(*) FROM payments
WHERE external_id IS NOT NULL
GROUP BY external_id HAVING COUNT(*) > 1;

-- 4. Refunds larger than the payment (INV-03)
SELECT p.id, p.amount_minor AS paid, SUM(r.amount_minor) AS refunded
FROM payments p JOIN refunds r ON r.payment_id = p.id
GROUP BY p.id, p.amount_minor
HAVING SUM(r.amount_minor) > p.amount_minor;

-- 5. Invoice marked paid but payments do not add up (WEBHOOK trust, INV)
SELECT i.id, i.total_minor, COALESCE(SUM(p.amount_minor), 0) AS paid
FROM invoices i
LEFT JOIN payments p ON p.invoice_id = i.id AND p.status = 'succeeded'
WHERE i.status = 'paid'
GROUP BY i.id, i.total_minor
HAVING COALESCE(SUM(p.amount_minor), 0) <> i.total_minor;

-- 6. Currency mismatch between invoice and its payments (MON-02, MON-03)
SELECT p.id, p.currency AS payment_currency, i.currency AS invoice_currency
FROM payments p JOIN invoices i ON i.id = p.invoice_id
WHERE p.currency <> i.currency;

-- 7. Zero or negative amounts where they should not exist (MON-05)
SELECT id, amount_minor FROM payments WHERE amount_minor <= 0;
SELECT id, amount_minor FROM ledger_entries WHERE amount_minor <= 0;

-- 8. Gaps in sequential invoice numbers (INV-01); adapt to the numbering scheme
-- SELECT s.n FROM generate_series((SELECT MIN(number) FROM invoices),
--                                 (SELECT MAX(number) FROM invoices)) s(n)
-- LEFT JOIN invoices i ON i.number = s.n WHERE i.id IS NULL;

-- 9. Ledger rows that were modified after creation (LED-03), if updated_at exists
-- SELECT id FROM ledger_entries WHERE updated_at IS NOT NULL AND updated_at > created_at;

-- 10. Cross-tenant money links (tenant isolation on money)
SELECT p.id FROM payments p
JOIN invoices i ON i.id = p.invoice_id
JOIN accounts a ON a.id = i.tenant_id  -- adapt: compare tenant of payer account vs invoice
WHERE FALSE;  -- placeholder: write the tenant comparison for this schema

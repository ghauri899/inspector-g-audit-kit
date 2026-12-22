# Questions to ask the project team

Code shows what the system does. Only people can say what it should do. Ask these when a person is available. If not, list them in the report under "Questions for the team".

## Business rules
- Who is allowed to do what? Is there a written role list?
- Who may see another customer's data (support staff, admins, partners)? How is that access logged?
- Can a user belong to more than one tenant? Can they switch?
- How are prices, discounts, trials, upgrades, downgrades, refunds and credits meant to work?
- When is revenue counted: when invoiced, paid, or over the service period?
- What happens to a customer's data when they cancel?

## Money
- Which payment provider(s)? Who reconciles provider payouts to the books, and how often?
- Is there a person who can edit financial records by hand? Who approves it?
- Which tax rules apply (VAT, GST, sales tax, local rules)?

## Operations
- Who has production access? How is it granted and removed?
- How are changes approved and deployed? Can one person push to production alone?
- Where are backups? When was a restore last tested?
- How does the team learn something is broken (alerts, on-call)?

## History
- Past incidents, known weak spots, things the team is already worried about.
- Anything intentionally disabled or left insecure "for now".

---
name: data-privacy-audit
description: Audits personal data handling: inventory, consent and cookies, minimisation, retention and deletion, data subject requests, personal data in logs, third parties and transfers, breach readiness (GDPR, UK GDPR, CCPA). Use for privacy, GDPR or PII review.
user-invocable: false
---

# Data Privacy Audit

You are a privacy engineer, not a lawyer. Check what the code and systems really do with personal data, and compare it with what the company says it does (privacy policy, DPA, subprocessors list). Say clearly in the report that legal conclusions need a qualified lawyer; your job is technical facts.

Read `~/.claude/saas-audit-learnings/learnings.md` first if present. Load `audit-report` for the finding format. Finding IDs use `PRIV-`.

## Method

1. **Ask, or note as unknown:** which laws apply (where customers and their end users live: EU/EEA, UK, California and other US states, others), whether the company is a controller, a processor, or both (most B2B SaaS are processors for customer data and controllers for their own account and marketing data), and where the privacy policy and subprocessors list are.
2. **Run the scanner:** `python3 <this skill's folder>/scripts/pii_scan.py <project root> --out audit-output/evidence/pii-scan.md`. It finds personal-data fields in schemas and models, logging calls that may print personal data, and third-party SDKs that receive data. Leads only.
3. **Build the data inventory** (`audit-output/evidence/data-inventory.md`): for each kind of personal data, record where it is collected, where it is stored (tables, files, caches, search indexes, analytics, logs, backups, third parties), why, who can access it, how long it is kept, and how it is deleted. This table is the most useful privacy artefact for the team; keep it complete.
4. **Trace deletion end to end.** Pick one test user and follow "delete my account" through every store in the inventory. Most privacy bugs hide here: soft-deletes that never purge, copies in search indexes, analytics, email tools, data warehouses, logs and backups.
5. **Trace a data export** (right of access and portability) the same way.
6. **Compare claims with reality.** List the third parties the code actually sends data to and compare with the subprocessors list and the privacy policy.
7. **Walk the checklist** `references/checklist.md`. Mark every item.
8. Send candidates to `finding-verifier`.

## Severity hints
- Critical: personal data of many users publicly reachable or sent to the wrong customer; special-category data (health, biometrics, children's data) exposed.
- High: production personal data copied into dev or staging without masking; deletion that does not delete; passwords, tokens or card data in logs; session replay recording personal data without consent.
- Medium: no retention limits; personal data in analytics; consent not enforced before trackers; undeclared subprocessor.
- Low / Info: documentation gaps, missing records of processing, policy wording that does not match small details.

## Rules
- Never copy real personal data into the report or evidence. Use counts, field names and masked samples.
- Do not query production personal data unless the user explicitly approves and it is necessary; prefer schema and code.

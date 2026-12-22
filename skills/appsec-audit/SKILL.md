---
name: appsec-audit
description: Application security audit: login, sessions, tokens, OAuth, injection, business-logic abuse, APIs, files, secrets, crypto, dependencies and supply chain, logging (OWASP ASVS 5.0, Top 10, API Top 10). Use for security review or vulnerability hunting.
user-invocable: false
---

# Application Security Audit

Covers everything security-related EXCEPT tenant and role issues (use `tenant-rbac-audit`), money logic (`accounting-integrity-audit`), infrastructure (`infra-audit`), integrations (`integration-broker-audit`), frontend and Next.js server boundary (`frontend-audit`), personal data handling (`data-privacy-audit`) and LLM features (`ai-features-audit`). If you stumble on one of those, record it and pass it to the right skill.

Read `~/.claude/saas-audit-learnings/learnings.md` first if present. Load `audit-report` for the finding format.

## Method

1. **Run tools first, then think.** If installed, run Semgrep (`semgrep --config auto`), a secrets scanner (gitleaks or trufflehog), and a dependency audit (npm audit, pip-audit, osv-scanner, or the stack's equivalent). Save raw outputs to `audit-output/evidence/`. Tool output is a list of leads, not findings. Every lead goes to `finding-verifier`. If a tool is missing, note it in `04-not-checked.md` and continue with manual review.
2. **Follow the data.** From each entry point in the system map, follow user-controlled input to where it is used: database queries, shell commands, file paths, templates, URLs the server fetches, redirects, deserialisation, HTML output, emails, logs.
3. **Think like an abuser.** For each business feature ask how it could be misused in a way the code allows but the business does not intend (skipping a step, repeating an action, using a trial many times, sending huge inputs, automating a flow).
4. **Walk the checklist** `references/checklist.md`, marking every item.
5. **Review the dependencies and build chain.** Look for abandoned or unusual packages, install scripts, unpinned versions, and CI steps that run untrusted code.
6. Send all candidates to `finding-verifier`.

## Rules
- Do not run exploits against anything except a local or staging copy the user approved.
- Do not guess. If you cannot trace input to danger, mark POSSIBLE and say what you could not see.

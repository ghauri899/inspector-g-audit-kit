---
name: finding-verifier
description: Quality gate that re-checks every candidate audit finding against the code, labels it Confirmed, Possible or Rejected, and merges duplicates. Use before writing any audit report or when asked if an issue is real.
user-invocable: false
---

# Finding Verifier

AI audits fail in two ways: inventing problems that are not real, and hiding real ones among noise. This gate fixes the first without causing the second. **Nothing is deleted.** Weak findings are labelled, not dropped.

## For each candidate finding

Work as a skeptic who has not seen the earlier reasoning. Re-read the code yourself.

1. **Does the code really say that?** Open the exact file and line. Quote the lines. If you cannot find them, REJECT with reason "not found in code".
2. **Is there a guard elsewhere?** Search for middleware, decorators, base classes, database policies, gateway rules, framework defaults, input validators, and config that would stop the problem. List what you checked.
3. **Can an attacker or a mistake actually reach it?** Trace from an entry point to the line. Who can call it, with what role, with what input.
4. **Can we prove it?** If a staging or local environment is available, write the smallest safe test (request, query, unit test) and record the result in `audit-output/evidence/`. If not available, say so.
5. **How bad is it really?** Re-rate severity using the scale in the audit-report skill. Consider: how many customers, what data or money, how easy, any needed access.

## Labels

- **CONFIRMED**: proved by a test or by a complete, checked path in code with no guard found.
- **POSSIBLE**: looks wrong but a guard, a runtime setting, or business intent could not be ruled out. State exactly what check would settle it and who can do it.
- **REJECTED**: shown to be safe. Keep a one-line reason in the Checked and Found Safe list, so the team knows it was looked at.

## Rules

- A guard in front-end code only does not count as a guard.
- A comment saying "this is safe" does not count as proof.
- "The framework handles it" must name the exact feature and version, and you must see it enabled.
- If two findings have the same root cause, keep both as entries but link them, and fix once.
- Record each label change and the reason. The retro step uses this to learn.

## Merge duplicates across areas

Several area skills can report the same root cause (for example a missing tenant filter found by tenant-rbac-audit, nestjs-audit and ai-features-audit). Before the report, group findings by root cause and location. Keep one finding with the most precise ID and evidence, list the other IDs under Related, and mark the others REJECTED with reason "duplicate of <ID>". Nothing is lost, and the count of findings stays honest.

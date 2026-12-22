---
name: audit-retro
description: Makes the audit kit improve itself: records right, wrong and missed findings in a learnings file and proposes checklist edits for approval. Use at the end of an audit, when a finding was wrong or missed, or to update the kit's standards.
user-invocable: false
---

# Audit Retro (self-improvement)

The kit improves in two safe ways. It never edits its own instructions without the user saying yes.

## 1. Learnings file (automatic, low risk)

Location: `~/.claude/saas-audit-learnings/learnings.md`. If it does not exist, create the folder and copy `assets/learnings-template.md` from this skill's folder. This is outside the skill folders, so updating it never breaks a skill. Every audit skill reads it at the start.

After each audit:
1. Ask the user to mark each finding: **Correct**, **False alarm**, or **Already known**. Also ask: "What did we miss that you found yourself?" Keep it quick; a table works.
2. Read the verifier's log of labels it changed.
3. Append dated entries in these groups:
   - `FALSE-ALARM`: pattern, why it was wrong, how to avoid it (example: "Framework X auto-scopes queries by tenant, so raw-query check must look for Y first").
   - `MISSED`: what was missed, where it hid, a new check that would have found it.
   - `STACK-NOTE`: facts about a framework or library worth remembering.
   - `CONFIRMED-PATTERN`: a real issue type worth checking early next time.
4. Never store client secrets, personal data, or the client's name. Describe patterns, not people.

## 2. Checklist edits (proposed, needs approval)

When the same lesson shows up twice, or the user says a check is missing:
1. Draft the exact edit: which skill file, which checklist, the new or changed line.
2. Show it as a before and after diff in plain words and explain why.
3. Apply only after the user approves. Where to apply depends on how the kit was installed:
   - **Installed with install.sh** (skills in `~/.claude/skills/`): edit the file there. Before editing, copy the old file into `~/.claude/saas-audit-backups/` (never next to the skill, or it loads twice). Also offer to send the improvement upstream (next point), or it will be overwritten by the next update.
   - **Installed as a plugin** (skills under `~/.claude/plugins/`): do NOT edit the plugin cache; it is replaced on update. Instead write the change as a ready-to-paste GitHub issue or pull request description for the kit repository (https://github.com/ghauri899/inspector-g-audit-kit), and keep the lesson in the learnings file meanwhile.
   - Never include client names, code or data in anything sent upstream. Describe the pattern only.
4. Add a line to `~/.claude/saas-audit-learnings/changelog.md` with date, file, and reason.

## 3. Freshness check (every few months, or when asked)

Search the web for new versions of the standards the kit relies on (OWASP ASVS, OWASP API Security Top 10, OWASP Top 10, OWASP cheat sheets including the Next.js cheat sheet, OWASP Top 10 for LLM Applications and for Agentic Applications, WCAG and EN 301 549, Core Web Vitals metrics and thresholds, PCI DSS, SOC 2 criteria, GDPR guidance, EU AI Act guidelines, cloud benchmark updates, Rails and NestJS security announcements, EU and UK consumer rules on subscriptions and dark patterns). Compare with the version numbers named in the checklists. If something is newer, propose edits the same way as above. Do not change anything without approval, and cite the source for each proposed change.

## Guard rails
- Learnings are advice, not orders. If a learning conflicts with what the code in front of you shows, trust the code and note the conflict.
- Do not remove a checklist item because it produced a false alarm. Instead add a note on how to recognise the safe case.
- Keep the learnings file tidy. Merge duplicates monthly and keep entries short.

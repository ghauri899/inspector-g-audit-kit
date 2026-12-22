# 03-summary.md template

# Audit Summary: <project name>
Date: <date> | Scope: <areas> | Access used: <code only / staging / cloud read-only>

## The short version
5 lines max in plain words: overall health, the biggest risk, how many issues, what to do first.

## Counts
| Severity | Confirmed | Possible |
|---|---|---|
| Critical | | |
| High | | |
| Medium | | |
| Low | | |
| Info | | |

## Fix these first
1. [ID] one plain sentence
2. [ID] one plain sentence
3. [ID] one plain sentence

## Every finding (complete list)
| ID | Severity | Confidence | Area | Plain title | Where | Effort |
|---|---|---|---|---|---|---|
(one row for every finding, Critical first. Do not leave any out.)

## Suggested fix order
Group by theme so related fixes happen together (example: "one authorization middleware fixes RBAC-001 to RBAC-006").

## Checked and found safe
Short list so the team knows what was reviewed and passed.

## Not checked
Pointer to 04-not-checked.md with the top 3 reasons.

## Glossary
Plain meaning of every technical term used.

---

# 04-not-checked.md template
| What | Why not checked | What is needed to check it |
|---|---|---|

# 01-coverage.md template
| Checklist ID | Item | Status | Finding ID or reason |
|---|---|---|---|

---

# 05-test-plan.md template
Tests to add so each fix stays fixed. One row per Critical, High and Medium finding (Low optional).

## Permission and tenant tests
| Finding | Test to add | Type | Expected result |
|---|---|---|---|
| RBAC-001 | Log in as tenant A, request tenant B's invoice by id | API integration test | 404 or 403, no data in body |

## Money tests
## API and input tests
## End-to-end tests
## Accessibility tests
## Performance and load tests

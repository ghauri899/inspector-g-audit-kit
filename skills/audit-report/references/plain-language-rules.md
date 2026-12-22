# Plain language rules

## Words
- Write the way you would explain it to a smart friend who just started programming.
- Short sentences. One idea per sentence. Say "use" not "utilize".
- The first time a technical term appears, explain it in brackets. Example: IDOR (a bug where changing an ID in the address lets you see someone else's data).
- Every report includes a short glossary at the end for terms used.
- No jargon pile-ups. Bad: "Unauthenticated BOLA via predictable UUIDv1 enumeration". Good: "Anyone can view other customers' invoices by guessing invoice IDs, because the IDs are easy to guess and the server never checks who owns the invoice."
- Say who is affected and what they lose: "any customer can read any other customer's invoices".
- Do not scare and do not soften. State the facts and the risk level.
- Avoid blame. Write "the code does not check" not "the developer forgot".

## Structure
- Same card layout for every finding (see assets/finding-card.md).
- Start each card with one plain sentence: what is wrong.
- Fix steps are numbered, small, and concrete. Include a short safe code example when it helps.
- Give a "how to check the fix worked" step. A fix with no test is not finished.
- Use tables for lists of many items, never long paragraphs.

## Honesty
- Mark confidence: Confirmed, Possible. Explain why.
- If something could not be checked, say so. Never imply it passed.
- Do not include real secrets, tokens or personal data. Mask them.

## Self-check list
- Could a first-year developer act on this card without asking anyone?
- Is the location exact (file and line, or URL and parameter)?
- Does the fix say what to change, not just "improve security"?
- Is the severity word the same as in the scale?

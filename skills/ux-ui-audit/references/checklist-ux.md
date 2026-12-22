# UX checklist
Mark every item PASS / FAIL / POSSIBLE / NOT APPLICABLE / COULD NOT CHECK.
Sources: Nielsen Norman Group's 10 usability heuristics (adapted to SaaS), cognitive walkthrough method, Baymard Institute form and checkout research, EU Directive 2023/2673 (online withdrawal button, from June 2026), the EU Digital Fairness Act proposal (Nov 2026), UK DMCCA 2024 subscription rules, US federal and state auto-renewal and negative-option rules (check current status on the day). Accessibility is in frontend-audit (A11Y); not repeated here.

## Onboarding and first value
- UX-ONB-01 A new user reaches the product's first real value (the "aha" moment) in a few steps, without needing a sales call or docs.
- UX-ONB-02 Sign-up asks only what is needed now; extra profile questions come later or are optional.
- UX-ONB-03 Empty product on day one is not a dead end: sample data, templates, a checklist or a clear first action.
- UX-ONB-04 Email verification, invites and SSO joins do not trap users (expired links have a resend path; the user lands where they meant to go).

## Visibility of system status (heuristic 1)
- UX-STA-01 Every action gives feedback within a moment: saving, saved, failed, syncing, queued. Long jobs (imports, exports, reports) show progress and notify when done.
- UX-STA-02 Background and asynchronous work (sync with integrations, scheduled jobs, AI generation) shows its status and last update time somewhere the user can find.
- UX-STA-03 The user always knows which workspace, organisation or account they are in, especially when they belong to several (prevents doing work in the wrong tenant).

## Match with the real world, language and microcopy (heuristic 2)
- UX-COPY-01 Labels and messages use the customer's words, not internal or technical terms (no database field names, internal codes or jargon).
- UX-COPY-02 Buttons say what they do ("Send invoice", not "Submit" or "OK").
- UX-COPY-03 Error messages say what happened, why, and what to do next, in plain words; they never blame the user or show raw technical errors.
- UX-COPY-04 Numbers, dates, currencies and units are formatted for the user's locale and labelled (time zone shown where it matters).

## User control and freedom (heuristic 3)
- UX-CTL-01 Users can undo or cancel: undo for deletes and bulk changes where possible, cancel on multi-step flows, a way back from every screen.
- UX-CTL-02 Destructive and irreversible actions look different from safe ones and are confirmed (see FE-FORM-06 for the implementation).
- UX-CTL-03 Users can leave and come back to long tasks without losing work (drafts, autosave, resume).

## Consistency and standards (heuristic 4)
- UX-CON-01 The same action has the same name, icon and position everywhere; similar screens follow the same layout.
- UX-CON-02 Platform conventions are followed (links look like links, primary action placement, standard keyboard shortcuts, browser back works).
- UX-CON-03 Terminology is consistent across UI, emails, docs and invoices.

## Error prevention (heuristic 5)
- UX-ERR-01 The design prevents common mistakes: constraints and good defaults instead of free text, previews before sending or publishing, warnings before actions that affect many records or other people.
- UX-ERR-02 Actions that cost money or notify customers (send invoices, emails to all users, charge cards) show exactly what will happen and to whom before they run.

## Recognition rather than recall (heuristic 6)
- UX-REC-01 Users do not have to remember information from one screen to use on another (IDs, codes, settings); context is shown where it is needed.
- UX-REC-02 Recently used items, saved filters and search help users get back to their work quickly.

## Flexibility and efficiency (heuristic 7)
- UX-EFF-01 Frequent tasks are fast for experts: keyboard shortcuts or a command menu, bulk actions, saved views, sensible defaults.
- UX-EFF-02 Data-heavy screens (tables, lists) support search, sort, filter, column choice and export, and keep these choices when the user returns.
- UX-EFF-03 Bulk actions show how many items are selected (including "all pages" selections) and report partial failures clearly.

## Aesthetic and minimalist design (heuristic 8)
- UX-MIN-01 Each screen has one clear primary action; secondary actions do not compete with it.
- UX-MIN-02 Screens show what the user needs for the task; rarely used options are tucked away but findable.
- UX-MIN-03 Dashboards answer the user's main questions at a glance and do not bury key numbers among decorative charts.

## Recognise, diagnose and recover from errors (heuristic 9)
- UX-RCV-01 When something fails (payment declined, import errors, integration disconnected), the UI says which items failed, why, and gives a direct way to fix and retry.
- UX-RCV-02 Errors in long forms and imports point to the exact field or row.

## Help and documentation (heuristic 10)
- UX-HLP-01 Contextual help (tooltips, inline hints, links to docs) exists at complex steps; help is reachable from every screen (also WCAG 3.2.6).
- UX-HLP-02 Users can contact support from inside the product, and support can see what the user sees (with permission).

## Navigation and information architecture
- UX-NAV-01 The main navigation reflects the user's tasks, not the internal team structure; there are no orphan pages reachable only by URL.
- UX-NAV-02 Deep links work: sharing a URL opens the same view (filters, tabs, record) for a teammate with access, and shows a clear message to someone without access.
- UX-NAV-03 Search finds records, settings and help, and handles typos.

## Teams, roles and settings (SaaS-specific)
- UX-ORG-01 Inviting teammates, changing roles and removing users is easy for admins and clearly explained (what each role can do).
- UX-ORG-02 When a user lacks permission, the UI explains why and who can grant it, instead of a dead button or a generic error.
- UX-ORG-03 Settings are grouped logically, saved explicitly or clearly auto-saved, and dangerous settings (SSO enforcement, data deletion, API keys) are separated and confirmed.
- UX-ORG-04 Notifications (email, in-app) are useful, not noisy, and users can control them by type.

## Fair design, pricing and subscriptions
- UX-FAIR-01 Pricing, plan limits, trial length and what happens when the trial ends are clear before sign-up and before payment; total price including tax is shown before the user commits.
- UX-FAIR-02 Cancelling or downgrading is as easy as signing up: reachable online, in a few clicks, without forced calls or chats. In the EU a clearly labelled online withdrawal button is required for distance contracts from June 2026; UK and several US states have their own subscription rules. Check the rules for the markets the product sells to on the day of the audit.
- UX-FAIR-03 No dark patterns: pre-ticked boxes for paid extras or marketing consent, confirm-shaming ("No, I don't like saving money"), hidden costs, fake urgency or scarcity, disguised ads, nagging, or making the cheaper or privacy-friendly choice hard to find.
- UX-FAIR-04 Renewal reminders and price-change notices are sent as promised; invoices and receipts are easy to find and download.
- UX-FAIR-05 Account deletion and data export are findable by the user without contacting support (or the process to request them is clear).

## Trust and safety cues
- UX-TRU-01 Security-relevant events are visible to users: active sessions, recent logins, API keys created, connected apps, with a way to revoke.
- UX-TRU-02 AI-generated content and automated actions are labelled, and the user can review before anything is sent or saved (see ai-features-audit).

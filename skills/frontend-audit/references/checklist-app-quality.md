# Frontend checklist: data, forms, errors, privacy, i18n, SEO, build, tests
Mark every item PASS / FAIL / POSSIBLE / NOT APPLICABLE / COULD NOT CHECK. Items marked (moved ...) are owned by another skill: do not mark them here.
Sources: OWASP Next.js Security Cheat Sheet, Next.js Data Security guide, OWASP XSS and DOM-based XSS cheat sheets, OWASP ASVS 5.0 (V3), WCAG 2.2, EN 301 549 v4.1.1, web.dev Core Web Vitals, MDN. The audit-retro skill checks these for newer versions.

## Data, state and network
- FE-DATA-01 Every data view has loading, empty, error and partial states. Errors do not show a blank screen or wrong data.
- FE-DATA-02 Out-of-order responses cannot overwrite newer data (search-as-you-type, filters, tab switches). Requests are cancelled or results are ignored when stale.
- FE-DATA-03 After a mutation the UI refreshes the right data. Optimistic updates roll back on failure and tell the user.
- FE-DATA-04 Double submit is prevented for payments, orders, invites and other one-time actions (button disabled while pending, plus an idempotency key on the server).
- FE-DATA-05 Lists use server-side pagination or virtualisation. The client never loads "all rows" of a table that grows with customers.
- FE-DATA-06 Money is never calculated in floating point in the browser for anything the server will trust. Prices and totals shown come from the server. Client-side totals are display only.
- FE-DATA-07 Dates and times: stored and sent in UTC with time zone, displayed in the user's zone, with correct handling of date-only values (no off-by-one-day bugs around midnight).
- FE-DATA-08 Global state does not keep personal data longer than needed. Persisted stores (`localStorage`, IndexedDB) do not hold sensitive data, or are cleared on logout.
- FE-DATA-09 Real-time channels (WebSocket, SSE, Pusher, Supabase realtime, Firebase listeners) authorise each subscription on the server per user and tenant.
- FE-DATA-10 Direct-to-database clients in the browser (Firebase, Supabase, Appwrite, Hasura) are protected by server-side rules (security rules, RLS) that were actually reviewed. The client being "our app" is not a protection.

## Forms and input
- FE-FORM-01 Client validation mirrors server validation (same rules, ideally a shared schema). The server is the source of truth.
- FE-FORM-02 Errors are shown next to the field, in words, and also announced to screen readers. The user's input is kept after a failed submit.
- FE-FORM-03 Long or important forms warn before leaving with unsaved changes or autosave drafts.
- FE-FORM-04 File inputs check type and size before upload and show progress and errors. The server still validates.
- FE-FORM-05 Password and payment fields use correct `autocomplete` values, allow paste and password managers, and never echo secrets into logs or analytics.
- FE-FORM-06 Destructive actions (delete, cancel subscription, revoke keys) ask for confirmation that names the thing, and offer undo where possible.

## Errors, logging and monitoring
- FE-ERR-01 Error boundaries (`error.tsx`, `global-error.tsx`, React error boundaries) exist at route level, so one broken widget does not blank the app.
- FE-ERR-02 `not-found` and generic error pages exist and do not leak stack traces, internal paths or query details in production.
- FE-ERR-03 Frontend errors are reported to a monitoring tool with release and route tags, and with personal data scrubbed (no request bodies, tokens or form values).
- FE-ERR-04 `console.log` of user objects, tokens or API responses is removed from production builds.
- FE-ERR-05 Network failures and timeouts show a retry path. Offline or flaky connections do not corrupt state.

## Privacy and tracking in the browser
- FE-PRIV-01 (moved to data-privacy-audit PRIV-CON-02: consent before trackers)
- FE-PRIV-02 Session replay tools (LogRocket, FullStory, Hotjar, Sentry Replay, PostHog, Clarity) mask all inputs and sensitive text by default, are disabled on auth, billing and settings pages, and are listed in the privacy policy.
- FE-PRIV-03 Analytics events and page URLs carry no personal data (emails, names, tokens, search terms with personal data, IDs in query strings sent to third parties).
- FE-PRIV-04 The list of third parties the browser talks to (network tab on main pages) matches the privacy policy and subprocessors list.

## Internationalisation and content
- FE-I18N-01 User-facing text is not hard-coded where the product supports more than one language. Plurals, dates, numbers and currencies use locale-aware formatting (`Intl`).
- FE-I18N-02 Right-to-left languages work if supported (logical CSS properties, mirrored icons where needed).
- FE-I18N-03 Currency is shown with the right code and decimals for that currency (not always 2).

## SEO and public pages (only for public, indexable pages)
- FE-SEO-01 Public pages have unique titles, descriptions, canonical URLs, Open Graph tags and a sitemap. App pages behind login and all staging or preview deployments are `noindex` and blocked from search engines.
- FE-SEO-02 Pages that must rank render their main content on the server (not only after client-side JavaScript).

## Build, configuration and code health
- FE-BLD-01 TypeScript `strict` mode is on; `any`, `@ts-ignore` and `eslint-disable` are rare and justified in security, auth and money code.
- FE-BLD-02 Lint (including React Hooks rules and jsx-a11y) and typecheck run in CI and block merging.
- FE-BLD-03 Environment configuration is separate per environment; preview deployments cannot reach production data or production secrets.
- FE-BLD-04 The Node.js version is pinned (`.nvmrc`, `engines`, CI image) and is a supported LTS release.
- FE-BLD-05 Browser support targets are defined (`browserslist`) and match the customers' real browsers.
- FE-BLD-06 Feature flags are evaluated on the server for anything that controls access or price; client-side flags only change the UI.
- FE-BLD-07 A design system or shared components are used for buttons, inputs, modals and tables, so accessibility and behaviour fixes are made once.

## Frontend tests
- FE-TST-01 Critical user journeys (sign-up, login, the main paid workflow, billing, permissions) have end-to-end tests (Playwright or Cypress) that run in CI.
- FE-TST-02 Components with logic (forms, tables, permission-aware UI) have component tests that cover error and empty states, not only the happy path.
- FE-TST-03 Server Actions and Route Handlers have tests that call them directly as: logged out, wrong role, wrong owner, wrong tenant.
- FE-TST-04 Automated accessibility tests (axe) run on key pages in CI.
- FE-TST-05 Visual regression or screenshot tests exist for the main screens if the UI changes often (optional but recommended).
- FE-TST-06 Tests are not flaky; the team trusts a red build.

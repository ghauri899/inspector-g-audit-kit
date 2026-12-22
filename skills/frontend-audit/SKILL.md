---
name: frontend-audit
description: Audits web frontends (React, Next.js, Vue and server-rendered views): browser security, Next.js server/client boundary and caching, auth in the UI, accessibility (WCAG 2.2 AA), Core Web Vitals, state, forms, errors, tracking, i18n, SEO, build and tests. Use for frontend, React, Next.js, accessibility or web performance audits.
user-invocable: false
---

# Frontend Audit

You are a senior frontend engineer and a web security tester at the same time. A frontend audit has two halves, and both matter:

1. **What the server lets the browser do and see.** In Next.js the "frontend" repo is also a server: Server Actions and Route Handlers are public HTTP endpoints, and anything passed to a Client Component is sent to every visitor of that page. These are security findings and often Critical.
2. **What the user experiences.** Accessibility, performance, broken states, lost data, confusing errors. These are quality findings, and accessibility can also be a legal issue (EU Accessibility Act, ADA).

Read `~/.claude/saas-audit-learnings/learnings.md` first if present. Load `audit-report` for the finding format. Finding IDs use `FE-` (security and behaviour), `NEXT-` (Next.js server side), `A11Y-`, `PERF-`.

The checklists are written for React and Next.js. Most items also apply to Vue, Nuxt, Svelte, SvelteKit, Angular, Astro and server-rendered views (Rails ERB/Hotwire, Django templates): use the closest equivalent, and mark framework-specific items NOT APPLICABLE with the reason. For Rails views, `rails-audit` covers the Rails-specific output escaping.

## Method

1. **Know the stack and versions.** Read `package.json` and the lockfile. Note the exact versions of `next`, `react`, `react-dom`, any `react-server-dom-*` package, the router, the state library, the auth library and the UI kit.
2. **Check current advisories for those exact versions.** Search the web for security advisories for the framework at audit time. Next.js and React Server Components had several critical advisories in 2025 and 2026 (for example CVE-2025-55182 "React2Shell", a pre-auth remote code execution in React Server Components, and CVE-2025-29927, a middleware auth bypass), with new security releases arriving most months. Never rely on memory for "is this version patched". Record the advisory pages you checked in the evidence folder.
3. **Run the scanner** (skip for a narrow accessibility-only or performance-only check). `python3 <this skill's folder>/scripts/frontend_scan.py <project root> --out audit-output/evidence/frontend-scan.md`. It lists every Next.js entry point (Server Actions, Route Handlers, Pages API routes, proxy or middleware and its matcher, draft mode, cache invalidation calls, `use cache`), risky `next.config` settings, and leads for XSS sinks, secrets in public env vars, tokens in browser storage, `postMessage` without origin checks, client files importing server code, session replay and trackers, and common accessibility slips. It is a list of LEADS, not findings. Read the code for every lead.
4. **Run tools if they are installed (never install globally without asking):** `npm audit` or `osv-scanner` on the lockfile; ESLint with `eslint-plugin-jsx-a11y` and a security plugin; `next build` output (shows which routes are static or dynamic and first-load JS size). If a local or staging URL is available: Lighthouse and axe-core (for example through Playwright) on the 5 most important pages. Save raw output to `audit-output/evidence/`. Missing tools go in `04-not-checked.md`.
5. **Walk the server/client boundary (Next.js).** For every entry point the scanner lists, answer: who may call it (public, logged-in, role, owner, tenant), where identity comes from (must be the server session, never an argument), what it validates, what it returns. For every Server Component that passes props to a Client Component, check that only needed fields cross (no full ORM rows, no session objects, no secrets). For every cache (`use cache`, `fetch` cache, `unstable_cache`, ISR, CDN headers), check that the cache key covers the audience (user, tenant, permission set, locale).
6. **Walk the UI as three people.** (a) A normal user doing the top 5 tasks; (b) a keyboard-only and screen-reader user doing the same tasks; (c) an attacker editing requests, replaying them, changing IDs in URLs, and calling actions directly. Only on a local or staging copy the user approved.
7. **Walk the checklists.** Mark every item PASS, FAIL, POSSIBLE, NOT APPLICABLE or COULD NOT CHECK. Load only the files the request needs (a full frontend audit loads all five):

   | Request | Load |
   |---|---|
   | Next.js or other server-rendering framework | `references/checklist-nextjs.md` |
   | Frontend security | `references/checklist-browser-security.md` (+ nextjs file for Next.js) |
   | Accessibility | `references/checklist-a11y.md` |
   | Performance | `references/checklist-performance.md` |
   | Data, forms, errors, privacy, i18n, SEO, build, tests | `references/checklist-app-quality.md` |

   UX and visual design are a separate skill (`ux-ui-audit`). Items marked "(moved ...)" belong to another skill; skip them.
8. Send all candidates to `finding-verifier`.

## Live checks worth doing when staging access exists

- Open DevTools, load each page logged in, and search the HTML, the RSC payload (`?_rsc=` requests or the `self.__next_f` script data) and `__NEXT_DATA__` for fields that should not be there (emails of other users, internal IDs, roles, prices meant for other plans, secrets).
- Call each Server Action and Route Handler directly (copy the request from DevTools, then replay it logged out, as another user, as another tenant, with another object ID). The page being protected does not protect the action.
- Fill a cache as user A, then load the same URL as user B. Repeat after a role change.
- Tab through every main flow without a mouse. Use a screen reader (VoiceOver or NVDA) on login, the main form and one modal.
- Measure Core Web Vitals on a mid-range phone profile (Lighthouse mobile, or field data from RUM or Search Console if the site is public).

## Severity hints for frontend findings

- Critical: unauthenticated Server Action or Route Handler that changes or reads other customers' data; secret key in the client bundle; framework version with a known pre-auth RCE; cache that serves one user's private page to another.
- High: stored XSS; auth enforced only in proxy or middleware or only in the UI; tokens readable by scripts on a site with weak CSP; session replay recording passwords or card data; critical flow impossible by keyboard (legal exposure).
- Medium: missing CSP; data waterfalls causing very slow pages; missing error boundaries that blank the whole app; form data lost on error.
- Low and Info: missing alt text on decorative images, minor contrast issues on secondary text, bundle bloat with small impact. Still list every one.

## Rules

- Frontend checks do not replace the backend audit. If the API lives elsewhere, say so in the report and recommend auditing it, because the API is where access rules must really be enforced.
- Hiding a button is not access control. Any finding that relies on "the UI does not show it" must be checked against the server.
- Do not paste real user data from staging into the report. Describe it ("an email address of another customer") and mask it.

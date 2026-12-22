# Frontend checklist: Next.js and framework (server/client boundary, caching, config)
Mark every item PASS / FAIL / POSSIBLE / NOT APPLICABLE / COULD NOT CHECK. Items marked (moved ...) are owned by another skill: do not mark them here.
Sources: OWASP Next.js Security Cheat Sheet, Next.js Data Security guide, OWASP XSS and DOM-based XSS cheat sheets, OWASP ASVS 5.0 (V3), WCAG 2.2, EN 301 549 v4.1.1, web.dev Core Web Vitals, MDN. The audit-retro skill checks these for newer versions.

## Framework version and supply chain
- FE-VER-01 `next`, `react`, `react-dom` and any `react-server-dom-*` package are on a version with no known security advisory. Checked against the official advisory pages on the day of the audit (see SKILL.md step 2). Record versions and the pages checked.
- FE-VER-02 (moved to code-quality-audit CQ-DEP-01: supported framework versions)
- FE-VER-03 (moved to appsec-audit SUP-02: lockfiles)
- FE-VER-04 (moved to appsec-audit SUP-03: install scripts and suspicious packages)
- FE-VER-05 (moved to appsec-audit SUP-03)
- FE-VER-06 (moved to appsec-audit SUP-01: known-vulnerable dependencies)

## Next.js server entry points (each one is a public HTTP endpoint)
- NEXT-01 Inventory complete: every Server Action (`"use server"` files and inline actions), Route Handler (`app/**/route.*`), Pages API route (`pages/api/**`), Draft Mode handler, revalidation handler and proxy/middleware matcher is listed with its intended audience (public, logged in, role, owner, tenant, webhook).
- NEXT-02 Every protected Server Action checks the session itself. It does not rely on the page, layout or proxy that renders its form.
- NEXT-03 Every Server Action and Route Handler validates all arguments on the server with a schema (Zod, Valibot, Yup or equivalent): types, lengths, enums, IDs.
- NEXT-04 Identity, user ID, tenant ID and role are read from the server session, never from arguments, hidden form fields, headers or cookies the client can set. Client-supplied IDs are only used to pick an object, and then ownership is checked.
- NEXT-05 Object-level check on every action that reads or changes a record: this user (and this tenant) may act on this exact object.
- NEXT-06 Server Action return values contain only fields the caller may see (they are serialised to the browser).
- NEXT-07 Expensive or high-impact actions (sign-up, invites, exports, password changes, payments, deletes, AI calls) are rate limited, and the most dangerous ones need re-authentication or confirmation.
- NEXT-08 Proxy (`proxy.ts`, Next.js 16+) or `middleware.ts` is used for redirects and filtering only. Authorization is enforced again at the handler or data layer, so a matcher gap or a framework bypass (such as CVE-2025-29927) does not expose data.
- NEXT-09 Proxy/middleware `matcher` covers what the team thinks it covers (check API routes, `_next/data`, locale prefixes, trailing slashes, static file patterns).
- NEXT-10 Route Handlers are protected separately from pages. Webhook handlers verify signatures (see integration-broker-audit). Handlers that only the app itself calls are replaced by direct server calls where possible.
- NEXT-11 Draft Mode: the handler that enables it authenticates the caller with a strong secret, validates the requested content, and only redirects to server-built paths.
- NEXT-12 `revalidatePath`, `revalidateTag` and any purge endpoint are callable only by authorised callers, with targets built from authorised objects, and are rate limited.
- NEXT-13 `serverActions.allowedOrigins` is narrow. On self-hosted deployments only trusted infrastructure can set `Host` and `X-Forwarded-Host`. The built-in Origin check is not treated as authentication.
- NEXT-14 Server Action body size limits are set sensibly for the app; very large uploads go through a dedicated, limited path.

## Data crossing into the browser (Server Components, SSR, props)
- NEXT-15 A server-only data access layer (DAL) performs authorization and returns small DTOs. Pages do not query the database directly and pass whole rows down.
- NEXT-16 No ORM records, session objects, config objects, internal flags or other users' data are passed to Client Components. Check the RSC payload and HTML of key pages.
- NEXT-17 `getServerSideProps`, `getStaticProps` and `getInitialProps` (Pages Router) return only fields that page's visitors may see; `__NEXT_DATA__` is inspected.
- NEXT-18 Modules with secrets or DB access import `server-only`. Client files (`"use client"`) never import database clients, `fs`, secret config or server SDKs.
- NEXT-19 React taint APIs (`experimental.taint`) are used for highly sensitive values where helpful (defence in depth, not the main control).
- FE-ENV-01 Public env vars (`NEXT_PUBLIC_*`, `VITE_*`, `REACT_APP_*`, `PUBLIC_*`, `EXPO_PUBLIC_*`) contain only values meant to be public. No secret keys, service-role keys, private API keys, signing secrets or internal URLs. Publishable keys (Stripe `pk_`, Supabase anon key with RLS on) are acceptable only when the backend enforces access.
- FE-ENV-02 The built client bundle contains no secrets (search the build output for key patterns, not only the source).
- FE-ENV-03 Host, origin and URL settings read from env are validated at startup; the app fails closed when they are missing.

## Caching (per audience)
- NEXT-20 Every cached response or function (`use cache`, `fetch` cache options, `unstable_cache`, ISR, `getStaticProps`, CDN `Cache-Control`) is classified: public, tenant, user, permission set, locale, request-specific.
- NEXT-21 Cache keys include every dimension that changes the data or the access decision (user ID, tenant ID, permission version, locale). Raw cookies or bearer tokens are not used as keys. User-specific data is never inside `use cache` without user-specific input.
- NEXT-22 Personalised responses do not get shared cache headers (`public`, `s-maxage`) and are not stored by a CDN.
- NEXT-23 After a role, plan, membership or tenant change, the related cache entries are invalidated or the key includes a permission version.
- NEXT-24 Client-side data caches (React Query, SWR, Apollo, RTK Query, Zustand/Redux persisted stores) are cleared on logout and on tenant or account switch, and their keys include the user and tenant. Otherwise the next user on the same browser sees the previous user's data.

## next.config and routing as security code
- NEXT-25 `rewrites` to external hosts use a fixed allow-list; headers, host, cookies or query params cannot choose the destination host, scheme or port. Rewrites are not used as an access boundary.
- NEXT-26 `redirects` and any client-side redirect (`router.push`, `window.location`, `redirect()`) do not take an untrusted full URL. "Return to" parameters are limited to same-site paths.
- NEXT-27 `images.remotePatterns` lists protocol, hostname, port and pathname precisely (omitted fields act as wildcards). `images.dangerouslyAllowLocalIP` is off. `dangerouslyAllowSVG` is off or paired with a strict CSP and `contentDispositionType: 'attachment'`.
- NEXT-28 `productionBrowserSourceMaps` is off, or public source maps are a conscious decision. Source maps uploaded to an error tracker are not also served publicly.
- NEXT-29 Production runs an optimised build behind a proper server or adapter. `next dev` or any dev server is never exposed. Debug routes, test pages and storybook are not deployed to production.

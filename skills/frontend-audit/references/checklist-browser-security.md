# Frontend checklist: browser security and auth in the UI
Mark every item PASS / FAIL / POSSIBLE / NOT APPLICABLE / COULD NOT CHECK. Items marked (moved ...) are owned by another skill: do not mark them here.
Sources: OWASP Next.js Security Cheat Sheet, Next.js Data Security guide, OWASP XSS and DOM-based XSS cheat sheets, OWASP ASVS 5.0 (V3), WCAG 2.2, EN 301 549 v4.1.1, web.dev Core Web Vitals, MDN. The audit-retro skill checks these for newer versions.

## Browser security
- FE-XSS-01 No unsanitised HTML rendering: every `dangerouslySetInnerHTML`, `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write` and `v-html` uses trusted content or a maintained sanitiser (DOMPurify) with a safe config.
- FE-XSS-02 Markdown, rich-text, WYSIWYG and email-template rendering sanitise output and block raw HTML, `javascript:` links and event-handler attributes.
- FE-XSS-03 Links and URLs built from data (`href`, `src`, `action`, `formAction`, `window.open`, `location`) reject `javascript:`, `data:` and other dangerous schemes.
- FE-XSS-04 No `eval`, `new Function`, `setTimeout`/`setInterval` with strings, or dynamic `import()` of user-controlled paths.
- FE-XSS-05 User-uploaded SVG and HTML files are not rendered inline on the app's own origin; they are served from a separate domain or as downloads.
- FE-XSS-06 Model (LLM) output and third-party content are treated as untrusted when rendered.
- FE-CSP-01 A Content-Security-Policy is set. It avoids `unsafe-inline` for scripts (nonces or hashes), has no `unsafe-eval` in production, limits `connect-src`, `frame-ancestors`, `form-action` and `base-uri`. Nonces are fresh per response and HTML with a nonce is not cached. Report-only is used before enforcing.
- FE-HDR-01 Security headers: `Strict-Transport-Security`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, frame protection (`frame-ancestors` or `X-Frame-Options`), `Permissions-Policy` for unused powerful features. Checked on real responses, not only config.
- FE-MSG-01 Every `message` event listener checks `event.origin` against an allow-list and validates `event.data`. `postMessage` calls name an exact target origin, never `*` with sensitive data.
- FE-FRM-01 Embedded iframes use `sandbox` and the narrowest `allow` list. The app's own pages cannot be framed by other sites unless intended.
- FE-3P-01 Third-party scripts (analytics, chat, A/B testing, tag managers) are listed, owned, loaded only where needed, and pinned with Subresource Integrity where the vendor allows. Tag manager access is limited to a few people, since a tag manager can inject any script.
- FE-PP-01 No prototype pollution through deep-merge of user JSON or query strings into objects (`lodash.merge`, custom merge, `qs` with unsafe options).
- FE-SW-01 Service workers do not cache authenticated pages or API responses with personal data, are scoped narrowly, and are cleared on logout.
- FE-XSS-07 Trusted Types are enforced, or planned, for apps that build HTML in the browser (`require-trusted-types-for 'script'` in CSP, first in report-only). All major browsers support them since early 2026.
- FE-HDR-02 Session and auth cookies use the `__Host-` prefix where possible (Secure, Path=/, no Domain), so subdomains cannot set or override them.
- FE-HDR-03 Cross-origin isolation headers are considered: `Cross-Origin-Opener-Policy: same-origin` on pages that open or are opened by other sites (blocks window-reference attacks on login and payment pages), and `Cross-Origin-Resource-Policy` on sensitive resources.
- FE-BOT-01 Sign-up, login, password reset, contact and invite forms have bot protection (rate limits plus an accessible challenge or behaviour-based check), so they cannot be used for credential stuffing, spam or email bombing.

## Authentication and session in the UI
- FE-AUTH-01 Route guards in the UI are treated as UX only. Every protected page's data comes from a server check (see NEXT-02, NEXT-15) or an API that checks.
- FE-AUTH-02 Tokens: session cookies are `HttpOnly`, `Secure`, `SameSite`. Access or refresh tokens are not kept in `localStorage`/`sessionStorage` unless there is a strong reason and a strict CSP. No tokens in URLs.
- FE-AUTH-03 (moved to appsec-audit SES-05: OAuth, PKCE, state)
- FE-AUTH-04 Logout calls the server to end the session, clears client caches, persisted stores, service worker caches and in-memory tokens, and works across tabs.
- FE-AUTH-05 Token refresh handles parallel requests (one refresh, others wait) and expiry mid-form without losing the user's input.
- FE-AUTH-06 Role-based UI (hidden buttons, disabled menus) matches server permissions. Every hidden action is also refused by the server for users without the role.
- FE-AUTH-07 Sensitive screens (billing, API keys, security settings) need recent authentication and do not show full secrets after creation.
- FE-AUTH-08 Impersonation or "log in as user" features are clearly shown on screen, logged, and limited to staff roles.

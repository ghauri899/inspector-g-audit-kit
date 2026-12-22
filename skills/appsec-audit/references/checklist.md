# AppSec checklist
Mark every item PASS / FAIL / POSSIBLE / NOT APPLICABLE / COULD NOT CHECK. Standards: OWASP ASVS 5.0 (17 chapters), OWASP Top 10:2025, OWASP API Security Top 10 2023. Check owasp.org for newer versions (the audit-retro skill does a freshness check).

## Login and accounts (ASVS V6)
- AUTH-01 Passwords: sensible minimum length, no silly composition rules, breached-password check, hashed with Argon2id, bcrypt or scrypt, never stored or logged in plain text.
- AUTH-02 Login, password reset, sign-up and MFA endpoints are rate limited and do not reveal whether an account exists.
- AUTH-03 Multi-factor authentication is available, and required for admins. Recovery paths do not bypass it.
- AUTH-04 Password reset: single-use, short-lived, unguessable tokens, bound to the account; old sessions end after a reset.
- AUTH-05 Email and phone changes need verification and re-authentication.
- AUTH-06 Default or test accounts and hard-coded credentials do not exist.
- AUTH-07 Account lockout or throttling stops guessing without enabling easy lock-out of other people.

## Sessions and tokens (V7, V9, V10)
- SES-01 Session ids are random, rotated at login, marked Secure, HttpOnly and SameSite.
- SES-02 Idle and absolute timeouts exist; logout truly invalidates the session or token.
- SES-03 Tokens (JWT etc): signature always verified, algorithm fixed (no "none"), expiry, audience and issuer checked, strong secret or key, short life, refresh tokens rotate.
- SES-04 Tokens are not placed in URLs or logs, and are not kept in places scripts can easily steal when avoidable.
- SES-05 OAuth and OIDC: exact redirect URI matching, state and PKCE used, scopes minimal, no tokens leaked via referrer.
- SES-06 CSRF protection on cookie-based state-changing requests.

## Input and output handling (V1, V2, V5)
- INP-01 Database access uses parameterised queries or a safe ORM; no string-built SQL (look at raw query, order-by and filter code).
- INP-02 No user input reaches shell commands, eval, dynamic imports, or template engines unsafely.
- INP-03 Output is escaped for its context (HTML, attribute, JS, URL); dangerous HTML sinks are avoided or sanitised.
- INP-04 NoSQL, LDAP, XPath, GraphQL and search-query injection reviewed.
- INP-05 Server-side requests to user-supplied URLs (SSRF): allow-list, block internal and cloud metadata addresses, limit redirects.
- INP-06 Redirects only go to allowed destinations.
- INP-07 Deserialisation of untrusted data (pickle, Java serialisation, YAML load, unsafe JSON revivers) is avoided.
- INP-08 XML parsers disable external entities.
- INP-09 File uploads: type checked by content, size limited, stored outside web root, renamed, served with safe headers, scanned if risky, no path traversal.
- INP-10 Request size, nesting depth, array length, pagination limits and regular-expression complexity are bounded (denial of service).
- INP-11 Server-side validation exists for every field; client-side checks are only a convenience.

## Business logic (V2, API6)
- BIZ-01 Multi-step flows enforce order on the server (cannot skip payment or verification step).
- BIZ-02 Limits on sensitive flows (sign-ups, invites, coupons, exports, messages, password resets) stop automated abuse.
- BIZ-03 Race conditions on "use once" actions (coupons, invites, trials, votes) are handled.
- BIZ-04 Actions are idempotent where retries are expected.
- BIZ-05 Feature flags, plan limits and entitlements are enforced on the server.

## API design (V4)
- API-01 Same authentication on every API version and every route (old versions, internal, debug and health routes included).
- API-02 CORS is a specific allow-list, not everything with credentials.
- API-03 Rate limiting and quotas per user and per tenant.
- API-04 Errors do not reveal stack traces, queries, internal paths or versions.
- API-05 Consuming third-party APIs: responses are validated and treated as untrusted.
- API-06 API docs and schemas (Swagger, GraphQL introspection) are not exposed with internal or admin operations in production.

## Secrets and cryptography (V11, V13)
- SEC-01 No secrets in source, git history, images, front-end bundles, logs or error pages.
- SEC-02 Secrets come from a secrets manager or protected environment, are scoped, and have a rotation process.
- SEC-03 Modern cryptography only (AES-GCM or ChaCha20, SHA-256 or better, TLS 1.2+); no MD5, SHA1, DES, ECB, or home-made crypto.
- SEC-04 Random values for security use a cryptographic random source.
- SEC-05 Keys are separated from data, and key rotation is possible.
- SEC-06 Sensitive data (personal, financial, tokens) is encrypted at rest and in transit, and not over-collected or over-retained.

## Browser and front end (V3)
All browser checks now live in `frontend-audit` (it runs for any web UI, including server-rendered Rails views).
- WEB-01 (moved to frontend-audit FE-HDR-01, FE-CSP-01)
- WEB-02 (moved to frontend-audit FE-3P-01)
- WEB-03 (moved to frontend-audit FE-AUTH-02, FE-DATA-08)
- WEB-04 (moved to frontend-audit FE-FRM-01, NEXT-26)

## Dependencies and build (supply chain)
- SUP-01 Known-vulnerable dependencies are listed with fix versions.
- SUP-02 Lockfiles are committed, versions pinned, installs reproducible.
- SUP-03 No abandoned, typo-squatted, or suspicious packages; dependency install scripts are disabled or reviewed (npm 12 and pnpm disable them by default; older setups still run them, and 2025-2026 npm worms spread through install scripts and stolen publish tokens).
- SUP-04 CI/CD secrets are limited; pull requests from forks cannot reach secrets; workflow files reviewed for injection.
- SUP-05 Build artifacts and container images come from trusted, pinned bases.

## Logging and errors
- LOGG-01 Security events are logged (logins, failures, permission denials, admin actions).
- LOGG-02 Logs contain no passwords, tokens, API keys or card data. (Other personal data in logs: data-privacy-audit PRIV-SEC-04.)
- LOGG-03 Log injection (newlines in user input) handled.
- LOGG-04 Alerts exist for repeated failures and unusual activity.

## AI features (only if the product uses LLMs)
All AI checks now live in `ai-features-audit`.
- LLM-01 (moved to ai-features-audit AI-INJ-01..04)
- LLM-02 (moved to ai-features-audit AI-OUT-01..03)
- LLM-03 (moved to ai-features-audit AI-DATA-01..04)
- LLM-04 (moved to ai-features-audit AI-AGT-01..02)

# Code quality, tests and maintainability checklist
Mark every item PASS / FAIL / POSSIBLE / NOT APPLICABLE / COULD NOT CHECK.
Sources: common technical due-diligence practice, DORA software delivery research, OWASP SAMM (verification and governance), ISO/IEC 25010 maintainability characteristics, endoflife.date for support dates.

## Tests
- TST-01 The test suite can be run by a new developer following the README, and it passes on a clean checkout (record the exact command and result).
- TST-02 Critical areas have tests that assert behaviour: authentication, authorization and roles, tenant isolation, billing and money calculations, refunds, data deletion, webhooks and integrations. List each area with its tests or "none".
- TST-03 Permission and tenant tests include negative cases (wrong user, wrong role, wrong tenant must fail), not only the happy path.
- TST-04 Money tests cover rounding, currencies, proration, refunds, taxes, time zones and month ends.
- TST-05 Integration tests run against a real database engine of the same kind as production (not only mocks or SQLite in place of Postgres).
- TST-06 End-to-end smoke tests cover the top user journeys and run before or right after each deploy.
- TST-07 Contract tests or schema checks protect APIs used by other teams, mobile apps or customers.
- TST-08 Tests are reliable: no known flaky tests ignored by re-running; slow tests are tracked.
- TST-09 Bugs that reached production get a regression test when fixed.
- TST-10 Coverage is measured and trends are visible; coverage of critical modules is reported separately (overall percentage alone is not a goal).
- TST-11 (moved to data-privacy-audit PRIV-SEC-05: no production personal data in dev, tests or seeds)

## CI quality gates
- TST-CI-01 Every pull request runs lint, typecheck, unit and integration tests, and security scans; failures block merging.
- TST-CI-02 (moved to infra-audit CI-01: branch protection)
- TST-CI-03 Build warnings that hide errors are not ignored (`ignoreBuildErrors`, `|| true` in CI scripts, `continue-on-error` on test steps, `skip` on many tests).
- TST-CI-04 CI time is reasonable (roughly under 15 minutes for the main pipeline), so developers do not bypass it.
- TST-CI-05 Code review is real: pull requests are small enough to review, and reviews include someone who knows the area for auth, money and data changes.

## Architecture and boundaries
- CQ-ARC-01 The structure is understandable: clear layers or modules (for example routes, services, data access), and business rules are not scattered across controllers, UI components and SQL.
- CQ-ARC-02 Critical business logic (prices, taxes, entitlements, permissions, date rules) is implemented in one place and reused. Duplicates found are listed with their locations.
- CQ-ARC-03 Modules do not reach into each other's internals or database tables without a defined interface; no circular dependencies in core modules.
- CQ-ARC-04 (moved to tenant-rbac-audit TEN items: how tenancy is enforced)
- CQ-ARC-05 Configuration is centralised and validated at start-up; there are no magic values (prices, limits, IDs of plans) hard-coded across files.
- CQ-ARC-06 Feature flags have owners and are removed when done; old flags do not hide dead paths that still run in some tenants.
- CQ-ARC-07 Background jobs, scripts and admin tools that change production data live in the repo, are reviewed, and follow the same rules as app code.

## Maintainability
- CQ-MNT-01 Change hotspots (files both large and frequently changed) are identified; the top ones have tests and are candidates for splitting.
- CQ-MNT-02 Very large files and functions in critical areas are listed (rough guide: files over 800 lines, functions over 80 lines).
- CQ-MNT-03 Error handling is consistent: errors are not swallowed (`catch {}` that ignores), are logged once with context, and map to clear responses.
- CQ-MNT-04 Type safety: strict typing is on where the language allows; `any`, type-ignore comments and lint-disable comments are rare in auth, money and data code.
- CQ-MNT-05 TODO, FIXME, HACK and XXX markers in critical code are listed; any that describe a known bug or security gap become findings.
- CQ-MNT-06 Dead code, unused dependencies and commented-out blocks are limited (they confuse readers and hide old behaviour).
- CQ-MNT-07 Naming and patterns are consistent enough that a new developer can guess where things are.

## Dependencies and runtimes
- CQ-DEP-01 Runtime versions (Node.js, Python, Java, Go, Ruby, PHP, .NET) and major frameworks are within their supported life, checked on endoflife.date on the day of the audit.
- CQ-DEP-02 Dependencies are not badly out of date: major versions behind on core frameworks are listed with upgrade effort.
- CQ-DEP-03 No abandoned dependencies in critical paths (no releases for years, archived repository, single maintainer for a security-critical library).
- CQ-DEP-04 Licences of dependencies are compatible with the business model. Strong copyleft (AGPL, GPL, SSPL) and "no licence" packages are flagged for legal review.
- CQ-DEP-05 An automated update tool (Dependabot, Renovate) is set up and its pull requests are actually merged.
- CQ-DEP-06 Duplicate libraries doing the same job (two date libraries, two HTTP clients, two state managers) are listed.

## Documentation and knowledge
- CQ-DOC-01 README explains setup, running, testing and deploying, and it works.
- CQ-DOC-02 Architecture overview exists (even one page and a diagram), including tenancy model, money flow and integrations.
- CQ-DOC-03 Important decisions are recorded (ADRs or similar), especially around security, billing and data.
- CQ-DOC-04 Environment variables are documented with purpose and example values (no real secrets).
- CQ-DOC-05 API documentation (OpenAPI, GraphQL schema) matches the code.
- CQ-DOC-06 Knowledge concentration: git history shows whether one or two people wrote most of the critical code. If so, record it as a handover risk and list areas to document first.
- CQ-DOC-07 Local development uses seed data and does not need production access.

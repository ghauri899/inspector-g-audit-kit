# Infrastructure checklist
Mark every item PASS / FAIL / POSSIBLE / NOT APPLICABLE / COULD NOT CHECK. Sources: CIS Benchmarks, AWS Well-Architected SaaS Lens, SOC 2 CC6 to CC8, PCI DSS 4.0.1 where payments apply.

## Accounts and identity
- IAM-01 Root or owner account has MFA, is not used day to day, and has no access keys.
- IAM-02 Humans sign in through single sign-on with MFA; no shared accounts.
- IAM-03 Roles follow least privilege: no wildcard actions or resources on sensitive services; no admin policy on app roles.
- IAM-04 Long-lived access keys are avoided or rotated; unused users, keys and roles are removed.
- IAM-05 Workloads use short-lived role-based credentials, not keys in files.
- IAM-06 Access reviews happen on a schedule; leavers are removed quickly.
- IAM-07 Production access is separate from development; separate accounts or projects per environment.
- IAM-08 Tenant isolation at the cloud layer where claimed (per-tenant roles, scoped policies, separate keys).

## Network
- NET-01 Databases, caches, queues and admin panels are not reachable from the public internet.
- NET-02 Security groups and firewalls allow only needed ports and sources; no 0.0.0.0/0 on SSH, RDP or database ports.
- NET-03 Private subnets for backends; controlled outbound traffic.
- NET-04 TLS everywhere, modern versions only, valid certificates and automated renewal.
- NET-05 A web application firewall and DDoS protection sit in front of public apps.
- NET-06 Internal service-to-service calls are authenticated, not trusted just because they are internal.
- NET-07 Cloud metadata service protected (for example IMDSv2 enforced).

## Data stores
- DAT-01 Encryption at rest on databases, volumes, buckets and backups, with managed keys.
- DAT-02 Storage buckets are private by default; no public read or write unless intended and reviewed.
- DAT-03 Database users are least privilege; the app does not connect as the owner or a superuser; migration rights are separate from runtime rights.
- DAT-04 Default and shared database passwords do not exist.
- DAT-05 Public snapshots, open dashboards and exposed admin tools (database UIs, queue consoles, metrics) do not exist.
- DAT-06 Retention and deletion rules exist for personal data and logs.

## Containers and Kubernetes
- CON-01 Images come from trusted, pinned bases (digest or fixed tag), are scanned, and are rebuilt regularly.
- CON-02 Containers run as non-root, with read-only file systems where possible, dropped capabilities, and no privileged mode.
- CON-03 No secrets baked into images or environment files in the repo.
- CON-04 Kubernetes: RBAC is least privilege; default service account not used for workloads; pod security standards enforced; network policies restrict traffic; the API server and dashboard are not public; secrets encrypted; resource requests and limits set.
- CON-05 Namespaces or clusters separate environments, and tenants if hard isolation is promised.

## Infrastructure as code
- IAC-01 Infrastructure is defined in code, reviewed, and applied through a pipeline.
- IAC-02 State files are stored remotely, encrypted, access controlled, and not in the repo.
- IAC-03 Scanner findings are tracked and failing checks block merges (or exceptions are documented).
- IAC-04 Drift detection exists: manual changes in the console are detected.

## Secrets
- SCR-01 A secrets manager is used; secrets are not in code, CI logs, tickets or chat.
- SCR-02 Rotation is possible and has been practised; a leaked key can be revoked quickly.
- SCR-03 Each environment and service has its own secrets.
- SCR-04 Secret scanning runs on commits and history.

## CI/CD and release
- CI-01 Main branch is protected: reviews required, no direct pushes, checks must pass.
- CI-02 Nobody can both write and deploy to production alone (separation of duties).
- CI-03 CI jobs have minimum permissions; deploy credentials only on deploy jobs; pull requests from forks cannot access secrets.
- CI-04 Third-party actions and plugins are pinned to a commit or version; workflow files are checked for command injection through untrusted inputs.
- CI-05 Builds are reproducible; artifacts are signed or verified; dependencies are scanned in the pipeline.
- CI-06 Deployments can be rolled back quickly; database migrations are reviewed and reversible where possible.
- CI-07 Emergency or hotfix path is logged and reviewed afterwards.

## Resilience and recovery
- RES-01 Backups are automated, encrypted, stored in a separate account or region, and protected against deletion.
- RES-02 A restore test was done recently and the result recorded; recovery time and data-loss targets are written down.
- RES-03 (moved to reliability-performance-audit REL-DR-03, REL-OBS-05)
- RES-04 (moved to reliability-performance-audit REL-RSL-06)
- RES-05 (moved to reliability-performance-audit REL-CST-01, REL-CAP-03)

## Monitoring and response
- MON-I01 Central logs from apps, cloud control plane, databases and access, kept long enough and protected from tampering.
- MON-I02 Alerts for security events: failed logins, privilege changes, unusual data downloads, new public resources.
- MON-I03 An incident response plan exists with named owners and contact paths; it has been practised.
- MON-I04 (moved to reliability-performance-audit REL-OBS-04)
- MON-I05 Time is synchronised across systems so logs line up.

## Compliance evidence (if SOC 2, PCI or ISO is a goal)
- CMP-01 Policies exist for access, change management, incident response, backup, vendor management.
- CMP-02 Evidence is collected continuously, not rebuilt before the audit.
- CMP-03 Vendor and subprocessor list exists and is reviewed.

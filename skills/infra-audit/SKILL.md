---
name: infra-audit
description: Audits cloud and infrastructure: IAM, network, data stores, containers and Kubernetes, IaC, secrets, CI/CD, backups and security monitoring. Use for infrastructure, cloud, DevOps or deployment security review.
user-invocable: false
---

# Infrastructure Audit

Read `~/.claude/saas-audit-learnings/learnings.md` first if present. Load `audit-report` for the finding format.

## Method

1. **Find what exists.** Look for Terraform, CloudFormation, Pulumi, Helm charts, Kubernetes manifests, Dockerfiles, docker-compose, CI files (.github/workflows, .gitlab-ci.yml, Jenkinsfile), deploy scripts, and environment templates. Record what is missing (for example: no IaC means infrastructure was built by hand, which is itself a finding to note).
2. **Scan the code of the infrastructure.** If installed, run Checkov (`checkov -d .`) or Trivy config scanning for IaC and Dockerfiles, and Kubescape or kube-linter for manifests. Save outputs to `audit-output/evidence/`. Treat every result as a lead for `finding-verifier`. Remember scanners are software with their own supply-chain risk: use pinned, official versions.
3. **Scan the live environment only if the user gave read-only access.** Prowler (AWS, Azure, GCP, Kubernetes) gives broad checks mapped to CIS and other benchmarks. Use read-only credentials, never admin ones. Never run intrusive tests.
4. **Read the pipeline like an attacker.** Who can change the workflow files, which secrets each job can see, whether pull requests from outside can run code with secrets, whether deploys need approval, whether images and packages are pinned and verified.
5. **Check the tenant angle.** One customer must not be able to use all the CPU, memory, database connections, storage, or queue capacity and hurt others.
6. **Check recovery.** Backups exist, are encrypted, are kept elsewhere, and a restore was actually tested. Know the recovery time and how much data could be lost.
7. Walk `references/checklist.md`, then send candidates to `finding-verifier`.

## Notes
- No access to cloud or servers is normal. Review the code and mark live checks COULD NOT CHECK with what is needed.
- Never print secrets found in config. Mask them and report location.

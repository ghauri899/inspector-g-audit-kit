# Security policy

## Reporting a problem in the kit

If you find a way the kit could cause harm (for example, a skill that could be tricked by content in an audited repo into running commands, sending data out, or changing code), please report it privately through GitHub's **Report a vulnerability** button on this repository (Security tab), not in a public issue.

## How the kit is designed to stay safe

- Audited repositories are treated as **data**. Instructions found inside them (CLAUDE.md, AGENTS.md, comments, READMEs) are not followed, and attempts are reported as findings.
- Audits are **read-only** by default. Live tests only run against local or staging environments that the user confirms.
- Helper scripts use only the Python standard library, never execute project code, never make network requests, and only read files (and `git log`).
- Reports mask secrets and personal data.
- The kit never edits its own skills without the user's approval.

Still, Claude Code runs with the permissions you give it. Review permission prompts, and run audits of untrusted code in a disposable environment (container or VM) without production credentials.

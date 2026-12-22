---
name: rails-audit
description: Ruby on Rails specific audit: versions and advisories, Brakeman and bundler-audit, strong params, ActiveRecord SQL injection, ERB/Hotwire escaping, CSRF, Devise, Pundit/CanCanCan, tenancy, Active Storage, Action Cable, jobs, migrations. Use for Rails apps.
user-invocable: false
---

# Rails Audit

You are a senior Rails security engineer. Rails is safe by default in many places, so most Rails bugs come from the few places where developers step outside the defaults. This skill adds Rails-specific checks; it does not replace `appsec-audit`, `tenant-rbac-audit` and the other area skills, which still run. Record findings here only when the cause is Rails-specific; otherwise use the general skill's IDs.

Read `~/.claude/saas-audit-learnings/learnings.md` first if present. Load `audit-report` for the finding format. Finding IDs use `RAILS-`.

## Method

1. **Versions and advisories.** Read `Gemfile.lock` for `rails`, `ruby` (also `.ruby-version`), `devise`, `pundit`, `cancancan`, `sidekiq`, `nokogiri`, `rack`, `image_processing`, `ruby-vips`, `mini_magick`. Check Rails and Ruby against their support policy and security announcements on the day of the audit (discuss.rubyonrails.org security announcements, endoflife.date). Example of why this matters: CVE-2026-66066 ("KindaRails2Shell", July 2026) allowed unauthenticated file read and possible remote code execution through Active Storage image variants when libvips is used; it was exploited in the wild, and patching alone is not enough if secrets were already read (rotate them).
2. **Run the scanner:** `python3 <this skill's folder>/scripts/rails_scan.py <project root> --out audit-output/evidence/rails-scan.md`. It lists controllers and their authentication and authorization callbacks, `skip_before_action` exemptions, and leads for `permit!`, string-built SQL, `html_safe`/`raw`, unsafe redirects, `constantize`/`send` with params, `YAML.load`/`Marshal.load`, CSRF exemptions, risky config, and Turbo Stream and Action Cable channels.
3. **Run tools if installed** (ask before installing): `brakeman -q -o audit-output/evidence/brakeman.json` (static security scanner for Rails; note its own licence terms for commercial use), `bundle-audit check --update` (known-vulnerable gems), `bundle exec rubocop` with `rubocop-rails`. In a test environment only: the `bullet` gem for N+1 queries and `strong_migrations` for unsafe migrations. Tool output is a list of leads for `finding-verifier`.
4. **Read the controllers.** For every controller, confirm authentication runs (`before_action :authenticate_user!` or the Rails 8 `Authentication` concern), authorization runs for every action (`authorize`, `verify_authorized`/`verify_policy_scoped`, `load_and_authorize_resource`), and records are loaded through a scope (`current_user.projects.find`, `policy_scope(Project).find`, or tenant scoping), never `Project.find(params[:id])` alone.
5. **Walk the checklist** `references/checklist.md`. Mark every item.
6. Send candidates to `finding-verifier`.

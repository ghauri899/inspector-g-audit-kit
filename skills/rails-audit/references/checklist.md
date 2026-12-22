# Rails checklist
Mark every item PASS / FAIL / POSSIBLE / NOT APPLICABLE / COULD NOT CHECK.
Sources: Rails Security Guide (guides.rubyonrails.org/security.html), Rails security announcements, Brakeman warning types, OWASP Ruby on Rails Cheat Sheet, Devise, Pundit and CanCanCan docs, endoflife.date. General checks (OWASP, tenancy, money, infra) are in the other skills.

## Versions and dependencies
- RAILS-VER-01 Rails and Ruby versions receive security fixes (checked on the day; for example Rails 8.0 reached end of life in November 2026), and the app is on the latest patch release of its series.
- RAILS-VER-02 No unpatched Rails or gem security advisories apply (bundle-audit clean, or each item has a written reason). Active Storage image processing (libvips, ImageMagick) is patched and restricted to safe formats.
- RAILS-VER-03 If a critical advisory affected the app while exposed (for example an arbitrary file read), secrets that could have been read (`secret_key_base`, credentials, cloud keys) were rotated.

## Configuration and secrets
- RAILS-CFG-01 `config/master.key` and environment key files are not in git; credentials are encrypted; `secret_key_base` is unique per environment and not hard-coded.
- RAILS-CFG-02 Production has `config.force_ssl = true` (HSTS on), `config.consider_all_requests_local = false`, and no development-only gems or web consoles loaded.
- RAILS-CFG-03 `config.hosts` (host authorization) is set in production, so Host-header attacks against password-reset links and redirects are blocked; mailer `default_url_options` use a fixed host.
- RAILS-CFG-04 `config.filter_parameters` covers passwords, tokens, secrets, card data and personal fields, so they are not written to logs.
- RAILS-CFG-05 A Content-Security-Policy is configured in `config/initializers/content_security_policy.rb` (with nonces for importmap or inline scripts) and is enforced, not only report-only.
- RAILS-CFG-06 Cookies: the session cookie is `secure`, `httponly`, `same_site: :lax` or stricter; the cookie serializer is `:json` (not `:marshal`).
- RAILS-CFG-07 Admin and job dashboards (Sidekiq Web, GoodJob, Mission Control, ActiveAdmin, Avo, Flipper, PgHero, Rails Admin) are mounted behind authentication and an admin check.

## Mass assignment and parameters
- RAILS-PRM-01 Every create and update uses strong parameters with an explicit `permit` list (or `params.expect` in Rails 8); `permit!` and `to_unsafe_h` are not used on user input.
- RAILS-PRM-02 Permitted lists never include fields users must not set: `role`, `admin`, `account_id`/`tenant_id`, `user_id`, `owner_id`, `price`, `balance`, `status` of paid objects, `confirmed_at`.
- RAILS-PRM-03 Nested attributes (`accepts_nested_attributes_for`) cannot attach or modify records of another user or tenant (check `id` handling inside nested params).

## SQL injection (ActiveRecord)
- RAILS-SQL-01 No string interpolation in `where`, `having`, `joins`, `from`, `select`, `find_by_sql`, `execute`, `exists?`, `calculate`, `lock`; values go through placeholders or hashes.
- RAILS-SQL-02 `order`, `reorder`, `pluck`, `group` and `Arel.sql` never receive raw params; sortable columns use an allow-list.
- RAILS-SQL-03 `find_by`/`where` with params hashes cannot be abused by passing nested hashes or arrays (params are permitted and typed first).

## Output escaping (ERB, Hotwire, helpers)
- RAILS-XSS-01 `html_safe`, `raw`, `<%==`, `safe_join` and `content_tag` with unescaped strings are used only on trusted content; user content goes through `sanitize` with a strict allow-list.
- RAILS-XSS-02 `link_to` and `url_for` with user-supplied URLs reject `javascript:` and `data:` schemes.
- RAILS-XSS-03 JSON embedded in pages uses `json_escape` or `to_json` in a safe context; data attributes for Stimulus are escaped.
- RAILS-XSS-04 Action Text and rich-text content is sanitised on render with the configured allow-list; attachments cannot embed scripts.
- RAILS-XSS-05 `render inline:`, `render params[:template]` and `render file:` never take user input.

## CSRF, redirects, sessions
- RAILS-CSRF-01 `protect_from_forgery` (default `:exception`) is active for all cookie-authenticated controllers; every `skip_before_action :verify_authenticity_token` or `skip_forgery_protection` is justified (webhooks with signature checks, token-only APIs).
- RAILS-RED-01 `redirect_to` never takes `params[...]` or a referer directly; Rails 7+ open-redirect protection (`raise_on_open_redirects`) is enabled; `allow_other_host: true` is rare and validated.
- RAILS-SES-01 Session is reset on login (`reset_session`), logout clears it, and sensitive actions require recent sign-in.
- RAILS-SES-02 Regular expressions validating input use `\A` and `\z`, not `^` and `$` (multi-line bypass).

## Authentication (Devise, Rails 8 generator, has_secure_password)
- RAILS-AUTH-01 Devise is configured safely: `paranoid` mode (no user enumeration), `lockable` or rate limiting (Rack::Attack or Rails 8 `rate_limit`), `password_length` of at least 12, `timeoutable`/`expire_all_remember_me_on_sign_out`, `confirmable` where email ownership matters.
- RAILS-AUTH-02 With the Rails 8 authentication generator, sessions are revoked on password change, password reset tokens expire, and every controller not meant to be public lacks `allow_unauthenticated_access`.
- RAILS-AUTH-03 API tokens are stored hashed (`has_secure_token` alone stores plain text; compare with `secure_compare`), scoped and revocable.
- RAILS-AUTH-04 OmniAuth uses POST-only request phase with CSRF protection (`omniauth-rails_csrf_protection`).

## Authorization (Pundit, CanCanCan, Action Policy)
- RAILS-AZ-01 Authorization runs for every action: Pundit `after_action :verify_authorized` and `:verify_policy_scoped` (with justified skips), CanCanCan `load_and_authorize_resource` or `check_authorization`, or equivalent.
- RAILS-AZ-02 Records are fetched through scopes (`policy_scope`, `current_user.x`, `Current.account.x`), never `Model.find(params[:id])` followed by no check.
- RAILS-AZ-03 Policies check the specific record (owner, tenant, role), not only the user's role; `index` uses a scope, not an unfiltered list.
- RAILS-AZ-04 Admin namespaces have a separate base controller with an admin check that cannot be skipped by subclasses.

## Multi-tenancy
- RAILS-TEN-01 Tenant scoping (`acts_as_tenant`, Apartment/ros-apartment, `Current.account` scopes, Postgres RLS) is applied by default to every tenant-owned model, with `require_tenant` or equivalent so unscoped queries fail.
- RAILS-TEN-02 `Current` attributes and thread-locals are reset between requests and are set in background jobs, mailers and Action Cable connections (jobs must carry the tenant explicitly).
- RAILS-TEN-03 `default_scope` is not relied on for security; `unscoped` and `unscope` calls are reviewed.

## Files (Active Storage, CarrierWave, Shrine)
- RAILS-FIL-01 Uploads validate content type by content and size (Active Storage has no built-in validation; check `active_storage_validations` or custom validators).
- RAILS-FIL-02 Variant and preview processing only accepts safe image formats and limits dimensions (decompression bombs); processors are patched (see RAILS-VER-02).
- RAILS-FIL-03 Blob URLs for private files are signed, short-lived and served through a controller that checks ownership; the storage service for private files is not public; direct uploads restrict metadata.

## Real time and jobs
- RAILS-CBL-01 Action Cable `ApplicationCable::Connection` authenticates the user; each channel's `subscribed` rejects streams for records the user cannot see.
- RAILS-CBL-02 Turbo Stream broadcasts use stream names that include the tenant or user (`turbo_stream_from @record` with signed names), so other customers cannot subscribe.
- RAILS-JOB-01 Background jobs (Sidekiq, GoodJob, Solid Queue) are idempotent, carry IDs instead of full objects or secrets, set the tenant explicitly, and have retry limits and dead-job alerts.
- RAILS-JOB-02 Recurring jobs cannot run twice at once (locks, unique jobs) where that would double-charge or double-send.

## Dangerous Ruby
- RAILS-RCE-01 No `constantize`, `safe_constantize`, `send`, `public_send`, `instance_variable_get`, `method` or `try` with user-controlled names (unless checked against an allow-list).
- RAILS-RCE-02 No `YAML.load` (use `YAML.safe_load`), `Marshal.load`, `Oj.load` in object mode or `JSON.load` on untrusted data.
- RAILS-RCE-03 No `system`, backticks, `%x`, `exec`, `Open3`, `IO.popen` or `Kernel#open` with user input (use array arguments; `URI.open` only with allow-listed hosts).

## Data and performance (Rails-specific)
- RAILS-DB-01 Migrations are safe for production (`strong_migrations` or equivalent review): indexes added concurrently, no long locks, backfills in batches, columns removed in two steps (`ignored_columns` first).
- RAILS-DB-02 No N+1 queries on list pages and APIs (`includes`/`preload`, `strict_loading` in development, Bullet in tests).
- RAILS-DB-03 Money uses `decimal` columns or integer cents with `money-rails`/`BigDecimal`, never `float`.
- RAILS-DB-04 Active Record Encryption (or equivalent) protects sensitive columns; encrypted attributes are not exposed in `as_json` or serializers.
- RAILS-API-01 Serializers (Jbuilder, ActiveModel::Serializers, Blueprinter, Alba) list fields explicitly; models are not rendered with bare `render json: @user`.
- RAILS-API-02 GraphQL-Ruby schemas have authorization on fields and objects (`authorized?`), max depth and complexity limits, and introspection policy decided for production.

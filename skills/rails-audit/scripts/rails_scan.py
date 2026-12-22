#!/usr/bin/env python3
"""
rails_scan.py - inventory and risky-pattern leads for a Ruby on Rails app.

Usage:
    python3 rails_scan.py <rails-root> [--out report.md]

Reports (LEADS, not findings):
  1. Versions from Gemfile.lock and .ruby-version.
  2. Controllers: superclass, authentication / authorization callbacks, skips, actions.
  3. Risky patterns: permit!, string SQL, order/pluck with params, html_safe/raw, redirect_to params,
     constantize/send with params, YAML.load/Marshal.load, system/backticks, CSRF exemptions,
     render inline/params, find(params) without scope.
  4. Config: force_ssl, hosts, filter_parameters, CSP, cookie serializer, mounted dashboards.
  5. Action Cable channels and Turbo Stream broadcasts.

Pure standard library. Python 3.9+. Never executes Ruby.
"""
import os
import re
import sys

SKIP = {".git", "node_modules", "tmp", "log", "vendor", "public", "coverage", "storage", "audit-output"}
KEY_GEMS = ("rails", "devise", "pundit", "cancancan", "action_policy", "sidekiq", "good_job", "solid_queue",
            "acts_as_tenant", "ros-apartment", "apartment", "rack-attack", "brakeman", "bundler-audit",
            "strong_migrations", "bullet", "image_processing", "ruby-vips", "mini_magick", "nokogiri", "rack",
            "graphql", "omniauth", "omniauth-rails_csrf_protection", "active_storage_validations", "money-rails",
            "jbuilder", "turbo-rails", "stimulus-rails", "puma", "pg", "mysql2")
AUTHN = re.compile(r"before_action\s+:(authenticate_\w+!?|require_(login|user|authentication)|authenticate)|include\s+Authentication\b")
AUTHZ = re.compile(r"verify_authorized|verify_policy_scoped|load_and_authorize_resource|authorize_resource|check_authorization|"
                   r"\bauthorize[!]?\b|policy_scope|authorized_scope|before_action\s+:(require_admin|ensure_admin|authorize\w*)")
LEADS = [
    ("Mass assignment", "High?", r"\.permit!|to_unsafe_h", "RAILS-PRM-01"),
    ("Sensitive param permitted", "High?", r"permit\([^)]*:(role|admin|is_admin|account_id|tenant_id|user_id|owner_id|price|balance|confirmed_at)\b", "RAILS-PRM-02"),
    ("String SQL", "High?", r"\.(where|having|joins|from|select|find_by_sql|exists\?|lock|calculate|execute|exec_query|update_all|delete_all)\(\s*(\"[^\"]*#\{|%[qQ]?[\{\(\[][^\n]*#\{|<<[~-]?\w+)", "RAILS-SQL-01"),
    ("SQL from params", "High?", r"\.(order|reorder|pluck|group|where|select)\(\s*params\[", "RAILS-SQL-02"),
    ("Arel.sql", "Medium?", r"Arel\.sql\(", "RAILS-SQL-02"),
    ("Unescaped output", "High?", r"\.html_safe\b|\braw\(|<%==", "RAILS-XSS-01"),
    ("render inline / params", "High?", r"render\s*\(?\s*(inline:|params\[|file:\s*params)", "RAILS-XSS-05"),
    ("Redirect from params", "Medium?", r"redirect_to\s*\(?\s*(params\[|request\.referer|request\.env\[)", "RAILS-RED-01"),
    ("allow_other_host", "Medium?", r"allow_other_host:\s*true", "RAILS-RED-01"),
    ("Dynamic constant/method", "High?", r"(constantize|safe_constantize|\.send|\.public_send|instance_variable_get)\(?\s*params\[|params\[[^\]]+\]\.(constantize|safe_constantize)", "RAILS-RCE-01"),
    ("Unsafe deserialisation", "High?", r"YAML\.load\(|YAML\.unsafe_load|Marshal\.load|Oj\.load\(", "RAILS-RCE-02"),
    ("Shell / open", "High?", r"(\bsystem\(|`[^`]*#\{|%x\(|\bexec\(|Open3\.|IO\.popen|Kernel\.open|\bopen\(\s*params|URI\.open\()", "RAILS-RCE-03"),
    ("CSRF disabled", "Medium?", r"skip_before_action\s+:verify_authenticity_token|skip_forgery_protection|protect_from_forgery\s+with:\s*:null_session", "RAILS-CSRF-01"),
    ("Unscoped find", "Medium?", r"\b[A-Z][A-Za-z]+\.(find|find_by)\(\s*(id:\s*)?params\[:id\]", "RAILS-AZ-02"),
    ("unscoped", "Medium?", r"\.unscoped\b", "RAILS-TEN-03"),
    ("Anchors ^ $ in validation", "Low?", r"format:\s*\{\s*with:\s*/\^", "RAILS-SES-02"),
    ("Public endpoint (Rails 8)", "Info", r"allow_unauthenticated_access", "RAILS-AUTH-02"),
    ("render json model", "Medium?", r"render\s+json:\s*@\w+\s*(,|$)", "RAILS-API-01"),
    ("Float money", "Medium?", r"t\.float\s+:\w*(price|amount|total|balance|cost|fee)", "RAILS-DB-03"),
]
CONFIG = [
    ("config/environments/production.rb", r"config\.force_ssl\s*=\s*true", "force_ssl enabled", "force_ssl NOT found (RAILS-CFG-02)"),
    ("config/environments/production.rb", r"config\.hosts\s*(<<|=|\+=)", "config.hosts set", "config.hosts NOT set (RAILS-CFG-03)"),
    ("config/environments/production.rb", r"consider_all_requests_local\s*=\s*false", "consider_all_requests_local false", "consider_all_requests_local=false NOT found (RAILS-CFG-02)"),
    ("config/initializers/filter_parameter_logging.rb", r"filter_parameters", "filter_parameters configured", "filter_parameters NOT found (RAILS-CFG-04)"),
    ("config/initializers/content_security_policy.rb", r"^\s*(Rails\.application\.)?config\.content_security_policy\s+do", "CSP configured", "CSP block missing or commented out (RAILS-CFG-05)"),
]


def walk(root, exts):
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP and not x.startswith(".")]
        for f in fs:
            if f.endswith(exts):
                yield os.path.join(d, f)


def read(p):
    try:
        with open(p, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def table(rows, hdr):
    if not rows:
        return "_None found._\n"
    s = "| " + " | ".join(hdr) + " |\n|" + "---|" * len(hdr) + "\n"
    return s + "".join("| " + " | ".join(str(x).replace("|", "\\|") for x in r) + " |\n" for r in rows)


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0 if len(argv) >= 2 else 1
    root = argv[1]
    if not os.path.isfile(os.path.join(root, "Gemfile")):
        print(f"No Gemfile in {root}; is this a Rails app?", file=sys.stderr)
        return 1
    out = argv[argv.index("--out") + 1] if "--out" in argv else None
    o = [f"# Rails scan: {os.path.basename(os.path.abspath(root))}\n\nLeads only. Read the code for each row.\n\n## 1. Versions\n"]
    lock = read(os.path.join(root, "Gemfile.lock"))
    vers = []
    for g in KEY_GEMS:
        m = re.search(r"^    " + re.escape(g) + r" \(([^)]+)\)", lock, re.M)
        if m:
            vers.append((g, m.group(1)))
    rv = read(os.path.join(root, ".ruby-version")).strip() or (re.search(r"RUBY VERSION\s+ruby (\S+)", lock) or [None, ""])[1]
    if rv:
        vers.insert(0, ("ruby", rv))
    o.append(table(vers, ["Gem", "Version"]) + "\nCheck Rails and Ruby support status and security announcements on the day (RAILS-VER-01, RAILS-VER-02).\n")

    o.append("\n## 2. Controllers\n")
    rows = []
    for p in walk(os.path.join(root, "app", "controllers"), (".rb",)):
        t = read(p)
        m = re.search(r"class\s+(\S+)\s*<\s*(\S+)", t)
        actions = re.findall(r"^\s+def\s+(\w+)", t.split("private")[0], re.M)
        skips = re.findall(r"skip_before_action\s+:(\w+!?)([^\n]*)", t)
        rows.append((os.path.relpath(p, root), m.group(2) if m else "?",
                     "yes" if AUTHN.search(t) else "-", "yes" if AUTHZ.search(t) else "NO-AUTHZ-SEEN",
                     "; ".join(f"{s}{(' ' + r.strip())[:40] if r.strip() else ''}" for s, r in skips) or "-",
                     ", ".join(actions[:12])))
    o.append("Authentication or authorization may be inherited from a base controller: read ApplicationController first.\n\n")
    o.append(table(sorted(rows), ["Controller", "Inherits", "Authn here", "Authz here", "Skips", "Public actions"]))

    o.append("\n## 3. Risky patterns\n")
    leads = []
    for p in walk(os.path.join(root, "app"), (".rb", ".erb", ".haml", ".slim", ".jbuilder")):
        t = read(p)
        for cat, sev, rx, cid in LEADS:
            for m in re.finditer(rx, t, re.M):
                leads.append((cat, sev, os.path.relpath(p, root), t.count("\n", 0, m.start()) + 1,
                              t[m.start():m.start() + 70].split("\n")[0].strip(), cid))
    for p in walk(os.path.join(root, "db"), (".rb",)):
        t = read(p)
        for m in re.finditer(LEADS[-1][2], t):
            leads.append(("Float money", "Medium?", os.path.relpath(p, root), t.count("\n", 0, m.start()) + 1, m.group(0), "RAILS-DB-03"))
    o.append(table(sorted(leads), ["Type", "Severity hint", "File", "Line", "Code", "Checklist"]))

    o.append("\n## 4. Configuration\n")
    cfg = []
    for rel, rx, ok, bad in CONFIG:
        t = read(os.path.join(root, rel))
        cfg.append((rel, ok if (t and re.search(rx, t, re.M)) else bad))
    ck = read(os.path.join(root, "config/initializers/cookies_serializer.rb"))
    if ":marshal" in ck or ":hybrid" in ck:
        cfg.append(("cookies_serializer.rb", "cookie serializer is marshal/hybrid (RAILS-CFG-06)"))
    if os.path.isfile(os.path.join(root, "config", "master.key")):
        cfg.append(("config/master.key", "present in the working tree: confirm it is git-ignored (RAILS-CFG-01)"))
    routes = read(os.path.join(root, "config", "routes.rb"))
    for m in re.finditer(r"mount\s+([\w:]+)[^\n]*", routes):
        guarded = re.search(r"authenticate|constraints|lambda|->", routes[max(0, m.start() - 200):m.end()])
        cfg.append(("config/routes.rb", f"mount {m.group(1)} ({'auth/constraint nearby' if guarded else 'NO auth constraint seen'}) (RAILS-CFG-07)"))
    o.append(table(cfg, ["File", "Result"]))

    o.append("\n## 5. Action Cable and Turbo Streams\n")
    rt = []
    for p in walk(os.path.join(root, "app"), (".rb", ".erb")):
        t = read(p)
        for m in re.finditer(r"stream_from\s+[^\n]+|turbo_stream_from\s+[^\n%]+|broadcast_\w+_to\s*\(?[^\n]+|reject_unauthorized_connection", t):
            rt.append((os.path.relpath(p, root), t.count("\n", 0, m.start()) + 1, m.group(0).strip()[:80]))
    o.append(table(rt, ["File", "Line", "Code"]) + "\nCheck every stream name includes the user or tenant and every subscription is authorised (RAILS-CBL-01, RAILS-CBL-02).\n")

    text = "".join(o)
    if out:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        open(out, "w", encoding="utf-8").write(text)
        print(f"Wrote {out}: {len(rows)} controllers, {len(leads)} leads")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

#!/usr/bin/env python3
"""
run_tests.py - end-to-end tests for the kit's helper scripts, using the fixtures in tests/fixtures.

Run: python3 tests/run_tests.py
Each test runs a script the way the skills do and checks the output for things it must find
(planted problems) and things it must not report. Exit code 1 if any check fails.
"""
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIX = os.path.join(ROOT, "tests", "fixtures")
S = os.path.join(ROOT, "skills")
failures = []


def run(*args):
    r = subprocess.run([sys.executable, "-I", *args], capture_output=True, text=True, timeout=120)
    return r.returncode, r.stdout + r.stderr


def expect(name, text, must=(), must_not=()):
    for m in must:
        if m not in text:
            failures.append(f"{name}: expected to find {m!r}")
    for m in must_not:
        if m in text:
            failures.append(f"{name}: must NOT contain {m!r}")


def test_frontend_scan():
    tmp = tempfile.mkdtemp()
    out = os.path.join(tmp, "fs.md")
    code, log = run(os.path.join(S, "frontend-audit", "scripts", "frontend_scan.py"), os.path.join(FIX, "next-app"), "--out", out)
    text = open(out, encoding="utf-8").read() if os.path.exists(out) else log
    expect("frontend_scan", text, must=[
        "| app/actions.ts | 5 | deleteProject | file-level | NO-AUTH-WORD | no-validation-seen |",
        "| app/actions.ts | 8 | renameProject | file-level | auth-word | validates |",
        "app/api/invoices/[id]/route.ts | 2 | GET | NO-AUTH-WORD",
        "pages/api/export.ts",
        "['/dashboard/:path*']",
        "dangerouslyAllowLocalIP is ON",
        "productionBrowserSourceMaps is ON",
        "NEXT_PUBLIC_STRIPE_SECRET_KEY",
        "Token in browser storage",
        "dangerouslySetInnerHTML",
        "No origin check seen",
        "postMessage to any origin",
        "from '@/lib/db'",
        "logrocket",
        "Root layouts with `<html>` but no `lang`: app/layout.tsx",
        "img without alt",
        "focus outline removed",
    ], must_not=[
        "NEXT_PUBLIC_SUPABASE_ANON_KEY",  # public by design, must not be flagged
        "NEXT_PUBLIC_SITE_URL",
        "node_modules",                   # skipped folder
        "sk_test_FAKEFAKEFAKE",           # values must be masked
    ])
    if code != 0:
        failures.append(f"frontend_scan exit code {code}: {log[-300:]}")
    shutil.rmtree(tmp)


def test_pii_scan():
    tmp = tempfile.mkdtemp()
    out = os.path.join(tmp, "pii.md")
    code, log = run(os.path.join(S, "data-privacy-audit", "scripts", "pii_scan.py"), os.path.join(FIX, "express-api"), "--out", out)
    text = open(out, encoding="utf-8").read() if os.path.exists(out) else log
    expect("pii_scan", text, must=["| contact | email |", "dateOfBirth", "whole object: req.body",
                                   "@sendgrid", "openai", "deletedAt"])
    if code != 0:
        failures.append(f"pii_scan exit code {code}")
    shutil.rmtree(tmp)


def test_quality_scan():
    tmp = tempfile.mkdtemp()
    proj = os.path.join(tmp, "proj")
    shutil.copytree(os.path.join(FIX, "express-api"), proj)
    for c in (["init", "-q"], ["-c", "user.name=Dev A", "-c", "user.email=a@example.com", "add", "."],
              ["-c", "user.name=Dev A", "-c", "user.email=a@example.com", "commit", "-qm", "init"]):
        subprocess.run(["git", "-C", proj, *c], capture_output=True)
    out = os.path.join(tmp, "q.md")
    code, log = run(os.path.join(S, "code-quality-audit", "scripts", "quality_scan.py"), proj, "--out", out)
    text = open(out, encoding="utf-8").read() if os.path.exists(out) else log
    expect("quality_scan", text, must=["JavaScript", "TODO", "check tenant before create", "critical area",
                                       "package.json engines", ">=16", "Dev A"])
    if code != 0:
        failures.append(f"quality_scan exit code {code}")
    shutil.rmtree(tmp)


def test_find_routes():
    code, text = run(os.path.join(S, "tenant-rbac-audit", "scripts", "find_routes.py"), os.path.join(FIX, "express-api"))
    expect("find_routes", text, must=["/admin/users", "/users"])
    if code != 0:
        failures.append(f"find_routes exit code {code}")


def test_view_report():
    tmp = tempfile.mkdtemp()
    parent = os.path.join(tmp, "projects")
    shutil.copytree(os.path.join(ROOT, "examples", "sample-audit-output"), os.path.join(parent, "alpha", "audit-output"))
    os.makedirs(os.path.join(parent, "beta", "audit-output", "evidence"))
    with open(os.path.join(parent, "beta", "audit-output", "03-summary.md"), "w") as f:
        f.write("# Summary\n\n| ID | Severity | Area | Plain title |\n|---|---|---|---|\n| FE-001 | High | Frontend | Server Action has no auth check |\n")
    for n in range(300):
        open(os.path.join(parent, "beta", "audit-output", "evidence", f"e{n}.txt"), "w").write("x")
    code, log = run(os.path.join(S, "audit-report", "scripts", "view_report.py"), parent, "--debug")
    expect("view_report", log, must=["alpha: 8 findings", "beta: 1 findings", "Index of 2 projects"])
    html = open(os.path.join(parent, "alpha", "audit-output", "report.html"), encoding="utf-8").read()
    expect("view_report html", html, must=["Test plan", "RBAC-001", "FE-XSS", "PRIV-DEL"])
    size = os.path.getsize(os.path.join(parent, "beta", "audit-output", "report.html"))
    if size > 150_000:
        failures.append(f"view_report: beta report is {size} bytes; evidence files must not bloat it")
    if code != 0:
        failures.append(f"view_report exit code {code}: {log[-300:]}")
    code, log = run(os.path.join(S, "audit-report", "scripts", "view_report.py"), os.path.join(FIX))
    if code == 0:
        failures.append("view_report should fail with a helpful message when no audit files exist")
    shutil.rmtree(tmp)


def test_install():
    tmp = tempfile.mkdtemp()
    env = dict(os.environ, HOME=tmp)
    os.makedirs(os.path.join(tmp, ".claude", "skills", "audit-report.bak"))
    for _ in range(2):
        r = subprocess.run(["bash", os.path.join(ROOT, "install.sh")], capture_output=True, text=True, env=env)
        if r.returncode != 0:
            failures.append(f"install.sh failed: {r.stderr[-300:]}")
            return
    skills_dir = os.path.join(tmp, ".claude", "skills")
    installed = sorted(os.listdir(skills_dir))
    expected = sorted(d for d in os.listdir(S) if os.path.isfile(os.path.join(S, d, "SKILL.md")))
    if installed != expected:
        failures.append(f"install.sh: installed {installed}, expected {expected} (no .bak folders allowed)")
    cmds = sorted(os.listdir(os.path.join(tmp, ".claude", "commands")))
    if "ig-quick.md" not in cmds or len(cmds) != len(os.listdir(os.path.join(ROOT, "commands"))):
        failures.append(f"install.sh: commands not installed as ig-*.md: {cmds[:5]}")
    if not os.path.isfile(os.path.join(tmp, ".claude", "saas-audit-learnings", "learnings.md")):
        failures.append("install.sh: learnings file not created")
    shutil.rmtree(tmp)


def test_rails_scan():
    code, text = run(os.path.join(S, "rails-audit", "scripts", "rails_scan.py"), os.path.join(FIX, "rails-app"))
    expect("rails_scan", text, must=[
        "| rails | 8.0.2 |", "| ruby | 3.3.4 |", "String SQL", "SQL from params", "Mass assignment",
        "Sensitive param permitted", "Unescaped output", "Redirect from params", "params[:type].constantize",
        "YAML.load(params[:payload])", "Shell / open", "CSRF disabled", "Unscoped find", "render json model",
        "Float money", "force_ssl NOT found", "config.hosts NOT set", "CSP block missing", "mount Sidekiq::Web (NO auth",
        "stream_from \"project_#{params[:id]}\"", "turbo_stream_from \"projects\""])
    if code != 0:
        failures.append(f"rails_scan exit code {code}")


def test_nest_scan():
    code, text = run(os.path.join(S, "nestjs-audit", "scripts", "nest_scan.py"), os.path.join(FIX, "nest-app"))
    expect("nest_scan", text, must=[
        "@nestjs/platform-fastify", "no global guard found", "ValidationPipe without `whitelist`",
        "| GET | /projects/:id | findOne | - | - | - |",
        "| POST | /projects | create | - | JwtAuthGuard | - | - | @Body untyped |",
        "| GET | /projects | list | - | - | PUBLIC |",
        "NO handleConnection", "ORM with request object", "Tenant from header", "Request state in singleton?",
        "CORS any origin", "Swagger setup"])
    if code != 0:
        failures.append(f"nest_scan exit code {code}")


def test_detect_stack():
    import json as _j
    want = {"next-app": {"frontend-audit": "Yes", "ux-ui-audit": "Yes", "nestjs-audit": "No", "rails-audit": "No"},
            "rails-app": {"rails-audit": "Yes", "frontend-audit": "Yes", "integration-broker-audit": "Yes"},
            "nest-app": {"nestjs-audit": "Yes", "frontend-audit": "No", "ux-ui-audit": "No"},
            "express-api": {"ai-features-audit": "Yes", "frontend-audit": "No"}}
    for fx, exp in want.items():
        code, out = run(os.path.join(S, "audit-recon", "scripts", "detect_stack.py"), os.path.join(FIX, fx), "--json")
        try:
            got = {a["skill"]: a["applies"] for a in _j.loads(out)["areas"]}
        except ValueError:
            failures.append(f"detect_stack {fx}: bad JSON: {out[:200]}")
            continue
        for k, v in exp.items():
            if got.get(k) != v:
                failures.append(f"detect_stack {fx}: {k} expected {v}, got {got.get(k)}")


def test_ui_capture():
    """Runs only where node, Chrome and playwright(-core) are available; otherwise reports SKIP."""
    chrome = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    node = shutil.which("node")
    pw_dir = os.environ.get("IG_PLAYWRIGHT_DIR", "")
    if not (chrome and node and pw_dir and os.path.isdir(os.path.join(pw_dir, "node_modules", "playwright-core"))):
        print("  (skip test_ui_capture: set IG_PLAYWRIGHT_DIR to a folder with playwright-core installed)")
        return
    import http.server, threading, functools
    site = tempfile.mkdtemp()
    open(os.path.join(site, "index.html"), "w").write('<html><head><title>T</title></head><body><div style="width:900px">x</div><a href="#">x</a><img src="a.png"></body></html>')
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=site))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    out = os.path.join(site, "out")
    r = subprocess.run([node, os.path.join(S, "ux-ui-audit", "scripts", "ui_capture.mjs"), "--project", pw_dir,
                        "--base", f"http://127.0.0.1:{srv.server_port}", "--pages", "/", "--out", out,
                        "--chrome", chrome, "--widths", "375", "--schemes", "light"], capture_output=True, text=True, timeout=180)
    srv.shutdown()
    rep = open(os.path.join(out, "ui-report.md")).read() if os.path.exists(os.path.join(out, "ui-report.md")) else r.stdout + r.stderr
    expect("ui_capture", rep, must=["| / | 375 | light | 200 | T | **", "1 (x)", "home-375-light.png"])
    if not os.path.exists(os.path.join(out, "home-375-light.png")):
        failures.append("ui_capture: screenshot not written")
    shutil.rmtree(site)


def test_clickup_links():
    tmp = tempfile.mkdtemp()
    out = os.path.join(tmp, "audit-output")
    shutil.copytree(os.path.join(ROOT, "examples", "sample-audit-output"), out)
    open(os.path.join(out, "clickup.json"), "w").write('{"tasks":{"RBAC-001":{"url":"https://app.clickup.com/t/abc"},"INT-003":{"url":"javascript:alert(1)"}}}')
    code, log = run(os.path.join(S, "audit-report", "scripts", "view_report.py"), out)
    html = open(os.path.join(out, "report.html"), encoding="utf-8").read()
    expect("clickup links", html, must=['"cu": "https://app.clickup.com/t/abc"', "Download for ClickUp", "Open in ClickUp", "Send to ClickUp", "/inspector-g:clickup ", "Ticket prefix", "||'INTERNAL'"],
           must_not=["javascript:alert(1)"])
    shutil.rmtree(tmp)


if __name__ == "__main__":
    for t in (test_frontend_scan, test_pii_scan, test_quality_scan, test_find_routes, test_rails_scan, test_nest_scan,
              test_detect_stack, test_view_report, test_clickup_links, test_install, test_ui_capture):
        before = len(failures)
        t()
        print(("PASS " if len(failures) == before else "FAIL ") + t.__name__)
    for f in failures:
        print("  -", f)
    sys.exit(1 if failures else 0)

#!/usr/bin/env python3
"""
frontend_scan.py - quick inventory and lead finder for React / Next.js projects.

Usage:
    python3 frontend_scan.py <project-root> [--out report.md]

It prints (or writes) a markdown report with:
  1. Stack and versions (from package.json files).
  2. Next.js entry points: Server Actions, Route Handlers, Pages API routes,
     proxy/middleware (and matcher), draft mode, cache invalidation, "use cache".
  3. Risky next.config settings.
  4. Leads: XSS sinks, secrets in public env vars, tokens in browser storage,
     postMessage without origin checks, client files importing server code,
     session replay and trackers, accessibility slips.

Everything here is a LEAD. A regex cannot prove a bug or prove safety.
"NO-AUTH-WORD" means no auth-looking call was seen inside the function body:
read the code, because auth may happen in a helper with another name.

Pure standard library. Python 3.9+. Never executes project code.
"""
import json
import os
import re
import sys

SKIP_DIRS = {"node_modules", ".next", ".git", "dist", "build", "out", "coverage",
             ".turbo", ".vercel", ".cache", "storybook-static", ".svelte-kit",
             ".nuxt", ".output", "vendor", "__pycache__", "audit-output"}
CODE_EXT = (".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte", ".astro")
STYLE_EXT = (".css", ".scss", ".sass", ".less")
ENV_FILES = (".env", ".env.local", ".env.example", ".env.sample", ".env.development",
             ".env.production", ".env.staging", ".env.test")
MAX_BYTES = 1_000_000

AUTH_WORDS = re.compile(
    r"\b(auth|getSession|getServerSession|currentUser|getCurrentUser|requireUser|requireAuth|"
    r"requireRole|requireAdmin|verifySession|validateRequest|getUser|session|withAuth|"
    r"checkPermission|authorize|can\(|ability|clerk|kinde|lucia|supabase\.auth|"
    r"getToken|verifyToken|jwtVerify|ensureAuth|protect)\b", re.I)
VALIDATION_WORDS = re.compile(r"\b(z\.|zod|safeParse|\.parse\(|valibot|yup|joi|schema|validate)", re.I)

LEADS = [
    # (category, severity hint, regex, note)
    ("XSS sink", "High?", r"dangerouslySetInnerHTML", "Check the HTML is trusted or sanitised (DOMPurify)."),
    ("XSS sink", "High?", r"\.(innerHTML|outerHTML)\s*=|insertAdjacentHTML\(|document\.write\(", "Raw HTML write."),
    ("XSS sink", "High?", r"\bv-html\s*=", "Vue raw HTML."),
    ("XSS sink", "High?", r"\{@html\s", "Svelte raw HTML."),
    ("Code eval", "High?", r"\beval\(|new\s+Function\(|set(Timeout|Interval)\(\s*['\"`]", "Dynamic code execution."),
    ("Dangerous URL", "Medium?", r"['\"`]javascript:", "javascript: URL in code."),
    ("Open redirect", "Medium?", r"(window\.)?location(\.href)?\s*=\s*[^'\"`;\n]*(search|query|params|get\()", "Redirect built from URL input."),
    ("Open redirect", "Medium?", r"(redirect|router\.(push|replace))\(\s*[^'\"`)\n]*(searchParams|query|params)\b", "Redirect target may come from the URL."),
    ("Token in browser storage", "High?", r"(local|session)Storage\.setItem\(\s*['\"`][^'\"`]*(token|jwt|auth|session|refresh|access)[^'\"`]*['\"`]", "Tokens readable by any script on the page."),
    ("postMessage", "Medium?", r"postMessage\([^)]*,\s*['\"`]\*['\"`]", "postMessage to any origin."),
    ("Prototype pollution", "Medium?", r"\b(_\.merge|merge|deepmerge|defaultsDeep)\([^)]*(req\.|body|query|params|JSON\.parse)", "Deep merge of untrusted data."),
    ("Hard-coded secret", "Critical?", r"(sk_live_[0-9A-Za-z]{10,}|rk_live_[0-9A-Za-z]{10,}|AKIA[0-9A-Z]{16}|-----BEGIN (RSA |EC )?PRIVATE KEY-----|xox[bpas]-[0-9A-Za-z-]{10,}|ghp_[0-9A-Za-z]{30,}|AIza[0-9A-Za-z_-]{35})", "Looks like a real secret. Do not copy it into the report; mask it."),
    ("Source maps", "Low?", r"productionBrowserSourceMaps\s*:\s*true", "Source maps served publicly."),
    ("Auth only in UI?", "Info", r"(isAdmin|role\s*===?\s*['\"`]admin|hasRole|can\(['\"`])", "UI permission check: confirm the server enforces the same rule."),
]
A11Y_LEADS = [
    ("img without alt", r"<img(?![^>]*\balt=)[^>]*>"),
    ("click on non-interactive element", r"<(div|span|li|td)\b[^>]*\bonClick=(?![^>]*\b(role|onKeyDown|onKeyUp|tabIndex)=)"),
    ("anchor without href used as button", r"<a\b(?![^>]*\bhref=)[^>]*\bonClick="),
    ("positive tabIndex", r"tabIndex=\{?['\"]?[1-9]"),
    ("autoFocus", r"\bautoFocus\b"),
]
STYLE_LEADS = [("focus outline removed", r"outline\s*:\s*(none|0)\b")]
TRACKERS = {
    "Session replay": ["logrocket", "@fullstory", "fullstory", "hotjar", "@sentry/replay", "replayIntegration",
                       "posthog-js", "mouseflow", "smartlook", "clarity.ms", "@microsoft/clarity", "inspectlet"],
    "Analytics / pixels": ["@vercel/analytics", "gtag(", "googletagmanager", "react-ga", "mixpanel", "amplitude",
                           "segment", "@segment", "heap", "facebook.net/en_US/fbevents", "fbq(", "linkedin.com/insight",
                           "plausible", "umami", "intercom", "hubspot", "drift", "crisp"],
}
PUBLIC_ENV = re.compile(r"\b(NEXT_PUBLIC_|VITE_|REACT_APP_|PUBLIC_|EXPO_PUBLIC_|NUXT_PUBLIC_|GATSBY_)([A-Z0-9_]+)")
SECRETISH = re.compile(r"(SECRET|PRIVATE|PASSWORD|PASSWD|SERVICE_ROLE|SERVICE_KEY|ADMIN|WEBHOOK|SIGNING|"
                       r"(?<!PUBLISHABLE_)(?<!PUBLIC_)(?<!ANON_)(?<!SITE_)API_KEY|ACCESS_KEY|TOKEN)")
SERVER_IMPORTS = re.compile(r"""from\s+['"](fs|node:fs|child_process|node:child_process|@prisma/client|"""
                            r"""prisma|drizzle-orm[^'"]*|pg|mysql2?|mongodb|mongoose|redis|ioredis|stripe|"""
                            r"""server-only|@aws-sdk/[^'"]+|firebase-admin|@supabase/supabase-js/admin|"""
                            r"""[^'"]*(/server|/db|/database|/lib/db|/secrets?)['"]?)['"]""")


def read(path):
    try:
        if os.path.getsize(path) > MAX_BYTES:
            return ""
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def walk(root):
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not x.startswith(".") or x in (".github",)]
        for fn in files:
            yield os.path.join(d, fn)


def rel(root, p):
    return os.path.relpath(p, root)


def line_of(text, idx):
    return text.count("\n", 0, idx) + 1


def mask(s):
    s = s.strip()
    return s[:4] + "…(masked)" if len(s) > 8 else "(masked)"


def func_body(text, start, limit=4000):
    """Return text of the function starting near `start` (brace matched, best effort)."""
    i = text.find("{", start)
    if i < 0:
        return text[start:start + limit]
    depth = 0
    for j in range(i, min(len(text), i + 20000)):
        c = text[j]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return text[start:j + 1]
    return text[start:start + limit]


def stack(root):
    out, versions = [], {}
    interesting = ("next", "react", "react-dom", "react-server-dom-webpack", "react-server-dom-turbopack",
                   "react-server-dom-parcel", "vite", "react-router", "react-router-dom", "@remix-run/react",
                   "vue", "nuxt", "svelte", "@sveltejs/kit", "@angular/core", "astro", "gatsby",
                   "next-auth", "@auth/core", "@clerk/nextjs", "@supabase/supabase-js", "firebase",
                   "@tanstack/react-query", "swr", "@apollo/client", "redux", "@reduxjs/toolkit", "zustand",
                   "zod", "typescript", "tailwindcss", "dompurify", "isomorphic-dompurify", "sanitize-html",
                   "@sentry/nextjs", "@sentry/react", "eslint-plugin-jsx-a11y", "@axe-core/playwright",
                   "@playwright/test", "cypress", "jest", "vitest", "@testing-library/react", "storybook")
    for p in walk(root):
        if os.path.basename(p) != "package.json":
            continue
        try:
            pkg = json.loads(read(p) or "{}")
        except ValueError:
            continue
        deps = {}
        for k in ("dependencies", "devDependencies", "peerDependencies"):
            deps.update(pkg.get(k) or {})
        found = {k: v for k, v in deps.items() if k in interesting}
        if found or rel(root, p) == "package.json":
            out.append((rel(root, p), pkg.get("engines", {}), found, pkg.get("scripts", {})))
            versions.update(found)
    return out, versions


def scan(root):
    R = {"actions": [], "handlers": [], "pages_api": [], "proxy": [], "draft": [], "reval": [], "usecache": [],
         "config": [], "leads": [], "env": [], "client_server": [], "trackers": {}, "a11y": [], "style": [],
         "html_lang": [], "files": 0}
    lead_res = [(c, s, re.compile(r, re.I if c in ("Token in browser storage",) else 0), n) for c, s, r, n in LEADS]
    a11y_res = [(n, re.compile(r)) for n, r in A11Y_LEADS]
    style_res = [(n, re.compile(r, re.I)) for n, r in STYLE_LEADS]
    for p in walk(root):
        name = os.path.basename(p)
        rp = rel(root, p)
        low = name.lower()
        if name in ENV_FILES or low.startswith(".env"):
            for m in re.finditer(r"^\s*([A-Z0-9_]+)\s*=\s*(.*)$", read(p), re.M):
                pm = PUBLIC_ENV.match(m.group(1))
                if pm and SECRETISH.search(pm.group(2)):
                    val = m.group(2).strip().strip("'\"")
                    R["env"].append((rp, m.group(1), mask(val) if val else "(empty)"))
            continue
        if low.endswith(STYLE_EXT):
            t = read(p)
            for n, rx in style_res:
                for m in rx.finditer(t):
                    R["style"].append((n, rp, line_of(t, m.start())))
            continue
        if not low.endswith(CODE_EXT):
            continue
        t = read(p)
        if not t:
            continue
        R["files"] += 1
        parts = rp.replace("\\", "/").split("/")
        is_client = bool(re.match(r"\s*(//[^\n]*\n\s*|/\*.*?\*/\s*)*['\"]use client['\"]", t, re.S))
        top_server = bool(re.match(r"\s*(//[^\n]*\n\s*|/\*.*?\*/\s*)*['\"]use server['\"]", t, re.S))

        # next.config
        if re.match(r"next\.config\.(js|mjs|ts|cjs)$", name):
            for key, note in (
                (r"rewrites\s*\(", "rewrites: check destinations are a fixed allow-list (NEXT-25)"),
                (r"redirects\s*\(", "redirects: check no untrusted full URL (NEXT-26)"),
                (r"remotePatterns", "images.remotePatterns: check every field is set (NEXT-27)"),
                (r"domains\s*:", "images.domains (old setting): prefer precise remotePatterns (NEXT-27)"),
                (r"dangerouslyAllowLocalIP\s*:\s*true", "images.dangerouslyAllowLocalIP is ON (SSRF risk, NEXT-27)"),
                (r"dangerouslyAllowSVG\s*:\s*true", "images.dangerouslyAllowSVG is ON (NEXT-27)"),
                (r"productionBrowserSourceMaps\s*:\s*true", "productionBrowserSourceMaps is ON (NEXT-28)"),
                (r"allowedOrigins", "serverActions.allowedOrigins set: check it is narrow (NEXT-13)"),
                (r"bodySizeLimit", "serverActions.bodySizeLimit set: check value (NEXT-14)"),
                (r"headers\s*\(", "headers(): check security headers and CSP (FE-HDR-01, FE-CSP-01)"),
                (r"taint\s*:\s*true", "experimental.taint is on (good, NEXT-19)"),
                (r"ignoreBuildErrors\s*:\s*true", "typescript.ignoreBuildErrors is ON (FE-BLD-01)"),
                (r"ignoreDuringBuilds\s*:\s*true", "eslint.ignoreDuringBuilds is ON (FE-BLD-02)"),
            ):
                for m in re.finditer(key, t):
                    R["config"].append((rp, line_of(t, m.start()), note))

        # proxy / middleware
        if re.match(r"(middleware|proxy)\.(js|ts|mjs)$", name) and len(parts) <= 3:
            mm = re.search(r"matcher\s*:\s*(\[[^\]]*\]|['\"][^'\"]*['\"])", t, re.S)
            R["proxy"].append((rp, (mm.group(1).replace("\n", " ")[:300] if mm else "NO MATCHER (runs on every route)")))

        # Route handlers
        if re.match(r"route\.(js|ts|mjs)$", name) and "app" in parts:
            for m in re.finditer(r"export\s+(async\s+)?(function\s+|const\s+)(GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS)\b", t):
                body = func_body(t, m.start())
                R["handlers"].append((rp, line_of(t, m.start()), m.group(3),
                                      "auth-word" if AUTH_WORDS.search(body) else "NO-AUTH-WORD",
                                      "validates" if VALIDATION_WORDS.search(body) else "no-validation-seen",
                                      "webhook?" if re.search(r"webhook|signature|svix|stripe-signature", body, re.I) else ""))
        # Pages API routes
        if "pages" in parts and "api" in parts and parts.index("api") == parts.index("pages") + 1:
            R["pages_api"].append((rp, "auth-word" if AUTH_WORDS.search(t) else "NO-AUTH-WORD",
                                   "validates" if VALIDATION_WORDS.search(t) else "no-validation-seen"))

        # Server actions
        if top_server:
            for m in re.finditer(r"export\s+(async\s+function\s+(\w+)|const\s+(\w+)\s*=\s*(async)?)", t):
                fn = m.group(2) or m.group(3)
                body = func_body(t, m.start())
                R["actions"].append((rp, line_of(t, m.start()), fn, "file-level",
                                     "auth-word" if AUTH_WORDS.search(body) else "NO-AUTH-WORD",
                                     "validates" if VALIDATION_WORDS.search(body) else "no-validation-seen"))
        else:
            for m in re.finditer(r"['\"]use server['\"]", t):
                # inline action: find the enclosing function header before it
                head = t.rfind("function", 0, m.start())
                arrow = t.rfind("=>", 0, m.start())
                start = max(head, arrow, 0)
                nm = re.search(r"function\s+(\w+)", t[start:m.start()])
                body = func_body(t, start)
                R["actions"].append((rp, line_of(t, m.start()), nm.group(1) if nm else "(inline)", "inline",
                                     "auth-word" if AUTH_WORDS.search(body) else "NO-AUTH-WORD",
                                     "validates" if VALIDATION_WORDS.search(body) else "no-validation-seen"))

        for rx, key in ((r"draftMode\(\)\s*\.\s*enable|\(await\s+draftMode\(\)\)\.enable", "draft"),
                        (r"\b(revalidatePath|revalidateTag|updateTag|res\.revalidate)\(", "reval"),
                        (r"['\"]use cache(:\s*\w+)?['\"]|unstable_cache\(", "usecache")):
            for m in re.finditer(rx, t):
                R[key].append((rp, line_of(t, m.start()), t[m.start():m.start() + 60].split("\n")[0]))

        if is_client:
            for m in SERVER_IMPORTS.finditer(t):
                R["client_server"].append((rp, line_of(t, m.start()), m.group(0)[:100]))

        if name.startswith("layout.") and "app" in parts and "<html" in t and not re.search(r"<html[^>]*\blang=", t):
            R["html_lang"].append(rp)

        for cat, sev, rx, note in lead_res:
            for m in rx.finditer(t):
                snippet = t[m.start():m.start() + 90].split("\n")[0]
                if cat == "Hard-coded secret":
                    snippet = mask(m.group(0))
                R["leads"].append((cat, sev, rp, line_of(t, m.start()), snippet, note))
        if "addEventListener" in t and re.search(r"addEventListener\(\s*['\"]message['\"]", t):
            for m in re.finditer(r"addEventListener\(\s*['\"]message['\"]", t):
                body = t[m.start():m.start() + 1500]
                if not re.search(r"\.origin\b", body):
                    R["leads"].append(("postMessage", "Medium?", rp, line_of(t, m.start()),
                                       "message listener", "No origin check seen near the listener (FE-MSG-01)."))
        for m in re.finditer(r"process\.env\.((NEXT_PUBLIC_|VITE_|REACT_APP_)[A-Z0-9_]+)|import\.meta\.env\.(VITE_[A-Z0-9_]+)", t):
            var = m.group(1) or m.group(3)
            pm = PUBLIC_ENV.match(var)
            if pm and SECRETISH.search(pm.group(2)):
                R["env"].append((rp + f":{line_of(t, m.start())}", var, "used in code"))
        tl = t.lower()
        for group, needles in TRACKERS.items():
            for n in needles:
                if n.lower() in tl:
                    R["trackers"].setdefault(group, set()).add(n)
        if low.endswith((".jsx", ".tsx", ".vue", ".svelte", ".astro")):
            for n, rx in a11y_res:
                for m in rx.finditer(t):
                    R["a11y"].append((n, rp, line_of(t, m.start())))
    return R


def table(rows, header):
    if not rows:
        return "_None found._\n"
    s = "| " + " | ".join(header) + " |\n|" + "---|" * len(header) + "\n"
    for r in rows:
        s += "| " + " | ".join(str(x).replace("|", "\\|") for x in r) + " |\n"
    return s


def report(root, R, pkgs, versions):
    o = [f"# Frontend scan: {os.path.basename(os.path.abspath(root))}\n",
         "Everything below is a LEAD for a human or Claude to read, not a confirmed finding.\n",
         f"Code files scanned: {R['files']}\n", "## 1. Stack and versions\n"]
    for path, engines, found, scripts in pkgs:
        o.append(f"**{path}**" + (f" (engines: {engines})" if engines else "") + "\n")
        o.append(table(sorted(found.items()), ["Package", "Version range"]))
    if any(k in versions for k in ("next", "react", "react-dom")):
        o.append("\n> Check these exact versions against current advisories on the day of the audit "
                 "(nextjs.org/blog security releases, github.com/vercel/next.js/security, "
                 "github.com/facebook/react/security). Checklist FE-VER-01.\n")
    o.append("\n## 2. Next.js entry points (each is a public HTTP endpoint)\n")
    o.append("### Server Actions\n" + table(R["actions"], ["File", "Line", "Action", "Kind", "Auth", "Validation"]))
    o.append("### Route Handlers (app router)\n" + table(R["handlers"], ["File", "Line", "Method", "Auth", "Validation", "Note"]))
    o.append("### Pages API routes\n" + table(R["pages_api"], ["File", "Auth", "Validation"]))
    o.append("### Proxy / middleware\n" + table(R["proxy"], ["File", "Matcher"]))
    o.append("### Draft Mode enable calls\n" + table(R["draft"], ["File", "Line", "Code"]))
    o.append("### Cache invalidation calls\n" + table(R["reval"], ["File", "Line", "Code"]))
    o.append("### Cached functions (`use cache`, `unstable_cache`)\n" + table(R["usecache"], ["File", "Line", "Code"]))
    o.append("\n## 3. next.config settings to review\n" + table(R["config"], ["File", "Line", "Note"]))
    o.append("\n## 4. Leads\n### Public env vars with secret-looking names (FE-ENV-01)\n"
             + table(R["env"], ["Where", "Variable", "Value / use"]))
    o.append("### Client components importing server-only code (NEXT-18)\n"
             + table(R["client_server"], ["File", "Line", "Import"]))
    o.append("### Code leads\n" + table(sorted(R["leads"]), ["Type", "Severity hint", "File", "Line", "Snippet", "Note"]))
    o.append("### Third-party trackers and session replay seen in code (FE-PRIV-01, FE-PRIV-02)\n")
    if R["trackers"]:
        for g, s in R["trackers"].items():
            o.append(f"- **{g}:** {', '.join(sorted(s))}\n")
    else:
        o.append("_None found._\n")
    o.append("\n### Accessibility leads (A11Y)\n")
    if R["html_lang"]:
        o.append("Root layouts with `<html>` but no `lang`: " + ", ".join(R["html_lang"]) + "\n\n")
    o.append(table(sorted(R["a11y"] + R["style"]), ["Lead", "File", "Line"]))
    o.append("\n## 5. What this scan cannot see\n- Auth done in helpers with other names, or by a wrapper (check NO-AUTH-WORD rows by reading the code).\n"
             "- Data leaking through props or the RSC payload (needs reading the code or a live check).\n"
             "- Cache keys and audiences, runtime headers, real Core Web Vitals, screen reader behaviour.\n")
    return "".join(o)


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0 if len(argv) >= 2 else 1
    root = argv[1]
    if not os.path.isdir(root):
        print(f"Not a folder: {root}", file=sys.stderr)
        return 1
    out = None
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]
    pkgs, versions = stack(root)
    R = scan(root)
    text = report(root, R, pkgs, versions)
    if out:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            f.write(text)
        n_ep = len(R["actions"]) + len(R["handlers"]) + len(R["pages_api"])
        print(f"Wrote {out}: {n_ep} entry points, {len(R['leads'])} code leads, "
              f"{len(R['env'])} env leads, {len(R['a11y']) + len(R['style'])} a11y leads")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

#!/usr/bin/env python3
"""
quality_scan.py - maintainability facts for a codebase handover.

Usage:
    python3 quality_scan.py <project-root> [--out report.md] [--since "12 months ago"]

Reports (facts and leads, not judgements):
  1. Size and language mix.
  2. Largest source files.
  3. Change hotspots from git history (commits touching a file x its size).
  4. Tests vs source per top-level area.
  5. TODO / FIXME / HACK / XXX markers.
  6. Type-safety and lint escapes (any, ts-ignore, type: ignore, eslint-disable, noqa, nolint).
  7. Authorship concentration (bus factor) from git.
  8. Runtime versions declared (.nvmrc, engines, .python-version, go.mod, Dockerfile FROM).

Pure standard library. Python 3.9+. Reads git history with `git log` if available. Never runs project code.
"""
import collections
import json
import os
import re
import subprocess
import sys

SKIP = {"node_modules", ".next", ".git", "dist", "build", "out", "coverage", ".venv", "venv", "env",
        "__pycache__", "vendor", "target", ".turbo", ".gradle", "bin", "obj", "audit-output", ".cache"}
LANG = {".py": "Python", ".js": "JavaScript", ".jsx": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript",
        ".ts": "TypeScript", ".tsx": "TypeScript", ".go": "Go", ".rb": "Ruby", ".java": "Java", ".kt": "Kotlin",
        ".cs": "C#", ".php": "PHP", ".rs": "Rust", ".ex": "Elixir", ".exs": "Elixir", ".swift": "Swift",
        ".vue": "Vue", ".svelte": "Svelte", ".sql": "SQL", ".scala": "Scala", ".dart": "Dart"}
TEST_RE = re.compile(r"(^|/)(tests?|__tests__|spec|specs|e2e|cypress|playwright)(/|$)|"
                     r"(\.|_)(test|spec)\.[a-z]+$|^test_.*\.py$|_test\.(go|py|rb|exs)$", re.I)
MARK = re.compile(r"\b(TODO|FIXME|HACK|XXX)\b[:\s]?(.{0,100})")
ESCAPES = {
    "TS any": re.compile(r":\s*any\b|as\s+any\b|<any>"),
    "ts-ignore / ts-nocheck / ts-expect-error": re.compile(r"@ts-(ignore|nocheck|expect-error)"),
    "eslint-disable": re.compile(r"eslint-disable"),
    "Python type: ignore": re.compile(r"#\s*type:\s*ignore"),
    "Python noqa": re.compile(r"#\s*noqa"),
    "Go nolint": re.compile(r"//\s*nolint"),
    "Empty catch / bare except": re.compile(r"catch\s*(\([^)]*\))?\s*\{\s*\}|except\s*:\s*pass|except\s+Exception\s*:\s*pass"),
}
CRITICAL_WORDS = re.compile(r"auth|permission|role|rbac|tenant|billing|invoice|payment|refund|ledger|price|tax|"
                            r"subscription|webhook|delete|security|crypto|token|session", re.I)


def files(root):
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP and not x.startswith(".")]
        for f in fs:
            ext = os.path.splitext(f)[1].lower()
            if ext in LANG:
                yield os.path.join(d, f), ext


def count_lines(p):
    try:
        with open(p, "rb") as f:
            if os.path.getsize(p) > 3_000_000:
                return 0, ""
            data = f.read()
        return data.count(b"\n") + 1, data.decode("utf-8", "replace")
    except OSError:
        return 0, ""


def git(root, *args):
    try:
        r = subprocess.run(["git", "-C", root, *args], capture_output=True, text=True, timeout=120)
        return r.stdout if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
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
    root = os.path.abspath(argv[1])
    if not os.path.isdir(root):
        print(f"Not a folder: {root}", file=sys.stderr)
        return 1
    out = argv[argv.index("--out") + 1] if "--out" in argv else None
    since = argv[argv.index("--since") + 1] if "--since" in argv else "12 months ago"

    langs = collections.Counter()
    sizes = {}
    area = collections.defaultdict(lambda: [0, 0])  # area -> [src lines, test lines]
    marks, escapes = [], collections.Counter()
    escape_crit = collections.Counter()
    for p, ext in files(root):
        rp = os.path.relpath(p, root).replace("\\", "/")
        n, text = count_lines(p)
        langs[LANG[ext]] += n
        is_test = bool(TEST_RE.search(rp))
        top = rp.split("/")[0] if "/" in rp else "(root)"
        if top in ("src", "app", "apps", "packages", "services", "lib") and rp.count("/") >= 2:
            top = "/".join(rp.split("/")[:2])
        area[top][1 if is_test else 0] += n
        if not is_test:
            sizes[rp] = n
        for m in MARK.finditer(text):
            marks.append((m.group(1), rp, text.count("\n", 0, m.start()) + 1, m.group(2).strip()[:80],
                          "critical area" if CRITICAL_WORDS.search(rp) else ""))
        if not is_test:
            for k, rx in ESCAPES.items():
                c = len(rx.findall(text))
                if c:
                    escapes[k] += c
                    if CRITICAL_WORDS.search(rp):
                        escape_crit[k] += c

    o = [f"# Code quality scan: {os.path.basename(root)}\n\nFacts and leads for the code-quality-audit skill.\n\n## 1. Size and languages\n"]
    o.append(table([(k, f"{v:,}") for k, v in langs.most_common()], ["Language", "Lines"]))
    o.append("\n## 2. Largest source files (CQ-MNT-02)\n")
    o.append(table([(rp, f"{n:,}", "critical area" if CRITICAL_WORDS.search(rp) else "")
                    for rp, n in sorted(sizes.items(), key=lambda x: -x[1])[:25]], ["File", "Lines", "Note"]))

    log = git(root, "log", f"--since={since}", "--name-only", "--pretty=format:@@%an")
    churn, authors_all, authors_crit = collections.Counter(), collections.Counter(), collections.Counter()
    author = None
    for line in log.splitlines():
        if line.startswith("@@"):
            author = line[2:].strip()
            continue
        line = line.strip()
        if line and line in sizes:
            churn[line] += 1
            authors_all[author] += 1
            if CRITICAL_WORDS.search(line):
                authors_crit[author] += 1
    o.append(f"\n## 3. Change hotspots since {since} (CQ-MNT-01)\nScore = commits touching the file x lines. High score = complex and often changed.\n\n")
    if churn:
        hs = sorted(((c * sizes[f], f, c, sizes[f]) for f, c in churn.items()), reverse=True)[:25]
        o.append(table([(f, c, f"{n:,}", f"{s:,}", "critical area" if CRITICAL_WORDS.search(f) else "")
                        for s, f, c, n in hs], ["File", "Commits", "Lines", "Score", "Note"]))
    else:
        o.append("_No git history available (not a git repo, or no commits in range)._\n")

    o.append("\n## 4. Tests vs source by area (TST-02)\n")
    rows = []
    for a, (s, t) in sorted(area.items(), key=lambda x: -(x[1][0] + x[1][1])):
        if s + t == 0:
            continue
        ratio = f"{t / s:.2f}" if s else "only tests"
        rows.append((a, f"{s:,}", f"{t:,}", ratio, "NO TESTS" if s > 200 and t == 0 else ""))
    o.append(table(rows[:40], ["Area", "Source lines", "Test lines", "Test/source", "Note"]))

    o.append("\n## 5. TODO / FIXME / HACK / XXX (CQ-MNT-05)\n")
    crit_first = sorted(marks, key=lambda x: (x[4] == "", x[1]))
    o.append(f"Total: {len(marks)} (in critical areas: {sum(1 for m in marks if m[4])}). Showing up to 60, critical areas first.\n\n")
    o.append(table(crit_first[:60], ["Marker", "File", "Line", "Text", "Note"]))

    o.append("\n## 6. Type-safety and lint escapes in source (CQ-MNT-04)\n")
    o.append(table([(k, v, escape_crit.get(k, 0)) for k, v in escapes.most_common()], ["Escape", "Count", "In critical-area files"]))

    o.append(f"\n## 7. Authorship concentration since {since} (CQ-DOC-06)\nFile-changes per author. Names are kept as in git; do not judge people, judge the risk.\n\n")
    tot, totc = sum(authors_all.values()), sum(authors_crit.values())
    if tot:
        o.append(table([(a, c, f"{100 * c / tot:.0f}%", authors_crit.get(a, 0),
                         f"{100 * authors_crit.get(a, 0) / totc:.0f}%" if totc else "-")
                        for a, c in authors_all.most_common(10)],
                       ["Author", "File changes", "Share", "Critical-area changes", "Share of critical"]))
        top_share = authors_crit.most_common(1)[0][1] / totc if totc else 0
        if top_share > 0.6:
            o.append(f"\n**Lead:** one author made {top_share:.0%} of changes in critical areas. Knowledge-concentration risk.\n")
    else:
        o.append("_No git history available._\n")

    o.append("\n## 8. Declared runtime versions (CQ-DEP-01)\nCheck each against endoflife.date on the day of the audit.\n\n")
    rv = []
    for fn in (".nvmrc", ".node-version", ".python-version", ".ruby-version", ".tool-versions", "runtime.txt"):
        p = os.path.join(root, fn)
        if os.path.isfile(p):
            rv.append((fn, open(p, encoding="utf-8", errors="replace").read().strip()[:80]))
    pj = os.path.join(root, "package.json")
    if os.path.isfile(pj):
        try:
            e = json.load(open(pj, encoding="utf-8")).get("engines")
            if e:
                rv.append(("package.json engines", json.dumps(e)))
        except ValueError:
            pass
    for fn, rx in (("go.mod", r"^go\s+(\S+)"), ("pyproject.toml", r"requires-python\s*=\s*['\"]([^'\"]+)"),
                   ("Gemfile", r"^ruby\s+['\"]([^'\"]+)")):
        p = os.path.join(root, fn)
        if os.path.isfile(p):
            m = re.search(rx, open(p, encoding="utf-8", errors="replace").read(), re.M)
            if m:
                rv.append((fn, m.group(1)))
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP and not x.startswith(".")]
        for f in fs:
            if f.startswith("Dockerfile"):
                for m in re.finditer(r"^FROM\s+(\S+)", open(os.path.join(d, f), encoding="utf-8", errors="replace").read(), re.M | re.I):
                    rv.append((os.path.relpath(os.path.join(d, f), root), m.group(1)))
    o.append(table(rv, ["Source", "Version"]))
    text = "".join(o)
    if out:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"Wrote {out}: {sum(langs.values()):,} lines, {len(marks)} markers, {len(churn)} files with history")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

#!/usr/bin/env python3
"""Build an interactive HTML report from audit-output folders.

Usage:
    python3 view_report.py [path] [--open] [--debug]

`path` can be:
  * an audit-output folder                 -> writes <folder>/report.html
  * a project folder containing audit-output
  * a parent folder with MANY projects     -> one report.html per project plus
                                              audit-index.html in `path`
Defaults to ./audit-output, or the current folder if that does not exist.

No internet and no packages needed (Python 3.9+). Only report.html /
audit-index.html are written; your audit files are never changed.
"""
import html
import json
import os
import re
import sys
import time
import webbrowser

SEVS = ["Critical", "High", "Medium", "Low", "Info"]
KNOWN = ("00-quick-scan.md", "00-system-map.md", "01-coverage.md", "02-findings.md", "03-summary.md", "04-not-checked.md", "05-test-plan.md")
SKIP = {".git", "node_modules", "vendor", "dist", "build", ".venv", "venv", "__pycache__", ".next", "target"}
ID_HEAD = re.compile(r"^\s*(?:finding\s+)?[\[(]?\s*([A-Z][A-Z0-9]{0,9}(?:-[A-Z0-9]{1,9})*-\d{1,4})\s*[\])]?\s*[:\-\u2013\u2014.]*\s*(.*)$", re.I)
KEYMAP = {"severity": "severity", "risk": "severity", "risk level": "severity", "confidence": "confidence",
          "area": "area", "category": "area", "domain": "area", "where": "where", "location": "where",
          "file": "where", "affected": "where", "effort": "effort", "fix effort": "effort", "related": "related"}


# ----------------------------------------------------------------- markdown
def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', s)
    return s


def split_row(line):
    line = line.strip()
    line = line[1:] if line.startswith("|") else line
    line = line[:-1] if line.endswith("|") else line
    return [c.strip() for c in line.split("|")]


def is_sep(line):
    return bool(re.match(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$", line))


def norm_status(s):
    u = re.sub(r"[^A-Z/ ]", "", s.upper()).strip()
    if u.startswith("FAIL"): return "FAIL"
    if u.startswith("POSSIBLE") or u.startswith("POSS"): return "POSSIBLE"
    if u.startswith("PASS"): return "PASS"
    if "NOT APPLICABLE" in u or u in ("NA", "N/A"): return "NA"
    if "COULD NOT" in u or u == "CNC": return "CNC"
    return ""


def td(c):
    st = norm_status(c)
    if st and len(c) < 24:
        return f'<td><span class="pill st-{st}">{html.escape(c.strip())}</span></td>'
    m = c.strip().title()
    if m in SEVS:
        return f'<td><span class="pill sev-{m}">{m}</span></td>'
    return f"<td>{inline(c)}</td>"


def md(text):
    out, lines, i = [], text.splitlines(), 0
    while i < len(lines):
        ln = lines[i]
        if ln.strip().startswith("```"):
            buf, i = [], i + 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i]); i += 1
            out.append("<pre><code>" + html.escape("\n".join(buf)) + "</code></pre>"); i += 1; continue
        m = re.match(r"^(#{1,6})\s+(.*)", ln)
        if m:
            n = min(len(m.group(1)) + 2, 6)
            out.append(f"<h{n}>{inline(m.group(2))}</h{n}>"); i += 1; continue
        if ln.strip().startswith("|") and i + 1 < len(lines) and is_sep(lines[i + 1]):
            head = split_row(ln); i += 2; rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i])); i += 1
            t = ['<div class="tw"><table>']
            if any(head):
                t.append("<thead><tr>" + "".join(f"<th>{inline(h)}</th>" for h in head) + "</tr></thead>")
            t.append("<tbody>" + "".join("<tr>" + "".join(td(c) for c in r) + "</tr>" for r in rows) + "</tbody></table></div>")
            out.append("".join(t)); continue
        if re.match(r"^\s*[-*]\s+", ln) or re.match(r"^\s*\d+[.)]\s+", ln):
            ordered = bool(re.match(r"^\s*\d+[.)]\s+", ln))
            pat = r"^\s*\d+[.)]\s+(.*)" if ordered else r"^\s*[-*]\s+(.*)"
            items = []
            while i < len(lines) and re.match(pat, lines[i]):
                items.append(re.match(pat, lines[i]).group(1)); i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>"); continue
        if ln.strip().startswith(">"):
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip().lstrip(">").strip()); i += 1
            out.append("<blockquote>" + inline(" ".join(buf)) + "</blockquote>"); continue
        if re.match(r"^\s*---+\s*$", ln):
            out.append("<hr>"); i += 1; continue
        if re.match(r"^\s*\*\*[^*]+\*\*\s*$", ln):
            out.append(f"<h5>{inline(ln.strip().strip('*'))}</h5>"); i += 1; continue
        if not ln.strip():
            i += 1; continue
        buf = []
        while i < len(lines) and lines[i].strip() and not re.match(
                r"^(#{1,6}\s|```|\s*\||\s*[-*]\s|\s*\d+[.)]\s|>|\s*\*\*[^*]+\*\*\s*$)", lines[i]):
            buf.append(lines[i].strip()); i += 1
        if not buf:
            buf = [lines[i].strip()]; i += 1
        out.append("<p>" + inline(" ".join(buf)) + "</p>")
    return "\n".join(out)


# ----------------------------------------------------------------- parsing
def read(folder, name):
    p = os.path.join(folder, name)
    if os.path.isfile(p):
        with open(p, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    return None


def norm_sev(v):
    v = (v or "").lower()
    for k in SEVS:
        if k.lower() in v:
            return k
    if "moderate" in v: return "Medium"
    if "informational" in v or "note" in v: return "Info"
    return ""


def norm_conf(v):
    v = (v or "").lower()
    if "possible" in v or "likely" in v or "unverified" in v: return "Possible"
    if "confirm" in v: return "Confirmed"
    return v.title() if v else ""


def try_meta(line):
    pats = [r"^\|\s*\**([A-Za-z ]+?)\**\s*\|\s*(.+?)\s*\|?\s*$",
            r"^\s*[-*]?\s*\*\*([A-Za-z ]+?):\*\*\s*(.+)$",
            r"^\s*[-*]?\s*\*\*([A-Za-z ]+?)\*\*\s*:\s*(.+)$",
            r"^\s*[-*]?\s*([A-Za-z ]+?):\s+(.+)$"]
    for p in pats:
        m = re.match(p, line)
        if m:
            k = m.group(1).strip().lower()
            if k in KEYMAP:
                return KEYMAP[k], m.group(2).strip().strip("*").strip()
    return None


def canon(label):
    l = label.lower()
    if re.search(r"verif|check the fix|how to check|test the fix|confirm the fix", l): return "How to check the fix worked"
    if re.search(r"how to fix|fix it|remediat|recommend|solution|steps to fix", l): return "How to fix it"
    if re.search(r"matter|impact|risk|consequence|why", l): return "Why it matters"
    if re.search(r"evidence|how we know|proof|reproduc", l): return "Evidence"
    if re.search(r"wrong|what is|summary|description|issue|problem|overview", l): return "What is wrong"
    return label.strip().rstrip(":")


def split_sections(body):
    secs, cur, buf = [], None, []
    def flush():
        txt = "\n".join(buf).strip()
        if txt:
            secs.append((cur or "Details", txt))
    for ln in body.splitlines():
        m = re.match(r"^\s*\*\*(.+?)\*\*:?\s*$", ln) or re.match(r"^\s*#{3,6}\s+(.*)$", ln)
        if m:
            flush(); buf = []; cur = canon(m.group(1)); continue
        buf.append(ln)
    flush()
    merged = {}
    for k, v in secs:
        merged[k] = (merged[k] + "\n\n" + v) if k in merged else v
    return list(merged.items())


def parse_cards(text):
    heads = [(m.start(), len(m.group(1)), m.group(2)) for m in re.finditer(r"(?m)^(#{2,5})\s+(.*)$", text)]
    id_heads = [h for h in heads if ID_HEAD.match(h[2])]
    if not id_heads:
        return []
    levels = {}
    for h in id_heads:
        levels[h[1]] = levels.get(h[1], 0) + 1
    lvl = max(levels, key=lambda k: (levels[k], -k))
    id_heads = [h for h in id_heads if h[1] == lvl]
    out = []
    for n, (pos, _, title_line) in enumerate(id_heads):
        end = len(text)
        for h in heads:
            if h[0] > pos and h[1] <= lvl:
                end = h[0]; break
        block = text[pos:end].split("\n", 1)
        body = block[1] if len(block) > 1 else ""
        m = ID_HEAD.match(title_line)
        fid, title = m.group(1).upper(), m.group(2).strip().strip("*").strip() or m.group(1)
        meta, keep = {}, []
        for k, ln in enumerate(body.splitlines()):
            tm = try_meta(ln) if k < 40 else None
            if tm and tm[0] not in meta:
                meta[tm[0]] = tm[1]; continue
            if k < 40 and (is_sep(ln) or re.match(r"^\|\s*\|\s*\|?\s*$", ln)):
                continue
            keep.append(ln)
        sev = norm_sev(meta.get("severity", "")) or norm_sev(title_line)
        out.append({"id": fid, "title": title, "sev": sev or "Unrated", "conf": norm_conf(meta.get("confidence", "")) or "Unknown",
                    "area": meta.get("area", ""), "where": meta.get("where", "").strip("`"), "effort": meta.get("effort", ""),
                    "related": meta.get("related", ""), "raw": "\n".join(keep).strip(), "src": "card"})
    return out


def parse_tables(text):
    """Yield (header_list, rows) for every markdown table."""
    lines, i = text.splitlines(), 0
    while i < len(lines):
        if lines[i].strip().startswith("|") and i + 1 < len(lines) and is_sep(lines[i + 1]):
            head = [h.lower() for h in split_row(lines[i])]; i += 2; rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i])); i += 1
            yield head, rows
        else:
            i += 1


def findings_from_tables(text):
    out = []
    for head, rows in parse_tables(text):
        def col(*names):
            for n, h in enumerate(head):
                if any(x in h for x in names):
                    return n
            return None
        ci, cs = col("id"), col("severity")
        if ci is None or cs is None:
            continue
        cc, ca, ct, cw, ce = col("confidence"), col("area"), col("title"), col("where", "location"), col("effort")
        for r in rows:
            if len(r) <= max(ci, cs):
                continue
            m = re.search(r"([A-Z][A-Z0-9]{0,9}(?:-[A-Z0-9]{1,9})*-\d{1,4})", r[ci].upper())
            if not m:
                continue
            g = lambda c: r[c] if c is not None and c < len(r) else ""
            out.append({"id": m.group(1), "title": g(ct).strip("*") or m.group(1), "sev": norm_sev(r[cs]) or "Unrated",
                        "conf": norm_conf(g(cc)) or "Unknown", "area": g(ca), "where": g(cw).strip("`"),
                        "effort": g(ce), "related": "", "raw": "", "src": "table"})
    return out


def parse_coverage(text):
    items = []
    for head, rows in parse_tables(text):
        cs = next((n for n, h in enumerate(head) if "status" in h), None)
        if cs is None:
            continue
        ci = next((n for n, h in enumerate(head) if h.startswith("check") or "id" in h), 0)
        cit = next((n for n, h in enumerate(head) if "item" in h or "description" in h), None)
        for r in rows:
            if len(r) <= cs:
                continue
            st = norm_status(r[cs])
            if not st:
                continue
            ident = re.sub(r"[`*]", "", r[ci]).strip() if ci < len(r) else ""
            item = r[cit] if cit is not None and cit < len(r) else ""
            note = r[-1] if len(r) > cs + 1 else ""
            items.append({"id": ident, "item": item, "st": st, "note": note,
                          "grp": (re.sub(r"[-_ ]?\d+[a-z]?$", "", ident).upper() or ident.upper()) if ident else "OTHER"})
    return items


def discover(path, debug=False):
    path = os.path.abspath(path)
    if any(os.path.isfile(os.path.join(path, k)) for k in KNOWN):
        return [path]
    found = []
    base_depth = path.rstrip(os.sep).count(os.sep)
    for root, dirs, files in os.walk(path):
        dirs[:] = [d for d in dirs if d not in SKIP and not d.startswith(".")]
        if root.count(os.sep) - base_depth > 5:
            dirs[:] = []
            continue
        if any(k in files for k in KNOWN):
            found.append(root); dirs[:] = [d for d in dirs if d != "evidence"]
    return sorted(found)


def project_name(folder):
    base = os.path.basename(folder.rstrip(os.sep))
    if base.lower() in ("audit-output", "audit", "output"):
        return os.path.basename(os.path.dirname(folder.rstrip(os.sep))) or base
    return base


def load_project(folder, debug=False):
    ftxt = read(folder, "02-findings.md")
    if ftxt is None:
        for fn in sorted(os.listdir(folder)):
            if fn.lower().endswith(".md") and "finding" in fn.lower():
                ftxt = read(folder, fn); break
    summary = read(folder, "03-summary.md") or ""
    try:
        cu = (json.loads(read(folder, "clickup.json") or "{}").get("tasks") or {})
    except (ValueError, AttributeError):
        cu = {}
    cards = parse_cards(ftxt or "")
    tabs = findings_from_tables(summary) + findings_from_tables(ftxt or "") + findings_from_tables(read(folder, "00-quick-scan.md") or "")
    byid = {f["id"]: f for f in cards}
    for t in tabs:
        if t["id"] in byid:
            c = byid[t["id"]]
            for k in ("area", "where", "effort"):
                if not c[k] and t[k]: c[k] = t[k]
            if c["sev"] == "Unrated" and t["sev"] != "Unrated": c["sev"] = t["sev"]
            if c["conf"] == "Unknown" and t["conf"] != "Unknown": c["conf"] = t["conf"]
        else:
            byid[t["id"]] = t
    findings = list(byid.values())
    order = {k: i for i, k in enumerate(SEVS + ["Unrated"])}
    findings.sort(key=lambda f: (order.get(f["sev"], 9), f["conf"] != "Confirmed", f["id"]))
    for f in findings:
        secs = split_sections(f["raw"]) if f["raw"] else []
        f["sections"] = [{"t": k, "h": md(v)} for k, v in secs]
        f["text"] = " ".join([f["id"], f["title"], f["area"], f["where"], f["raw"]]).lower()
        if not f["sections"]:
            f["sections"] = [{"t": "Details", "h": "<p class='muted'>No detail section found for this finding in 02-findings.md. "
                                                     "It was read from the summary table only.</p>"}]
    cov = parse_coverage(read(folder, "01-coverage.md") or "")
    docs = {}
    for key, fn in (("quick", "00-quick-scan.md"), ("summary", "03-summary.md"), ("map", "00-system-map.md"), ("notchecked", "04-not-checked.md"), ("tests", "05-test-plan.md")):
        t = read(folder, fn)
        docs[key] = md(t) if t else ""
    if not cov and read(folder, "01-coverage.md"):
        docs["coverage"] = md(read(folder, "01-coverage.md"))
    short = ""
    m = re.search(r"(?is)^#{1,3}\s+the short version\s*\n(.*?)(?=^#{1,3}\s|\Z)", summary, re.M)
    if m:
        short = md(m.group(1).strip())
    files, listed = [], []
    for root, dirs, fns in os.walk(folder):
        rel_root = os.path.relpath(root, folder)
        depth = 0 if rel_root == "." else rel_root.count(os.sep) + 1
        if depth >= 1:
            for fn in sorted(fns):
                listed.append(os.path.join(rel_root, fn))
            dirs[:] = []
            continue
        for fn in sorted(fns):
            if fn in KNOWN or fn in ("report.html",):
                continue
            if fn.lower().endswith(".md"):
                if len(files) < 25:
                    files.append({"n": fn, "h": md(read(folder, fn) or "")})
            else:
                listed.append(fn)
    mt = max([os.path.getmtime(os.path.join(folder, k)) for k in KNOWN if os.path.isfile(os.path.join(folder, k))] or [time.time()])
    if debug:
        print(f"  [{project_name(folder)}] cards={len(cards)} table_rows={len(tabs)} total={len(findings)} coverage_rows={len(cov)}")
    for f in findings:
        u = (cu.get(f["id"]) or {}).get("url", "") if isinstance(cu.get(f["id"]), dict) else ""
        if isinstance(u, str) and u.startswith("https://"):
            f["cu"] = u
    return {"name": project_name(folder), "date": time.strftime("%d %b %Y", time.localtime(mt)),
            "findings": findings,
            "coverage": cov, "docs": docs, "short": short, "files": files, "listed": listed[:80], "listed_more": max(0, len(listed) - 80)}


# ----------------------------------------------------------------- page
CSS = r"""
:root{--bg:#f6f7fb;--surf:#fff;--surf2:#f0f2f7;--fg:#1a2233;--mut:#667085;--bd:#e3e7ef;--ac:#3b5bdb;--acs:#e8edff;--sh:0 1px 2px rgba(16,24,40,.06),0 1px 3px rgba(16,24,40,.08);
--Critical:#d92d20;--High:#ea580c;--Medium:#ca8a04;--Low:#2f7de1;--Info:#6b7280;--Unrated:#8b5cf6;--ok:#16a34a}
html[data-theme=dark]{--bg:#0e1218;--surf:#161c25;--surf2:#1d2530;--fg:#e8ecf3;--mut:#93a0b5;--bd:#273140;--ac:#8aa2ff;--acs:#222d52;--sh:none;
--Critical:#ff6b60;--High:#ff9550;--Medium:#e8b339;--Low:#6aa8ff;--Info:#9aa3b2;--Unrated:#b79bff;--ok:#4ade80}
*{box-sizing:border-box}html,body{margin:0;height:100%}body{background:var(--bg);color:var(--fg);font:15px/1.6 Inter,system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
button{font:inherit;color:inherit;cursor:pointer}a{color:var(--ac)}:focus-visible{outline:2px solid var(--ac);outline-offset:2px;border-radius:6px}
.app{display:grid;grid-template-columns:232px 1fr;min-height:100vh}
.side{background:var(--surf);border-right:1px solid var(--bd);padding:18px 12px;position:sticky;top:0;height:100vh;display:flex;flex-direction:column;gap:4px}
.brand{padding:4px 10px 14px}.brand b{display:block;font-size:16px;line-height:1.3;word-break:break-word}.brand span{font-size:12px;color:var(--mut)}
.nav{display:flex;align-items:center;gap:10px;padding:9px 12px;border-radius:9px;border:0;background:none;text-align:left;color:var(--mut);width:100%}
.nav:hover{background:var(--surf2);color:var(--fg)}.nav.on{background:var(--acs);color:var(--ac);font-weight:600}
.nav .n{margin-left:auto;font-size:12px;background:var(--surf2);border-radius:999px;padding:1px 8px;color:var(--mut)}.nav.on .n{background:var(--surf);color:var(--ac)}
.sp{flex:1}.tool{display:flex;gap:6px;padding:6px 4px}.tool button,.btn{background:var(--surf);border:1px solid var(--bd);border-radius:8px;padding:7px 11px;font-size:13px}a.btn{text-decoration:none;color:inherit;display:inline-block}
.btn:hover,.tool button:hover{background:var(--surf2)}.btn.pri{background:var(--ac);color:#fff;border-color:var(--ac)}html[data-theme=dark] .btn.pri{color:#0e1218}
main{padding:28px 32px 70px;min-width:0}h1{font-size:24px;margin:0 0 4px}h2{font-size:18px;margin:26px 0 10px}.lede{color:var(--mut);margin:0 0 20px}
.tk-tools{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:14px 0}.tk-tools input[type=search]{flex:1;min-width:200px}
.tk-wrap{overflow-x:auto;border:1px solid var(--bd);border-radius:14px;background:var(--surf)}
table.tk{width:100%;border-collapse:collapse;font-size:13.5px;min-width:820px}table.tk th{position:sticky;top:0;background:var(--surf2);text-align:left;font-weight:600;padding:10px 12px;border-bottom:1px solid var(--bd);white-space:nowrap}
table.tk td{padding:10px 12px;border-bottom:1px solid var(--bd);vertical-align:top}table.tk tr:last-child td{border-bottom:0}table.tk tr.sel td{background:color-mix(in srgb,var(--ac) 9%,transparent)}
table.tk tr.dim td{opacity:.55}table.tk td.ck,table.tk th.ck{width:36px;text-align:center}table.tk input[type=checkbox]{width:17px;height:17px;cursor:pointer;accent-color:var(--ac)}
table.tk .mono{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12.5px;white-space:nowrap}table.tk a.t{color:inherit;text-decoration:none;font-weight:600}table.tk a.t:hover{text-decoration:underline}
.tk-bar{position:sticky;bottom:12px;margin-top:14px;display:flex;flex-wrap:wrap;gap:10px;align-items:center;background:var(--surf);border:1px solid var(--bd);border-radius:14px;padding:12px 16px;box-shadow:var(--sh)}
.tk-bar b{font-size:15px}#tkp{width:140px;background:var(--surf2);border:1px solid var(--bd);border-radius:8px;padding:7px 10px;font:inherit;font-size:13px;color:var(--tx,inherit)}#tkp:focus{outline:2px solid var(--ac);outline-offset:1px}.mb{position:fixed;inset:0;background:rgba(10,14,22,.55);display:flex;align-items:center;justify-content:center;padding:20px;z-index:50}
.md{background:var(--surf);border-radius:16px;max-width:680px;width:100%;max-height:90vh;overflow:auto;padding:24px 26px;box-shadow:0 20px 60px rgba(0,0,0,.35)}
.md pre{background:var(--surf2);border:1px solid var(--bd);border-radius:10px;padding:12px 14px;white-space:pre-wrap;word-break:break-word;font-size:13px;margin:10px 0}.md ol{padding-left:20px;line-height:1.7}
.card{background:var(--surf);border:1px solid var(--bd);border-radius:14px;padding:18px 20px;box-shadow:var(--sh)}
.grid{display:grid;gap:14px}.g4{grid-template-columns:repeat(auto-fit,minmax(150px,1fr))}.g2{grid-template-columns:repeat(auto-fit,minmax(320px,1fr))}
.stat{border-left:5px solid var(--bd);cursor:pointer;text-align:left;width:100%}.stat b{display:block;font-size:30px;line-height:1.1}.stat small{color:var(--mut)}
.stat.s-Critical{border-left-color:var(--Critical)}.stat.s-High{border-left-color:var(--High)}.stat.s-Medium{border-left-color:var(--Medium)}.stat.s-Low{border-left-color:var(--Low)}.stat.s-Info{border-left-color:var(--Info)}
.stat.s-Critical b{color:var(--Critical)}.stat.s-High b{color:var(--High)}.stat.s-Medium b{color:var(--Medium)}.stat.s-Low b{color:var(--Low)}.stat.s-Info b{color:var(--Info)}
.bar{display:flex;height:12px;border-radius:99px;overflow:hidden;background:var(--surf2)}.bar i{display:block;height:100%}
.pill{display:inline-block;border-radius:99px;padding:2px 10px;font-size:12px;font-weight:600;border:1px solid var(--bd);white-space:nowrap}
.pill.sev-Critical{background:var(--Critical);color:#fff;border-color:transparent}.pill.sev-High{background:var(--High);color:#fff;border-color:transparent}
.pill.sev-Medium{background:var(--Medium);color:#fff;border-color:transparent}.pill.sev-Low{background:var(--Low);color:#fff;border-color:transparent}
.pill.sev-Info{background:var(--Info);color:#fff;border-color:transparent}.pill.sev-Unrated{background:var(--Unrated);color:#fff;border-color:transparent}
html[data-theme=dark] .pill[class*=sev-]{color:#0e1218}
.pill.dash{border-style:dashed;color:var(--mut)}.pill.st-FAIL{color:var(--Critical)}.pill.st-POSSIBLE{color:var(--Medium)}.pill.st-PASS{color:var(--ok)}.pill.st-NA,.pill.st-CNC{color:var(--mut)}
.muted{color:var(--mut)}.legend{display:grid;gap:8px}.legend div{display:flex;gap:10px;align-items:center;font-size:14px}
.todo{display:flex;gap:12px;align-items:center;padding:11px 4px;border-top:1px solid var(--bd);cursor:pointer;background:none;border-left:0;border-right:0;border-bottom:0;width:100%;text-align:left}
.todo:first-child{border-top:0}.todo:hover{background:var(--surf2)}.todo .t{flex:1;min-width:0}.todo .id{font:12px ui-monospace,Menlo,monospace;color:var(--mut)}
.dot{width:10px;height:10px;border-radius:50%;flex:none}.hb{display:flex;align-items:center;gap:10px;margin:5px 0;font-size:14px}.hb span.l{width:150px;flex:none;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.hb .bar{flex:1;height:10px}.hb .v{width:28px;text-align:right;color:var(--mut)}
.donutw{display:flex;gap:18px;align-items:center;flex-wrap:wrap}.dl{display:grid;gap:4px;font-size:14px}.dl div{display:flex;gap:8px;align-items:center}
.prog{height:10px;border-radius:99px;background:var(--surf2);overflow:hidden}.prog i{display:block;height:100%;background:var(--ok);transition:width .3s}
/* findings */
.fx{display:grid;grid-template-columns:minmax(300px,390px) 1fr;gap:16px;align-items:start}
.fl{position:sticky;top:16px;max-height:calc(100vh - 32px);display:flex;flex-direction:column;padding:0;overflow:hidden}
.fh{padding:12px;border-bottom:1px solid var(--bd);display:grid;gap:8px}
input[type=search],select{background:var(--surf2);color:var(--fg);border:1px solid var(--bd);border-radius:9px;padding:8px 10px;font:inherit;width:100%}
.chips{display:flex;gap:6px;flex-wrap:wrap}.chip{border:1px solid var(--bd);background:var(--surf);border-radius:99px;padding:3px 11px;font-size:13px}
.chip.on{background:var(--ac);color:#fff;border-color:var(--ac)}html[data-theme=dark] .chip.on{color:#0e1218}.frow{display:flex;gap:8px}
.items{overflow:auto;flex:1}.gh{position:sticky;top:0;background:var(--surf2);padding:5px 14px;font-size:12px;font-weight:700;letter-spacing:.04em;text-transform:uppercase;color:var(--mut);display:flex;justify-content:space-between}
.it{display:flex;gap:10px;padding:10px 14px;border:0;border-bottom:1px solid var(--bd);background:none;text-align:left;width:100%;align-items:flex-start}
.it:hover{background:var(--surf2)}.it.on{background:var(--acs)}.it .dot{margin-top:7px}.it .tt{font-weight:600;line-height:1.35}.it .mm{font-size:12px;color:var(--mut);margin-top:2px}
.it.done .tt{text-decoration:line-through;color:var(--mut)}
.fd{padding:22px 24px}.fd h1{font-size:21px;line-height:1.3}.crumb{font:13px ui-monospace,Menlo,monospace;color:var(--mut);margin-bottom:6px}
.meta{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;margin:16px 0}.meta div{background:var(--surf2);border-radius:10px;padding:9px 12px}
.meta small{display:block;color:var(--mut);font-size:12px}.meta .w{grid-column:1/-1;font:13px ui-monospace,Menlo,monospace;word-break:break-all}
.sec{border:1px solid var(--bd);border-radius:12px;margin:12px 0;overflow:hidden}.sec>h3{margin:0;padding:9px 14px;font-size:13px;letter-spacing:.04em;text-transform:uppercase;background:var(--surf2);color:var(--mut)}
.sec>div{padding:4px 16px 10px}.sec.hl{border-color:var(--ac)}.sec.hl>h3{background:var(--acs);color:var(--ac)}.sec.fix>h3{background:rgba(22,163,74,.12);color:var(--ok)}
.sec ol{padding-left:22px}.sec li{margin:5px 0}.row{display:flex;gap:8px;flex-wrap:wrap;align-items:center}.hint{font-size:12px;color:var(--mut)}
code{background:var(--surf2);padding:1px 6px;border-radius:5px;font:13px ui-monospace,Menlo,Consolas,monospace}pre{background:var(--surf2);padding:12px;border-radius:10px;overflow:auto}pre code{background:none;padding:0}
.tw{overflow:auto;margin:10px 0}table{border-collapse:collapse;width:100%;font-size:14px}th,td{border-bottom:1px solid var(--bd);padding:8px 10px;text-align:left;vertical-align:top}th{color:var(--mut);font-size:12px;text-transform:uppercase;letter-spacing:.04em}
blockquote{border-left:4px solid var(--ac);margin:10px 0;padding:2px 14px;color:var(--mut)}.doc{max-width:900px}.doc h3{font-size:17px;margin-top:24px}.doc h4{font-size:15px}
details.gp{border:1px solid var(--bd);border-radius:12px;background:var(--surf);margin:10px 0}details.gp>summary{padding:11px 16px;cursor:pointer;font-weight:600;display:flex;gap:10px;align-items:center}
details.gp .tw{margin:0 12px 12px}.empty{padding:36px;text-align:center;color:var(--mut)}.tip{position:fixed;bottom:20px;left:50%;transform:translateX(-50%);background:var(--fg);color:var(--bg);padding:8px 16px;border-radius:99px;font-size:13px;opacity:0;transition:.2s;pointer-events:none}.tip.on{opacity:1}
.back{display:none}.pc{display:grid;gap:14px;grid-template-columns:repeat(auto-fill,minmax(300px,1fr))}.pc a.card{text-decoration:none;color:inherit}.pc a.card:hover{border-color:var(--ac)}
@media(max-width:980px){.app{grid-template-columns:1fr}.side{position:static;height:auto;flex-direction:row;flex-wrap:wrap;padding:10px}.brand{width:100%;padding:2px 8px}.sp{display:none}
 .nav{width:auto;padding:7px 10px}main{padding:18px 14px 60px}.fx{grid-template-columns:1fr}.fl{position:static;max-height:none}.items{max-height:60vh}
 .fx.det .fl{display:none}.fx:not(.det) .fd{display:none}.back{display:inline-block;margin-bottom:10px}}
@media print{.side,.fh,.back,.tool,.btn{display:none!important}.app{display:block}main{padding:0}.fx{display:block}.fl{display:none}.fx.det .fd,.fd{display:block!important}}
"""

JS = r"""
const D=JSON.parse(document.getElementById('data').textContent);
const SEVS=['Critical','High','Medium','Low','Info','Unrated'];
const MEAN={Critical:'Fix today',High:'Fix this week',Medium:'Fix this month',Low:'Fix when convenient',Info:'Good to know',Unrated:'Needs a severity'};
const WHAT={Critical:'Attackers or other customers can steal data or money now, with little effort.',High:'Serious harm is likely if someone tries.',Medium:'Harm needs extra conditions or access.',Low:'Small risk or a weak practice.',Info:'Not a flaw today, but worth knowing.',Unrated:'The audit did not give this a severity word.'};
const STAT=['Open','In progress','Fixed',"Won't fix"];const COVN={FAIL:'Failed',POSSIBLE:'Possible',PASS:'Passed',NA:'Not applicable',CNC:'Could not check'};
const COVC={FAIL:'var(--Critical)',POSSIBLE:'var(--Medium)',PASS:'var(--ok)',NA:'var(--Info)',CNC:'var(--Unrated)'};
const KEY='audit:'+D.name;let ST={};try{ST=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){}
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(ST))}catch(e){}};
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const esc=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const F=D.findings,by=Object.fromEntries(F.map(f=>[f.id,f]));
const cnt=k=>F.filter(f=>f.sev===k).length,stat=f=>ST[f.id]||'Open',isDone=f=>['Fixed',"Won't fix"].includes(stat(f));
const filt={sev:new Set(),conf:'',area:'',stat:'',q:''};let sel=null;
const areas=[...new Set(F.map(f=>f.area).filter(Boolean))].sort();
function tip(m){const t=$('#tip');t.textContent=m;t.classList.add('on');setTimeout(()=>t.classList.remove('on'),1400)}
function copy(txt,m){(navigator.clipboard?navigator.clipboard.writeText(txt):Promise.reject()).catch(()=>{const a=document.createElement('textarea');a.value=txt;document.body.appendChild(a);a.select();try{document.execCommand('copy')}catch(e){}a.remove()}).finally(()=>tip(m||'Copied'))}
const pill=(s)=>`<span class="pill sev-${s}">${s}</span>`;
function stacked(items){const t=items.reduce((a,b)=>a+b.v,0)||1;return `<div class="bar">${items.filter(i=>i.v).map(i=>`<i title="${esc(i.n)}: ${i.v}" style="width:${i.v/t*100}%;background:${i.c}"></i>`).join('')}</div>`}
function donut(parts){const t=parts.reduce((a,b)=>a+b.v,0);if(!t)return '<div class="muted">No data</div>';let off=0;const R=42,C=2*Math.PI*R;
 return `<svg width="120" height="120" viewBox="0 0 120 120" role="img"><circle cx="60" cy="60" r="${R}" fill="none" stroke="var(--surf2)" stroke-width="16"/>${parts.filter(p=>p.v).map(p=>{const l=p.v/t*C,s=`<circle cx="60" cy="60" r="${R}" fill="none" stroke="${p.c}" stroke-width="16" stroke-dasharray="${l} ${C-l}" stroke-dashoffset="${-off}" transform="rotate(-90 60 60)"/>`;off+=l;return s}).join('')}<text x="60" y="65" text-anchor="middle" font-size="20" font-weight="700" fill="var(--fg)">${t}</text></svg>`}
function nav(){const cv=D.coverage.length;const items=[['overview','Overview',''],['findings','Findings',F.length],['coverage','Coverage',cv||''],['quick','Quick scan',''],['summary','Summary',''],['map','System map',''],['notchecked','Not checked',''],['tests','Test plan',''],['tickets','Send to ClickUp',F.filter(f=>!f.cu&&!isDone(f)).length||''],['files','Other files',D.files.length||'']].filter(i=>i[0]==='overview'||i[0]==='findings'||(i[0]==='tickets'&&F.length)||(i[0]==='coverage'?(cv||D.docs.coverage):i[0]==='files'?(D.files.length||D.listed.length):D.docs[i[0]]));
 $('#nav').innerHTML=items.map(i=>`<button class="nav" data-v="${i[0]}" onclick="go('${i[0]}')">${i[1]}${i[2]!==''?`<span class="n">${i[2]}</span>`:''}</button>`).join('')}
function go(v,id){location.hash='/'+v+(id?'/'+id:'')}
function route(){const p=location.hash.replace(/^#\/?/,'').split('/');const v=p[0]||'overview';$$('.nav').forEach(b=>b.classList.toggle('on',b.dataset.v===v));window.scrollTo(0,0);
 const V={overview,findings,coverage,quick:()=>doc('Quick scan','quick'),summary:()=>doc('Summary','summary'),map:()=>doc('System map','map'),notchecked:()=>doc('What was not checked','notchecked'),tests:()=>doc('Tests to add','tests'),tickets,files};
 (V[v]||overview)(p[1])}
function overview(){const done=F.filter(isDone).length,open=F.length-done,crit=cnt('Critical'),hi=cnt('High');
 const head=crit+hi? `<b>${crit+hi} serious issue${crit+hi>1?'s':''}</b> (${crit} critical, ${hi} high) should be fixed first.`:(F.length?'No critical or high issues were reported.':'No findings were parsed from this folder.');
 const top=F.filter(f=>!isDone(f)).slice(0,6);
 $('#view').innerHTML=`<h1>${esc(D.name)}</h1><p class="lede">Audit report &middot; ${esc(D.date)} &middot; ${F.length} finding${F.length==1?'':'s'}</p>
 <div class="card" style="margin-bottom:14px"><div style="font-size:17px;margin-bottom:12px">${head}</div>${stacked(SEVS.map(s=>({n:s,v:cnt(s),c:`var(--${s})`})))}
 <div class="row" style="margin-top:14px;gap:14px"><div style="flex:1;min-width:200px"><div class="hint" style="margin-bottom:4px">Fix progress: ${done} of ${F.length} done</div><div class="prog"><i style="width:${F.length?done/F.length*100:0}%"></i></div></div><span class="hint">${open} still open</span></div></div>
 <div class="grid g4">${['Critical','High','Medium','Low','Info'].map(s=>`<button class="card stat s-${s}" onclick="filt.sev=new Set(['${s}']);go('findings')"><b>${cnt(s)}</b>${s}<br><small>${MEAN[s]}</small></button>`).join('')}</div>
 ${D.short?`<h2>The short version</h2><div class="card">${D.short}</div>`:''}
 <div class="grid g2" style="margin-top:14px"><div class="card"><h2 style="margin-top:0">Start with these</h2>${top.length?top.map(f=>`<button class="todo" onclick="go('findings','${f.id}')"><span class="dot" style="background:var(--${f.sev})"></span><span class="t"><span class="id">${esc(f.id)}</span><br>${esc(f.title)}</span>${pill(f.sev)}</button>`).join(''):'<div class="muted">Nothing open. Nice.</div>'}
 ${F.length>6?`<div style="margin-top:10px"><button class="btn" onclick="filt.sev=new Set();go('findings')">See all ${F.length} findings</button></div>`:''}</div>
 <div class="card"><h2 style="margin-top:0">What the severity words mean</h2><div class="legend">${['Critical','High','Medium','Low','Info'].map(s=>`<div>${pill(s)}<span><b>${MEAN[s]}.</b> <span class="muted">${WHAT[s]}</span></span></div>`).join('')}</div></div></div>
 <div class="grid g2" style="margin-top:14px">${areaCard()}${covCard()}</div>`}
function areaCard(){const a={};F.forEach(f=>{const k=f.area||'Unspecified';(a[k]=a[k]||{t:0});a[k].t++;a[k][f.sev]=(a[k][f.sev]||0)+1});const ks=Object.keys(a).sort((x,y)=>a[y].t-a[x].t),m=Math.max(1,...ks.map(k=>a[k].t));
 return `<div class="card"><h2 style="margin-top:0">Where the problems are</h2>${ks.map(k=>`<div class="hb"><span class="l" title="${esc(k)}">${esc(k)}</span><div style="width:${a[k].t/m*100}%;min-width:8%">${stacked(SEVS.map(s=>({n:s,v:a[k][s]||0,c:`var(--${s})`})))}</div><span class="v">${a[k].t}</span></div>`).join('')||'<div class="muted">No data</div>'}</div>`}
function covCard(){if(!D.coverage.length)return `<div class="card"><h2 style="margin-top:0">Coverage</h2><div class="muted">No coverage table found in 01-coverage.md.</div></div>`;
 const c={};D.coverage.forEach(i=>c[i.st]=(c[i.st]||0)+1);const parts=Object.keys(COVN).map(k=>({n:COVN[k],v:c[k]||0,c:COVC[k]}));
 return `<div class="card"><h2 style="margin-top:0">What was checked</h2><div class="donutw">${donut(parts)}<div class="dl">${parts.map(p=>`<div><span class="dot" style="background:${p.c}"></span>${p.n}: <b>${p.v}</b></div>`).join('')}</div></div><div style="margin-top:12px"><button class="btn" onclick="go('coverage')">Open the checklist</button></div></div>`}
function match(f){return(!filt.sev.size||filt.sev.has(f.sev))&&(!filt.conf||f.conf===filt.conf)&&(!filt.area||f.area===filt.area)&&(!filt.stat||(filt.stat==='Not done'?!isDone(f):stat(f)===filt.stat))&&(!filt.q||f.text.includes(filt.q.toLowerCase()))}
function findings(id){
 $('#view').innerHTML=`<div class="fx" id="fx"><div class="card fl"><div class="fh"><input id="q" type="search" placeholder="Search title, file, words   ( / )" value="${esc(filt.q)}" oninput="filt.q=this.value;list()">
 <div class="chips">${SEVS.filter(s=>cnt(s)).map(s=>`<button class="chip ${filt.sev.has(s)?'on':''}" data-s="${s}" onclick="tg('${s}')">${s} ${cnt(s)}</button>`).join('')}</div>
 <div class="frow"><select onchange="filt.conf=this.value;list()"><option value="">Any confidence</option>${[...new Set(F.map(f=>f.conf))].map(c=>`<option ${filt.conf===c?'selected':''}>${esc(c)}</option>`).join('')}</select>
 ${areas.length?`<select onchange="filt.area=this.value;list()"><option value="">All areas</option>${areas.map(a=>`<option ${filt.area===a?'selected':''}>${esc(a)}</option>`).join('')}</select>`:''}
 <select onchange="filt.stat=this.value;list()"><option value="">Any progress</option><option ${filt.stat==='Not done'?'selected':''}>Not done</option>${STAT.map(s=>`<option ${filt.stat===s?'selected':''}>${esc(s)}</option>`).join('')}</select></div>
 <div class="row"><span class="hint" id="cn"></span><span style="flex:1"></span><button class="btn" onclick="csv()">Export CSV</button><button class="btn" title="CSV for ClickUp: Import &gt; Spreadsheet. Uses the current filters and skips findings marked Fixed or Won't fix." onclick="cuCsv()">Download for ClickUp</button><button class="btn" onclick="clr()">Clear filters</button></div></div><div class="items" id="items"></div></div><div class="card fd" id="fd"></div></div>`;
 sel=id&&by[id]?id:(sel&&by[sel]?sel:null);list(true)}
function tg(s){filt.sev.has(s)?filt.sev.delete(s):filt.sev.add(s);$$('.chip').forEach(c=>c.classList.toggle('on',filt.sev.has(c.dataset.s)));list()}
function clr(){filt.sev=new Set();filt.conf=filt.area=filt.stat=filt.q='';findings(sel)}
function list(first){const L=F.filter(match);if(!sel||!L.find(f=>f.id===sel))sel=L[0]?L[0].id:null;let h='',last='';
 L.forEach(f=>{if(f.sev!==last){last=f.sev;h+=`<div class="gh"><span>${f.sev}</span><span>${MEAN[f.sev]}</span></div>`}
 h+=`<button class="it ${f.id===sel?'on':''} ${isDone(f)?'done':''}" data-id="${f.id}" onclick="pick('${f.id}')"><span class="dot" style="background:var(--${f.sev})"></span><span><div class="tt">${esc(f.title)}</div><div class="mm">${esc(f.id)}${f.conf==='Possible'?' &middot; Possible':''}${f.area?' &middot; '+esc(f.area):''}${stat(f)!=='Open'?' &middot; '+esc(stat(f)):''}</div></span></button>`});
 $('#items').innerHTML=h||'<div class="empty">No findings match these filters.</div>';$('#cn').textContent=L.length+' of '+F.length+' shown';detail();
 if(first&&sel){const e=$(`.it[data-id="${sel}"]`);e&&e.scrollIntoView({block:'nearest'})}}
function pick(id){sel=id;history.replaceState(null,'','#/findings/'+id);$$('.it').forEach(b=>b.classList.toggle('on',b.dataset.id===id));detail();$('#fx').classList.add('det');window.scrollTo(0,0)}
function ticket(f){return `## [${f.id}] ${f.title}\n\n**Severity:** ${f.sev} (${MEAN[f.sev]})  \n**Confidence:** ${f.conf}  \n${f.area?`**Area:** ${f.area}  \n`:''}${f.where?`**Where:** \`${f.where}\`  \n`:''}${f.effort?`**Effort:** ${f.effort}  \n`:''}\n${f.raw||''}\n`}
function detail(){const f=by[sel],d=$('#fd');if(!f){d.innerHTML='<div class="empty">Select a finding on the left.</div>';return}
 const L=F.filter(match),i=L.findIndex(x=>x.id===f.id),rel=(f.related||'').match(/[A-Z][A-Z0-9]{0,9}(?:-[A-Z0-9]{1,9})*-\d{1,4}/g)||[];
 d.innerHTML=`<button class="btn back" onclick="$('#fx').classList.remove('det')">&larr; All findings</button><div class="crumb">${esc(f.id)}</div><h1>${esc(f.title)}</h1>
 <div class="row">${pill(f.sev)}<b>${MEAN[f.sev]}</b><span class="muted">&middot; ${WHAT[f.sev]}</span></div>
 <div class="meta"><div><small>Confidence</small>${f.conf==='Possible'?'Possible &mdash; needs a check':esc(f.conf)}</div>${f.area?`<div><small>Area</small>${esc(f.area)}</div>`:''}${f.effort?`<div><small>Fix effort</small>${esc(f.effort)}</div>`:''}
 <div><small>Your progress</small><select onchange="setSt('${f.id}',this.value)">${STAT.map(s=>`<option ${stat(f)===s?'selected':''}>${esc(s)}</option>`).join('')}</select></div>
 ${f.where?`<div class="w"><small>Where</small>${esc(f.where)} <button class="btn" data-w="${esc(f.where)}" onclick="copy(this.dataset.w,'Location copied')">Copy</button></div>`:''}</div>
 ${f.conf==='Possible'?`<div class="card" style="background:var(--surf2);box-shadow:none;margin-bottom:12px">This one is <b>Possible</b>, not confirmed. Something could not be ruled out yet &mdash; read the evidence section for what still needs checking.</div>`:''}
 ${f.sections.map(s=>{const c=s.t==='What is wrong'?'hl':s.t==='How to fix it'?'fix':'';return `<div class="sec ${c}"><h3>${esc(s.t)}</h3><div>${s.h}</div></div>`}).join('')}
 ${rel.filter(r=>by[r]&&r!==f.id).length?`<div class="row"><span class="hint">Related:</span>${rel.filter(r=>by[r]&&r!==f.id).map(r=>`<button class="chip" onclick="pick('${r}')">${r}</button>`).join('')}</div>`:''}
 <div class="row" style="margin-top:16px"><button class="btn pri" onclick="copy(ticket(by['${f.id}']),'Ticket text copied')">Copy as ticket</button>${f.cu?`<a class="btn" href="${esc(f.cu)}" target="_blank" rel="noopener noreferrer">Open in ClickUp</a>`:''}<button class="btn" onclick="copy(location.href.split('#')[0]+'#/findings/${f.id}','Link copied')">Copy link</button>
 <span style="flex:1"></span><button class="btn" ${i<=0?'disabled':''} onclick="pick('${(L[i-1]||{}).id}')">&larr; Prev</button><button class="btn" ${i>=L.length-1?'disabled':''} onclick="pick('${(L[i+1]||{}).id}')">Next &rarr;</button></div>`}
function setSt(id,v){ST[id]=v;save();list();nav();}
const TKK='ig-tk-'+D.name;let TK=new Set();try{TK=new Set(JSON.parse(localStorage.getItem(TKK)||'[]').filter(i=>by[i]))}catch(e){}
let TKP='';try{TKP=localStorage.getItem('ig-tk-prefix')||''}catch(e){}
const tkPrefix=()=>(TKP.replace(/[\[\]]/g,'').replace(/[^A-Za-z0-9 ._-]/g,'').trim().slice(0,30))||'INTERNAL';
const tkSave=()=>{try{localStorage.setItem(TKK,JSON.stringify([...TK]))}catch(e){}};let tkq='',tkHide=true;
function tkList(){return F.filter(f=>(!tkHide||(!f.cu&&!isDone(f)))&&(!tkq||f.text.includes(tkq.toLowerCase())))}
function tickets(){const v=$('#view');
 v.innerHTML=`<h1>Send to ClickUp</h1><p class="muted" style="max-width:760px">Tick the findings you want as ClickUp tasks, then click <b>Create tickets</b>. Each finding becomes one task named <b>[prefix] [ID] title</b> (prefix INTERNAL unless you type another below), with its full write-up, a priority from its severity (Critical → Urgent, High → High, Medium → Normal, Low/Info → Low) and tags.</p>
 <div class="tk-tools"><input type="search" id="tkq" placeholder="Search findings" value="${esc(tkq)}"><button class="btn" onclick="tkPick('ch')">Select Critical + High</button><button class="btn" onclick="tkPick('all')">Select all shown</button><button class="btn" onclick="tkPick('none')">Clear selection</button>
 <label class="hint" style="display:flex;gap:6px;align-items:center"><input type="checkbox" id="tkh" ${tkHide?'checked':''}> Hide fixed and already sent</label></div>
 <p class="hint" id="tkpv" style="margin:0 0 10px"></p><div class="tk-wrap"><table class="tk"><thead><tr><th class="ck"><input type="checkbox" id="tka" title="Select all shown" aria-label="Select all shown"></th><th>ID</th><th>Severity</th><th>Finding</th><th>Area</th><th>Where</th><th>Progress</th><th>ClickUp</th></tr></thead><tbody id="tkb"></tbody></table></div>
 <div class="tk-bar"><b id="tkn"></b><span class="hint" id="tkx"></span><span style="flex:1"></span>
 <label class="hint" style="display:flex;gap:6px;align-items:center" title="Every task name starts with this, in square brackets, so these tasks are easy to find and filter in ClickUp.">Ticket prefix <input id="tkp" value="${esc(TKP)}" placeholder="INTERNAL" maxlength="30" aria-describedby="tkpv"></label><button class="btn" onclick="tkCsv()">Download CSV of selected</button><button class="btn pri" id="tkgo" onclick="tkGo()">Create tickets</button></div>`;
 $('#tkq').oninput=e=>{tkq=e.target.value;tkRows()};$('#tkp').oninput=e=>{TKP=e.target.value;try{localStorage.setItem('ig-tk-prefix',TKP)}catch(x){}tkCount()};$('#tkh').onchange=e=>{tkHide=e.target.checked;tkRows()};
 $('#tka').onchange=e=>{tkList().forEach(f=>e.target.checked?TK.add(f.id):TK.delete(f.id));tkSave();tkRows()};tkRows()}
function tkRows(){const L=tkList();$('#tkb').innerHTML=L.length?L.map(f=>`<tr class="${TK.has(f.id)?'sel':''} ${f.cu||isDone(f)?'dim':''}">
 <td class="ck"><input type="checkbox" data-id="${esc(f.id)}" ${TK.has(f.id)?'checked':''} aria-label="Select ${esc(f.id)}"></td><td class="mono">${esc(f.id)}</td><td>${pill(f.sev)}</td>
 <td><a class="t" href="#/findings/${encodeURIComponent(f.id)}">${esc(f.title)}</a>${f.conf&&f.conf!=='Confirmed'?`<div class="hint">${esc(f.conf)}</div>`:''}</td><td>${esc(f.area||'')}</td><td class="mono">${esc(f.where||'')}</td><td>${esc(stat(f))}</td>
 <td>${f.cu?`<a href="${esc(f.cu)}" target="_blank" rel="noopener noreferrer">Open task</a>`:'<span class="hint">Not sent</span>'}</td></tr>`).join(''):`<tr><td colspan="8" class="muted" style="padding:24px;text-align:center">No findings to show. ${tkHide?'Untick "Hide fixed and already sent" to see all.':''}</td></tr>`;
 $$('#tkb input[type=checkbox]').forEach(c=>c.onchange=()=>{c.checked?TK.add(c.dataset.id):TK.delete(c.dataset.id);tkSave();c.closest('tr').classList.toggle('sel',c.checked);tkCount()});tkCount()}
function tkCount(){const n=TK.size,L=tkList(),a=$('#tka');const ex=tkSel()[0]||L[0]||F[0];$('#tkpv').innerHTML=ex?`Tasks will be named like: <b>${esc('['+tkPrefix()+'] ['+ex.id+'] '+ex.title)}</b>`:'';$('#tkn').textContent=n+' selected';const c={};[...TK].forEach(i=>{const s=by[i].sev;c[s]=(c[s]||0)+1});
 $('#tkx').textContent=n?Object.entries(c).map(([s,k])=>k+' '+s).join(' · '):'Select at least one finding';$('#tkgo').disabled=!n;$('#tkgo').textContent=n?`Create ${n} ticket${n>1?'s':''} in ClickUp`:'Create tickets';
 if(a){const s=L.filter(f=>TK.has(f.id)).length;a.checked=L.length>0&&s===L.length;a.indeterminate=s>0&&s<L.length}}
function tkPick(m){if(m==='none')TK.clear();else tkList().filter(f=>m==='all'||f.sev==='Critical'||f.sev==='High').forEach(f=>TK.add(f.id));tkSave();tkRows()}
function tkSel(){return F.filter(f=>TK.has(f.id))}
function tkCsv(){const L=tkSel();if(!L.length){tip('Select at least one finding');return}cuCsv(L)}
function tkGo(){const L=tkSel();if(!L.length)return;const cmd='/inspector-g:clickup ['+tkPrefix()+'] '+L.map(f=>f.id).join(', ');const again=L.filter(f=>f.cu).length;
 const m=document.createElement('div');m.className='mb';m.setAttribute('role','dialog');m.setAttribute('aria-modal','true');m.setAttribute('aria-label','Create tickets in ClickUp');
 m.innerHTML=`<div class="md"><h2 style="margin-top:0">Create ${L.length} ticket${L.length>1?'s':''} in ClickUp</h2>
 <p>Tasks will be named <b>${esc('['+tkPrefix()+']')} [ID] title</b>. One last step happens in Claude Code, which signs in to ClickUp securely. This page never holds your ClickUp login.</p>
 <ol><li>Copy this command:</li></ol><pre id="tkcmd">${esc(cmd)}</pre><button class="btn pri" id="tkcp">Copy command</button>
 <ol start="2"><li>In Claude Code (terminal or VS Code), with this project open, paste it and press Enter.</li><li>Claude asks which ClickUp list to use and shows the tasks. Nothing is created until you say yes.</li><li>When it is done, refresh this page to see an <b>Open task</b> link for each finding.</li></ol>
 ${again?`<p class="hint">${again} selected finding${again>1?'s are':' is'} already in ClickUp. Those tasks will be updated, not duplicated.</p>`:''}
 <p class="hint">First time? Connect ClickUp to Claude once. See "Send findings to ClickUp" in the kit's beginner guide. No Claude Code at hand? Use <b>Download CSV of selected</b> and ClickUp's Import &gt; Spreadsheet.</p>
 <div class="row" style="margin-top:14px;justify-content:flex-end"><button class="btn" id="tkclose">Close</button></div></div>`;
 document.body.appendChild(m);const close=()=>{m.remove();document.removeEventListener('keydown',kd);$('#tkgo')&&$('#tkgo').focus()};const kd=e=>{if(e.key==='Escape')close()};
 document.addEventListener('keydown',kd);m.onclick=e=>{if(e.target===m)close()};$('#tkclose').onclick=close;$('#tkcp').onclick=()=>copy(cmd,'Command copied. Paste it in Claude Code');$('#tkcp').focus()}
function cuText(s){return String(s||'').split('\n').filter(l=>!/^\s*\|?\s*:?-{3,}/.test(l)&&!/^\s*\|\s*\|\s*\|\s*$/.test(l)).map(l=>l.replace(/^\s*\|\s*\*\*([^*|]+)\*\*\s*\|\s*(.*?)\s*\|\s*$/,'$1: $2').replace(/\*\*/g,'').replace(/`/g,'').replace(/^#{1,6}\s*/,'')).join('\n').replace(/\n{3,}/g,'\n\n').trim()}
function cuCsv(list){const P={Critical:1,High:2,Medium:3,Low:4,Info:4,Unrated:3};const slug=s=>String(s||'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
 const L=list||F.filter(match).filter(f=>!isDone(f));if(!L.length){tip('Nothing to export with these filters');return}
 const px=tkPrefix();const r=[['Task Name','Description','Priority','Tags','Finding ID','Severity','Where']].concat(L.map(f=>['['+px+'] ['+f.id+'] '+f.title,
  cuText(`Severity: ${f.sev} (${MEAN[f.sev]||''})\nConfidence: ${f.conf||''}\n${f.area?'Area: '+f.area+'\n':''}${f.where?'Where: '+f.where+'\n':''}${f.effort?'Fix effort: '+f.effort+'\n':''}\n${f.raw||''}\n\nFrom the Inspector G audit of ${D.name} (${D.date}).`),
  P[f.sev]||3,['inspector-g',slug(px),slug(D.name),slug(f.sev),slug((f.area||'').split(':')[0])].filter(Boolean).join(','),f.id,f.sev,f.where||'']));
 const t='\ufeff'+r.map(x=>x.map(c=>'"'+String(c??'').replace(/"/g,'""')+'"').join(',')).join('\r\n');const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([t],{type:'text/csv'}));a.download=D.name+'-clickup-import.csv';a.click();
 tip(L.length+' tasks saved. In ClickUp: Import > Spreadsheet')}
function csv(){const r=[['ID','Severity','Confidence','Area','Title','Where','Effort','Progress']].concat(F.filter(match).map(f=>[f.id,f.sev,f.conf,f.area,f.title,f.where,f.effort,stat(f)]));
 const t=r.map(x=>x.map(c=>'"'+String(c||'').replace(/"/g,'""')+'"').join(',')).join('\n');const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([t],{type:'text/csv'}));a.download=D.name+'-findings.csv';a.click()}
let cf='';
function coverage(){if(!D.coverage.length){return doc('Coverage','coverage')}
 const c={};D.coverage.forEach(i=>c[i.st]=(c[i.st]||0)+1);
 $('#view').innerHTML=`<h1>Coverage</h1><p class="lede">Every checklist item and what happened to it. Nothing is hidden: items that could not be checked are listed too.</p>
 <div class="grid g4" style="margin-bottom:14px">${Object.keys(COVN).map(k=>`<button class="card stat" style="border-left-color:${COVC[k]}" onclick="cf=cf==='${k}'?'':'${k}';covl()"><b style="color:${COVC[k]}">${c[k]||0}</b>${COVN[k]}</button>`).join('')}</div>
 <div class="row" style="margin-bottom:10px"><input id="cq" type="search" style="max-width:360px" placeholder="Search checklist..." oninput="covl()"><span class="hint" id="cc"></span></div><div id="cov"></div>`;covl()}
function covl(){const q=($('#cq')||{value:''}).value.toLowerCase();const L=D.coverage.filter(i=>(!cf||i.st===cf)&&(!q||(i.id+i.item+i.note).toLowerCase().includes(q)));const g={};L.forEach(i=>(g[i.grp]=g[i.grp]||[]).push(i));
 $('#cc').textContent=L.length+' items'+(cf?' · '+COVN[cf]:'');
 $('#cov').innerHTML=Object.keys(g).map(k=>{const bad=g[k].filter(i=>i.st==='FAIL').length;return `<details class="gp" ${(cf||q||bad)?'open':''}><summary>${esc(k)} <span class="muted" style="font-weight:400">${g[k].length} items</span>${bad?`<span class="pill st-FAIL">${bad} failed</span>`:''}</summary>
 <div class="tw"><table><thead><tr><th>ID</th><th>Item</th><th>Status</th><th>Finding or reason</th></tr></thead><tbody>${g[k].map(i=>`<tr><td><code>${esc(i.id)}</code></td><td>${esc(i.item)}</td><td><span class="pill st-${i.st}">${COVN[i.st]}</span></td><td>${/^[A-Z][A-Z0-9]{0,9}(?:-[A-Z0-9]{1,9})*-\d+/.test(i.note)&&by[i.note.match(/^[A-Z][A-Z0-9]{0,9}(?:-[A-Z0-9]{1,9})*-\d+/)[0]]?`<a href="#/findings/${i.note.match(/^[A-Z][A-Z0-9]{0,9}(?:-[A-Z0-9]{1,9})*-\d+/)[0]}">${esc(i.note)}</a>`:esc(i.note)}</td></tr>`).join('')}</tbody></table></div></details>`}).join('')||'<div class="empty">Nothing matches.</div>'}
function doc(t,k){$('#view').innerHTML=`<h1>${t}</h1><div class="doc">${D.docs[k]||'<p class="muted">This file was not found in the audit folder.</p>'}</div>`}
function files(){$('#view').innerHTML=`<h1>Other files</h1><p class="lede">Extra notes from the audit folder. Evidence files are listed by name only to keep this page fast.</p>
 ${D.files.map(f=>`<details class="gp"><summary>${esc(f.n)}</summary><div class="doc" style="padding:0 18px 14px">${f.h}</div></details>`).join('')}
 ${D.listed.length?`<h2>Evidence and other files (${D.listed.length+D.listed_more})</h2><div class="card"><ul style="columns:2;margin:0">${D.listed.map(n=>`<li><code>${esc(n)}</code></li>`).join('')}</ul>${D.listed_more?`<p class="muted">&hellip; and ${D.listed_more} more.</p>`:''}</div>`:''}`}
document.addEventListener('keydown',e=>{if(/INPUT|SELECT|TEXTAREA/.test(e.target.tagName)){if(e.key==='Escape')e.target.blur();return}
 if(e.key==='/'&&$('#q')){e.preventDefault();$('#q').focus()}if(!$('#fx'))return;const L=F.filter(match),i=L.findIndex(f=>f.id===sel);
 if(e.key==='j'&&L[i+1])pick(L[i+1].id);if(e.key==='k'&&L[i-1])pick(L[i-1].id)});
function theme(t){document.documentElement.dataset.theme=t;try{localStorage.setItem('audit-theme',t)}catch(e){}}
(function(){let t;try{t=localStorage.getItem('audit-theme')}catch(e){}theme(t||(matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light'))})();
$('#pn').textContent=D.name;$('#pd').textContent=D.date;nav();window.addEventListener('hashchange',route);route();
"""

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Audit report - __TITLE__</title><style>__CSS__</style></head><body>
<div class="app"><aside class="side"><div class="brand"><b id="pn"></b><span id="pd"></span></div><div id="nav" style="display:contents"></div><div class="sp"></div>
<div class="tool"><button onclick="theme(document.documentElement.dataset.theme==='dark'?'light':'dark')" title="Light or dark">Theme</button><button onclick="window.print()">Print</button></div></aside>
<main id="view"></main></div><div class="tip" id="tip"></div>
<script id="data" type="application/json">__DATA__</script><script>__JS__</script></body></html>"""


def dump(o):
    return json.dumps(o, ensure_ascii=False).replace("</", "<\\/")


def write_report(folder, data):
    out = os.path.join(folder, "report.html")
    page = PAGE.replace("__TITLE__", html.escape(data["name"])).replace("__CSS__", CSS).replace("__DATA__", dump(data)).replace("__JS__", JS)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(page)
    return out


def write_index(root, rows):
    rows_s = sorted(rows, key=lambda r: (-sum(1 for f in r["data"]["findings"] if f["sev"] == "Critical"), -len(r["data"]["findings"])))
    cards = []
    for r in rows_s:
        c = {s: sum(1 for f in r["data"]["findings"] if f["sev"] == s) for s in SEVS}
        tot = sum(c.values())
        bar = "".join(f'<i style="width:{c[s]/max(tot,1)*100}%;background:var(--{s})"></i>' for s in SEVS if c[s])
        chips = " ".join(f'<span class="pill sev-{s}">{c[s]} {s}</span>' for s in SEVS if c[s]) or '<span class="muted">No findings</span>'
        cards.append(f'<a class="card" href="{html.escape(r["href"])}"><h2 style="margin:0 0 4px">{html.escape(r["data"]["name"])}</h2>'
                     f'<div class="hint" style="margin-bottom:12px">{tot} findings &middot; {html.escape(r["data"]["date"])}</div><div class="bar">{bar}</div>'
                     f'<div style="margin-top:12px;display:flex;gap:6px;flex-wrap:wrap">{chips}</div></a>')
    page = ("<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>Audit index</title><style>{CSS}body{{padding:28px 32px}}</style></head><body>"
            f"<h1>Audit index</h1><p class='lede'>{len(rows)} projects. Most urgent first. Click a project to open its report.</p>"
            f"<div class='pc'>{''.join(cards)}</div><script>(function(){{var t;try{{t=localStorage.getItem('audit-theme')}}catch(e){{}}"
            "document.documentElement.dataset.theme=t||(matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light')})()</script></body></html>")
    out = os.path.join(root, "audit-index.html")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(page)
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    debug = "--debug" in sys.argv
    path = args[0] if args else ("audit-output" if os.path.isdir("audit-output") else ".")
    if not os.path.isdir(path):
        print(f"Folder not found: {path}\nRun this from a project root, or pass the folder path.")
        sys.exit(1)
    dirs = discover(path)
    if not dirs:
        print(f"No audit files found under {os.path.abspath(path)}.\n"
              f"Looked for: {', '.join(KNOWN)}.\nPass the audit-output folder (or a folder that contains one).")
        sys.exit(1)
    rows = []
    for d in dirs:
        data = load_project(d, debug)
        out = write_report(d, data)
        n = len(data["findings"])
        print(f"{data['name']}: {n} findings -> {out}")
        if n == 0:
            print("   (0 findings parsed. Run with --debug, or send the first 40 lines of 02-findings.md so the parser can be adapted.)")
        rows.append({"data": data, "out": out, "href": os.path.relpath(out, os.path.abspath(path))})
    target = rows[0]["out"]
    if len(rows) > 1:
        target = write_index(os.path.abspath(path), rows)
        print(f"\nIndex of {len(rows)} projects -> {target}")
    if "--open" in sys.argv:
        webbrowser.open("file://" + target)


if __name__ == "__main__":
    main()

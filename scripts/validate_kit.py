#!/usr/bin/env python3
"""
validate_kit.py - structural checks for the Inspector G Audit Kit. Run by CI on every pull request.

Checks:
  - Every skills/<name>/SKILL.md has frontmatter with name == folder name and a description <= 1024 chars.
  - Skill names are kebab-case, <= 64 chars, and do not contain "claude" or "anthropic".
  - Every skill the lead skill's area table names exists, and every audit skill is in that table.
  - Checklist item IDs are well formed and unique across ALL checklists.
  - Files a SKILL.md points to (references/..., scripts/..., assets/...) exist.
  - Plugin and marketplace manifests are valid JSON and their names agree.
  - All Python scripts compile.
Exit code 1 on any error.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = os.path.join(ROOT, "skills")
ID_LINE = re.compile(r"^- ([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-[A-Z]?\d{2}[a-z]?)\s")
SUPPORT = {"saas-audit-lead", "audit-recon", "finding-verifier", "audit-report", "audit-retro"}
errors, warnings = [], []


def err(m):
    errors.append(m)


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip()
    return fm


def main():
    moved, active = [], {}
    skills = sorted(d for d in os.listdir(SK) if os.path.isdir(os.path.join(SK, d)))
    ids = {}
    for s in skills:
        p = os.path.join(SK, s, "SKILL.md")
        if not os.path.isfile(p):
            err(f"{s}: missing SKILL.md")
            continue
        text = open(p, encoding="utf-8").read()
        fm = frontmatter(text)
        if not fm:
            err(f"{s}: SKILL.md has no frontmatter")
            continue
        if fm.get("name") != s:
            err(f"{s}: frontmatter name '{fm.get('name')}' does not match folder")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", s) or len(s) > 64:
            err(f"{s}: name must be kebab-case and <= 64 chars")
        if re.search(r"claude|anthropic", s):
            err(f"{s}: name must not contain 'claude' or 'anthropic'")
        if fm.get("user-invocable") != "false":
            err(f"{s}: add 'user-invocable: false' so the / menu shows only the short commands")
        d = fm.get("description", "")
        if not d:
            err(f"{s}: empty description")
        if len(d) > 1024:
            err(f"{s}: description is {len(d)} chars (max 1024)")
        if "<" in d or ">" in d:
            err(f"{s}: description must not contain angle brackets")
        for ref in re.findall(r"`((?:references|scripts|assets)/[^`\s]+)`", text):
            if not any(os.path.exists(os.path.join(SK, o, ref)) for o in [s] + skills):
                err(f"{s}: SKILL.md mentions {ref} but it does not exist")
        lines = len(text.splitlines())
        if lines > 500:
            warnings.append(f"{s}: SKILL.md is {lines} lines (keep under 500; move detail to references/)")
        refdir = os.path.join(SK, s, "references")
        cks = sorted(os.path.join(refdir, f) for f in os.listdir(refdir) if f.startswith("checklist") and f.endswith(".md")) if os.path.isdir(refdir) else []
        if s not in SUPPORT and not cks:
            err(f"{s}: audit skill has no references/checklist*.md")
        n = 0
        for ck in cks:
            for i, line in enumerate(open(ck, encoding="utf-8"), 1):
                fn = os.path.basename(ck)
                if line.startswith("- ") and re.match(r"- [A-Z]", line) and not ID_LINE.match(line):
                    if re.match(r"- [A-Z][A-Z0-9-]+\d", line):
                        err(f"{s}/{fn}:{i}: malformed item ID: {line.strip()[:60]}")
                    continue
                m = ID_LINE.match(line)
                if m:
                    cid = m.group(1)
                    if cid in ids:
                        err(f"duplicate checklist ID {cid} in {s} and {ids[cid]}")
                    ids[cid] = s
                    mv = re.match(r"\(moved to ([a-z0-9-]+)(.*)\)", line[m.end():].strip())
                    if mv:
                        moved.append((s, fn, i, cid, mv.group(1), re.findall(r"[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-[A-Z]?\d{2}", mv.group(2))))
                    else:
                        n += 1
        if cks and n == 0:
            err(f"{s}: checklists have no active items")
        active[s] = n

    for s, fn, i, cid, target, tids in moved:
        if target not in skills:
            err(f"{s}/{fn}:{i}: {cid} moved to unknown skill '{target}'")
        for x in tids:
            if ids.get(x) != target:
                err(f"{s}/{fn}:{i}: {cid} points to {x}, which is not an item of {target}")

    cmd_dir = os.path.join(ROOT, "commands")
    ncmd = 0
    for f in sorted(os.listdir(cmd_dir)) if os.path.isdir(cmd_dir) else []:
        if f.endswith(".md"):
            ncmd += 1
            fm = frontmatter(open(os.path.join(cmd_dir, f), encoding="utf-8").read())
            if not fm or not fm.get("description"):
                err(f"commands/{f}: missing description frontmatter")

    lead = open(os.path.join(SK, "saas-audit-lead", "SKILL.md"), encoding="utf-8").read()
    table = set(re.findall(r"^\| [^|]+ \| `([a-z0-9-]+)` \|", lead, re.M))
    for t in table:
        if t not in skills:
            err(f"lead skill table names '{t}' but no such skill folder")
    for s in skills:
        if s not in SUPPORT and s not in table:
            err(f"audit skill '{s}' is not in the lead skill's area table")
    for s in SUPPORT:
        if s not in skills:
            err(f"support skill '{s}' missing")

    try:
        pj = json.load(open(os.path.join(ROOT, ".claude-plugin", "plugin.json"), encoding="utf-8"))
        mj = json.load(open(os.path.join(ROOT, ".claude-plugin", "marketplace.json"), encoding="utf-8"))
        names = [p["name"] for p in mj.get("plugins", [])]
        if pj.get("name") not in names:
            err(f"plugin.json name '{pj.get('name')}' not listed in marketplace.json plugins {names}")
        for k in ("name", "owner", "plugins"):
            if k not in mj:
                err(f"marketplace.json missing '{k}'")
    except (OSError, ValueError, KeyError) as e:
        err(f"manifest problem: {e}")

    for d, _, fs in os.walk(ROOT):
        if "/.git" in d or "/tests/fixtures" in d.replace("\\", "/"):
            continue
        for f in fs:
            if f.endswith(".py"):
                fp = os.path.join(d, f)
                try:
                    compile(open(fp, encoding="utf-8").read(), fp, "exec")
                except SyntaxError as e:
                    err(f"python syntax error in {os.path.relpath(fp, ROOT)}:{e.lineno}: {e.msg}")

    for w in warnings:
        print("WARN ", w)
    for e in errors:
        print("ERROR", e)
    total = sum(active.values())
    print(f"{len(skills)} skills, {total} active checklist items ({len(moved)} moved pointers), {ncmd} commands, {len(errors)} errors, {len(warnings)} warnings")
    if "--counts" in sys.argv:
        for s in sorted(active):
            print(f"  {s}: {active[s]}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

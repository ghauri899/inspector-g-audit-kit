#!/usr/bin/env python3
"""List candidate HTTP routes / entry points in a project (heuristic, read-only).

Usage: python3 find_routes.py <project-path> [--md]

It greps common frameworks (Express/Nest/Fastify, Flask/FastAPI/Django, Rails,
Laravel, Spring, ASP.NET, Go) for route definitions and prints file:line plus
the matched text. It also flags whether auth-like words appear on the route
itself (same line, stacked decorators, split-line arguments) so a human can see
which routes appear unguarded. Router-level or file-level middleware is NOT
seen, so NO-AUTH-WORD-NEARBY means "check this one", not "vulnerable", and
"maybe" means "still verify". It WILL miss some routes and show some false
ones: always finish the inventory by reading the code.
"""
import os
import re
import sys

SKIP_DIRS = {".git", "node_modules", "vendor", "dist", "build", ".venv", "venv",
             "__pycache__", ".next", "target", "bin", "obj", "audit-output"}
EXTS = {".js", ".jsx", ".ts", ".tsx", ".py", ".rb", ".php", ".java", ".kt",
        ".cs", ".go", ".rs", ".ex", ".exs"}

PATTERNS = [
    ("express/fastify", re.compile(r"(?<![@\w.])(?:app|router|server|fastify)\.(get|post|put|patch|delete|all|use)\s*\(\s*['\"`]([^'\"`]+)")),
    ("nest", re.compile(r"@(Get|Post|Put|Patch|Delete|All)\s*\(\s*(?:['\"`]([^'\"`]*)['\"`])?")),
    ("flask", re.compile(r"@\w+\.route\s*\(\s*['\"]([^'\"]+)['\"]")),
    ("fastapi", re.compile(r"@\w+\.(get|post|put|patch|delete)\s*\(\s*['\"]([^'\"]+)['\"]")),
    ("django", re.compile(r"\b(?:path|re_path|url)\s*\(\s*r?['\"]([^'\"]*)['\"]")),
    ("rails", re.compile(r"^\s*(get|post|put|patch|delete|resources|resource|match)\s+['\":]([^\s,]+)")),
    ("laravel", re.compile(r"Route::(get|post|put|patch|delete|any|resource|apiResource)\s*\(\s*['\"]([^'\"]+)")),
    ("spring", re.compile(r"@(Get|Post|Put|Patch|Delete|Request)Mapping\s*(?:\(\s*(?:value\s*=\s*)?['\"]?([^'\")\s,]*))?")),
    ("aspnet", re.compile(r"\[Http(Get|Post|Put|Patch|Delete)(?:\(\s*\"([^\"]*)\")?")),
    ("go", re.compile(r"\.(?:Handle|HandleFunc|GET|POST|PUT|PATCH|DELETE)\s*\(\s*\"([^\"]+)\"")),
    ("graphql", re.compile(r"\b(?:type\s+(?:Query|Mutation|Subscription)\b|@(?:Query|Mutation|Resolver)\b)")),
    ("webhook-ish", re.compile(r"['\"/](?:webhooks?|hooks?|callback)s?['\"/]", re.I)),
    ("queue-consumer", re.compile(r"\b(?:consume|subscribe|@Processor|@RabbitListener|@KafkaListener|@SqsListener|process_message)\b")),
]

AUTH_WORDS = re.compile(
    r"(auth|login_required|authenticated|permission|role|guard|policy|authorize|"
    r"can\(|can_|@UseGuards|@PreAuthorize|@Authorize|requireAuth|isAdmin|is_admin|"
    r"jwt|middleware|before_action|verify_token|current_user)", re.I)


def auth_window(lines, i):
    """Text that can belong to THIS route only: its own line, the decorator or
    annotation lines stacked directly above it, and continuation lines below
    when the route call is split over several lines. Neighbouring routes are
    deliberately excluded so they cannot make this one look protected."""
    parts = [lines[i]]
    j = i - 1
    while j >= 0 and lines[j].lstrip().startswith(("@", "[", "#[")):
        parts.append(lines[j])
        j -= 1
    k = i
    while k + 1 < len(lines) and k < i + 4 and lines[k].rstrip().endswith((",", "(")):
        k += 1
        parts.append(lines[k])
    return "\n".join(parts)


def scan(root):
    rows = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            if os.path.splitext(name)[1] not in EXTS:
                continue
            path = os.path.join(dirpath, name)
            try:
                with open(path, encoding="utf-8", errors="ignore") as fh:
                    lines = fh.read().splitlines()
            except OSError:
                continue
            for i, line in enumerate(lines):
                for kind, rx in PATTERNS:
                    if rx.search(line):
                        window = auth_window(lines, i)
                        guarded = "maybe" if AUTH_WORDS.search(window) else "NO-AUTH-WORD-NEARBY"
                        rows.append((os.path.relpath(path, root), i + 1, kind,
                                     line.strip()[:110], guarded))
                        break
    return rows


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    md = "--md" in sys.argv
    if not args:
        print(__doc__)
        sys.exit(1)
    rows = scan(args[0])
    if md:
        print("| File:line | Kind | Match | Auth words nearby |")
        print("|---|---|---|---|")
        for f, ln, kind, text, g in rows:
            print(f"| `{f}:{ln}` | {kind} | `{text.replace('|', '/')}` | {g} |")
    else:
        for f, ln, kind, text, g in rows:
            print(f"{f}:{ln}\t{kind}\t{g}\t{text}")
    unguarded = sum(1 for r in rows if r[4] != "maybe")
    print(f"\n# {len(rows)} candidates, {unguarded} with no auth-like word nearby "
          f"(heuristic only; read the code to confirm)", file=sys.stderr)


if __name__ == "__main__":
    main()

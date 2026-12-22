#!/usr/bin/env python3
"""
nest_scan.py - effective guard map and risky-pattern leads for a NestJS app.

Usage:
    python3 nest_scan.py <project-root> [--out report.md]

Reports (LEADS, not findings):
  1. Nest package versions and platform adapter.
  2. Global setup: global guards (APP_GUARD / useGlobalGuards), ValidationPipe options, helmet, CORS,
     throttler, Swagger, shutdown hooks, body limits.
  3. Route map: every controller handler with method, full path, class and method guards, public
     decorator, roles decorator, and body type.
  4. GraphQL resolvers, WebSocket gateways (handleConnection auth?), microservice handlers.
  5. Leads: @Body() any / untyped, raw SQL, ORM calls with request objects, singletons holding request
     state, x-tenant-id headers, ignoreExpiration, origin: true.

Pure standard library. Python 3.9+. Never executes project code.
"""
import json
import os
import re
import sys

SKIP = {"node_modules", "dist", "build", ".git", "coverage", ".turbo", "audit-output"}
HTTP = ("Get", "Post", "Put", "Patch", "Delete", "All", "Options", "Head")
PUBLIC = re.compile(r"@(Public|IsPublic|SkipAuth|AllowAnonymous|NoAuth|Anonymous|PublicRoute)\(\)")


def walk(root):
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP and not x.startswith(".")]
        for f in fs:
            if f.endswith(".ts") and not f.endswith((".spec.ts", ".test.ts", ".d.ts", ".e2e-spec.ts")):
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


def decorators_before(text, idx):
    """Decorator block directly above position idx."""
    block = text[max(0, idx - 1500):idx]
    lines = block.split("\n")
    out = []
    for line in reversed(lines[:-1] if not lines[-1].strip() else lines):
        s = line.strip()
        if s.startswith("@") or (out and (s.endswith(",") or s.startswith(")") or s == "")):
            out.append(s)
        elif s.startswith("//") or s.startswith("*") or s.startswith("/*"):
            continue
        else:
            break
    return " ".join(reversed(out))


def guards_of(dec):
    g = re.findall(r"@UseGuards\(([^)]*)\)", dec)
    return ", ".join(x.strip() for x in g) or "-"


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0 if len(argv) >= 2 else 1
    root = argv[1]
    out = argv[argv.index("--out") + 1] if "--out" in argv else None
    o = [f"# NestJS scan: {os.path.basename(os.path.abspath(root))}\n\nLeads only. Read the code for each row.\n\n## 1. Versions\n"]
    vers = []
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP and not x.startswith(".")]
        if "package.json" in fs:
            try:
                pkg = json.loads(read(os.path.join(d, "package.json")) or "{}")
            except ValueError:
                continue
            deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
            for k, v in sorted(deps.items()):
                if k.startswith("@nestjs/") or k in ("fastify", "class-validator", "class-transformer", "prisma", "@prisma/client",
                                                      "typeorm", "mongoose", "@mikro-orm/core", "passport-jwt", "helmet", "nestjs-cls"):
                    vers.append((os.path.relpath(os.path.join(d, "package.json"), root), k, v))
    o.append(table(vers, ["package.json", "Package", "Version"]) + "\nCheck github.com/nestjs/nest/security advisories for these versions on the day (NEST-VER-01).\n")

    glob, routes, gql, ws, ms, leads = [], [], [], [], [], []
    for p in walk(root):
        t = read(p)
        rp = os.path.relpath(p, root)
        for rx, note in ((r"provide:\s*APP_GUARD[^}]*useClass:\s*(\w+)", "Global guard (APP_GUARD): {0}"),
                         (r"useGlobalGuards\(([^)]*)\)", "useGlobalGuards: {0}"),
                         (r"new\s+ValidationPipe\(([^)]*)\)", "ValidationPipe({0})"),
                         (r"useGlobalPipes\(", "useGlobalPipes call"),
                         (r"\bhelmet\(", "helmet enabled"), (r"enableCors\(([^)]*)\)", "enableCors({0})"),
                         (r"ThrottlerModule\.forRoot", "ThrottlerModule configured"), (r"SwaggerModule\.setup\(", "Swagger setup (check production exposure, NEST-CFG-04)"),
                         (r"enableShutdownHooks\(", "enableShutdownHooks"), (r"bodyLimit|json\(\s*\{\s*limit", "body limit set"),
                         (r"DevtoolsModule", "DevtoolsModule imported (NEST-VER-03)"),
                         (r"MiddlewareConsumer[\s\S]{0,400}forRoutes", "MiddlewareConsumer.forRoutes (security in middleware? NEST-GRD-06)")):
            for m in re.finditer(rx, t):
                arg = re.sub(r"\s+", " ", m.group(1) if m.groups() else "")[:120]
                glob.append((rp, t.count("\n", 0, m.start()) + 1, note.format(arg)))
        cm = re.search(r"@Controller\(\s*(?:['\"`]([^'\"`]*)['\"`]|\{[^}]*path:\s*['\"`]([^'\"`]*)['\"`][^}]*\})?\s*\)", t)
        if cm:
            base = cm.group(1) or cm.group(2) or ""
            cdec = decorators_before(t, cm.start()) + " " + t[cm.start():t.find("class", cm.start())]
            cguards, cpublic = guards_of(cdec), bool(PUBLIC.search(cdec))
            for m in re.finditer(r"@(" + "|".join(HTTP) + r")\(\s*(?:['\"`]([^'\"`]*)['\"`])?\s*\)", t):
                start = m.start()
                nxt = re.search(r"\n\s*(?:public\s+|private\s+|protected\s+)?(?:async\s+)?(\w+)\s*\(([^)]*(?:\([^)]*\)[^)]*)*)\)", t[m.end():])
                name = nxt.group(1) if nxt else "?"
                params = nxt.group(2) if nxt else ""
                dec = decorators_before(t, start) + " " + t[start:m.end() + (nxt.start() if nxt else 0)]
                path = "/" + "/".join(x.strip("/") for x in (base, m.group(2) or "") if x.strip("/"))
                body = re.search(r"@Body\([^)]*\)\s*\w+\s*:\s*([\w<>\[\],\s]+)", params)
                btype = body.group(1).strip() if body else ("@Body untyped" if "@Body(" in params else "-")
                roles = re.search(r"@(Roles|RequirePermissions|Permissions|CheckPolicies)\(([^)]*)\)", dec)
                routes.append((rp, t.count("\n", 0, start) + 1, m.group(1).upper(), path, name,
                               cguards, guards_of(dec), "PUBLIC (class)" if cpublic else ("PUBLIC" if PUBLIC.search(dec) else "-"),
                               roles.group(2)[:40] if roles else "-", btype[:30]))
        for m in re.finditer(r"@(Query|Mutation|Subscription|ResolveField)\(", t):
            nx = re.search(r"\n\s*(?:async\s+)?\w+\s*\(", t[m.end():])
            dec = decorators_before(t, m.start()) + " " + t[m.start():m.end() + (nx.start() if nx else 0)]
            gql.append((rp, t.count("\n", 0, m.start()) + 1, m.group(1), guards_of(dec), "PUBLIC" if PUBLIC.search(dec) else "-"))
        if "@WebSocketGateway" in t:
            hc = re.search(r"handleConnection\s*\([^)]*\)\s*(?::\s*[^{]+)?\{([\s\S]{0,1200})", t)
            auth = bool(hc and re.search(r"verify|auth|token|jwt|disconnect", hc.group(1), re.I))
            ws.append((rp, "handleConnection with auth" if auth else ("handleConnection WITHOUT auth seen" if hc else "NO handleConnection (handshake not authenticated?)"),
                       len(re.findall(r"@SubscribeMessage", t)), "guards on class/methods" if "@UseGuards" in t else "no @UseGuards"))
        for m in re.finditer(r"@(MessagePattern|EventPattern)\(([^)]*)\)", t):
            ms.append((rp, t.count("\n", 0, m.start()) + 1, m.group(1), m.group(2)[:50]))
        for cat, sev, rx, cid in (
            ("Untyped body", "High?", r"@Body\(\)\s*\w+\s*(:\s*any\b|\s*[,)])", "NEST-VAL-02"),
            ("Raw SQL", "High?", r"\.(query|\$queryRawUnsafe|\$executeRawUnsafe|raw)\(\s*[`'\"][^`'\"]*\$\{", "appsec INP-01"),
            ("ORM with request object", "High?", r"\.(save|create|update|insert|upsert|find|findOne|findMany|updateMany)\(\s*\{?\s*(data:\s*)?(body|dto|query|req\.body|req\.query)\b\s*\}?\s*\)", "NEST-VAL-06"),
            ("where from query", "High?", r"where:\s*(query|req\.query|filters?)\b", "NEST-VAL-06"),
            ("Tenant from header", "High?", r"headers\[\s*['\"]x-tenant|['\"]x-tenant-id['\"]", "NEST-TEN-01"),
            ("ignoreExpiration", "High?", r"ignoreExpiration:\s*true", "NEST-CFG-07"),
            ("CORS any origin", "Medium?", r"origin:\s*(true|['\"]\*['\"])", "NEST-CFG-02"),
            ("Request state in singleton?", "Medium?", r"this\.(currentUser|tenantId|currentTenant|user|request)\s*=", "NEST-TEN-02"),
            ("Exception leaks?", "Low?", r"new\s+\w*Exception\(\s*(err|error|e)(\.message)?\s*\)", "NEST-CFG-05"),
        ):
            for m in re.finditer(rx, t):
                leads.append((cat, sev, rp, t.count("\n", 0, m.start()) + 1, t[m.start():m.start() + 70].split("\n")[0].strip(), cid))

    o.append("\n## 2. Global setup\n" + table(glob, ["File", "Line", "Setting"]))
    if not any("Global guard" in g[2] or "useGlobalGuards" in g[2] for g in glob):
        o.append("\n**Lead:** no global guard found. Every route is public unless it has its own @UseGuards (NEST-GRD-01).\n")
    if not any("ValidationPipe" in g[2] for g in glob):
        o.append("\n**Lead:** no ValidationPipe found (NEST-VAL-01).\n")
    elif not any("whitelist" in g[2] for g in glob if "ValidationPipe" in g[2]):
        o.append("\n**Lead:** ValidationPipe without `whitelist` (NEST-VAL-01).\n")
    o.append("\n## 3. Route map (effective guards)\n" + table(sorted(routes), ["File", "Line", "Method", "Path", "Handler", "Class guards", "Method guards", "Public", "Roles", "Body type"]))
    o.append("\n## 4. GraphQL resolvers\n" + table(gql, ["File", "Line", "Kind", "Guards", "Public"]))
    o.append("\n## 5. WebSocket gateways (NEST-WS-01)\n" + table(ws, ["File", "Handshake", "Message handlers", "Guards"]))
    o.append("\n## 6. Microservice handlers (NEST-MS-01)\n" + table(ms, ["File", "Line", "Kind", "Pattern"]))
    o.append("\n## 7. Leads\n" + table(sorted(leads), ["Type", "Severity hint", "File", "Line", "Code", "Checklist"]))
    text = "".join(o)
    if out:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        open(out, "w", encoding="utf-8").write(text)
        print(f"Wrote {out}: {len(routes)} routes, {len(gql)} resolvers, {len(ws)} gateways, {len(leads)} leads")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

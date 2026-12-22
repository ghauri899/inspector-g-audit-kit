#!/usr/bin/env python3
"""
detect_stack.py - decide which audit areas apply to a repository, with a reason for each.

Usage:
    python3 detect_stack.py <project-root> [--json] [--out report.md]

Looks at manifests and folder structure only (package.json, Gemfile, requirements, pyproject, go.mod,
pom.xml, build.gradle, composer.json, *.csproj, Dockerfile, IaC, CI files) and prints:
  - apps found (monorepos: one row per app), with frameworks and whether each is frontend, backend or both
  - the audit area table: Yes / No / Partly, with the evidence

The lead skill uses this table as the starting point; the user can still change the scope.
Pure standard library. Python 3.9+. Never executes project code.
"""
import json
import os
import re
import sys

SKIP = {"node_modules", ".git", "dist", "build", ".next", "out", "coverage", "vendor", ".venv", "venv",
        "__pycache__", "tmp", "log", ".turbo", "target", "audit-output", "fixtures", "examples"}

FRONTEND_JS = {"next": "Next.js", "react": "React", "vue": "Vue", "nuxt": "Nuxt", "svelte": "Svelte",
               "@sveltejs/kit": "SvelteKit", "@angular/core": "Angular", "astro": "Astro", "solid-js": "Solid",
               "@remix-run/react": "Remix", "react-router": "React Router", "gatsby": "Gatsby", "vite": "Vite",
               "expo": "Expo (React Native)", "react-native": "React Native"}
BACKEND_JS = {"@nestjs/core": "NestJS", "express": "Express", "fastify": "Fastify", "koa": "Koa", "hono": "Hono",
              "@hapi/hapi": "hapi", "@adonisjs/core": "AdonisJS", "next": "Next.js (server)", "nuxt": "Nuxt (server)",
              "@sveltejs/kit": "SvelteKit (server)", "@remix-run/node": "Remix (server)", "@trpc/server": "tRPC",
              "apollo-server": "Apollo Server", "@apollo/server": "Apollo Server", "graphql-yoga": "GraphQL Yoga"}
MONEY = ("stripe", "paddle", "braintree", "adyen", "paypal", "chargebee", "recurly", "lemonsqueezy", "@lemonsqueezy",
         "money-rails", "dinero.js", "currency.js", "decimal.js", "big.js", "pay", "invoice", "billing", "ledger", "orb-billing")
LLM = ("openai", "@anthropic-ai/sdk", "anthropic", "@google/genai", "@google/generative-ai", "google-genai", "cohere",
       "@mistralai", "mistralai", "langchain", "@langchain", "llamaindex", "llama-index", "ai", "@ai-sdk", "replicate",
       "groq-sdk", "groq", "together-ai", "@aws-sdk/client-bedrock-runtime", "pinecone", "@pinecone-database",
       "weaviate", "qdrant", "chromadb", "pgvector", "ruby-openai", "langchainrb", "ruby_llm")
INTEG = ("bullmq", "bull", "amqplib", "kafkajs", "@aws-sdk/client-sqs", "@aws-sdk/client-sns", "@google-cloud/pubsub",
         "sidekiq", "good_job", "solid_queue", "resque", "delayed_job", "celery", "rq", "dramatiq", "inngest",
         "@trigger.dev/sdk", "svix", "@nestjs/microservices", "@nestjs/bull", "@nestjs/bullmq", "@nestjs/schedule",
         "node-cron", "agenda", "temporalio", "@temporalio/client", "nats", "ioredis")
TENANT_HINTS = ("acts_as_tenant", "ros-apartment", "apartment", "django-tenants", "nestjs-cls", "@clerk/nextjs",
                "@workos-inc/node", "organization", "tenant")


def walk(root):
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP and not x.startswith(".") or x in (".github", ".gitlab")]
        yield d, dirs, fs


def read(p, limit=500_000):
    try:
        with open(p, encoding="utf-8", errors="replace") as f:
            return f.read(limit)
    except OSError:
        return ""


def detect(root):
    apps, evidence = [], {k: [] for k in ("money", "llm", "integ", "tenant", "infra", "ci", "pii", "ui")}
    all_deps = set()
    has_tests = False
    for d, dirs, fs in walk(root):
        rel = os.path.relpath(d, root)
        rel = "." if rel == "." else rel
        if any(f.endswith((".test.ts", ".spec.ts", ".test.js", "_spec.rb", "_test.rb", "_test.py", "_test.go")) or f.startswith("test_") for f in fs):
            has_tests = True
        if "package.json" in fs:
            try:
                pkg = json.loads(read(os.path.join(d, "package.json")) or "{}")
            except ValueError:
                pkg = {}
            deps = {**(pkg.get("dependencies") or {}), **(pkg.get("devDependencies") or {})}
            all_deps |= set(deps)
            fe = [FRONTEND_JS[k] + " " + str(deps[k]) for k in FRONTEND_JS if k in deps]
            be = [BACKEND_JS[k] for k in BACKEND_JS if k in deps]
            if fe or be or rel == ".":
                kind = "frontend + backend" if fe and be else ("frontend" if fe else ("backend" if be else "library/tooling"))
                if "next" in deps or "nuxt" in deps or "@sveltejs/kit" in deps:
                    kind = "frontend + backend"
                apps.append({"path": rel, "manifest": "package.json", "frameworks": fe + [b for b in be if not b.endswith("(server)")], "kind": kind,
                             "nest": "@nestjs/core" in deps, "next": "next" in deps, "rails": False})
            for k in deps:
                kl = k.lower()
                if any(kl == m or kl.startswith(m + "/") for m in MONEY):
                    evidence["money"].append(f"{rel}/package.json: {k}")
                if any(kl == m or kl.startswith(m) for m in LLM if m not in ("ai",)) or kl == "ai":
                    evidence["llm"].append(f"{rel}/package.json: {k}")
                if kl in INTEG:
                    evidence["integ"].append(f"{rel}/package.json: {k}")
        if "Gemfile" in fs:
            gem = read(os.path.join(d, "Gemfile"))
            gems = set(re.findall(r"^\s*gem\s+['\"]([^'\"]+)", gem, re.M))
            all_deps |= gems
            rails = "rails" in gems or "railties" in gems
            views = os.path.isdir(os.path.join(d, "app", "views")) and any(
                f.endswith((".erb", ".haml", ".slim")) for _, _, vf in os.walk(os.path.join(d, "app", "views")) for f in vf)
            api_only = "config.api_only = true" in read(os.path.join(d, "config", "application.rb"))
            fw = ["Ruby on Rails"] + (["Hotwire"] if {"turbo-rails", "stimulus-rails"} & gems else [])
            apps.append({"path": rel, "manifest": "Gemfile", "frameworks": fw if rails else ["Ruby"],
                         "kind": "frontend + backend" if rails and views and not api_only else "backend",
                         "nest": False, "next": False, "rails": rails})
            for g in gems:
                if g in MONEY or g in ("stripe", "pay"):
                    evidence["money"].append(f"{rel}/Gemfile: {g}")
                if g in LLM:
                    evidence["llm"].append(f"{rel}/Gemfile: {g}")
                if g in INTEG:
                    evidence["integ"].append(f"{rel}/Gemfile: {g}")
                if g in TENANT_HINTS:
                    evidence["tenant"].append(f"{rel}/Gemfile: {g}")
        for py in ("requirements.txt", "pyproject.toml", "Pipfile"):
            if py in fs:
                txt = read(os.path.join(d, py)).lower()
                fw = [n for k, n in (("django", "Django"), ("fastapi", "FastAPI"), ("flask", "Flask"), ("starlette", "Starlette")) if k in txt]
                if fw:
                    apps.append({"path": rel, "manifest": py, "frameworks": fw,
                                 "kind": "frontend + backend" if "django" in txt and os.path.isdir(os.path.join(d, "templates")) else "backend",
                                 "nest": False, "next": False, "rails": False})
                for m in ("stripe", "openai", "anthropic", "langchain", "celery", "django-tenants"):
                    if m in txt:
                        evidence["llm" if m in ("openai", "anthropic", "langchain") else ("integ" if m == "celery" else ("tenant" if m == "django-tenants" else "money"))].append(f"{rel}/{py}: {m}")
                break
        for f, fw in (("go.mod", "Go"), ("pom.xml", "Java/Spring"), ("build.gradle", "JVM"), ("build.gradle.kts", "JVM"), ("composer.json", "PHP/Laravel"), ("mix.exs", "Elixir/Phoenix")):
            if f in fs:
                apps.append({"path": rel, "manifest": f, "frameworks": [fw], "kind": "backend", "nest": False, "next": False, "rails": False})
        if any(f.endswith(".csproj") for f in fs):
            apps.append({"path": rel, "manifest": ".csproj", "frameworks": [".NET"], "kind": "backend", "nest": False, "next": False, "rails": False})
        for f in fs:
            fl = f.lower()
            if fl.startswith("dockerfile") or fl in ("docker-compose.yml", "docker-compose.yaml", "compose.yaml") or fl.endswith((".tf", ".bicep")) \
                    or fl in ("serverless.yml", "cdk.json", "pulumi.yaml", "fly.toml", "render.yaml", "vercel.json", "netlify.toml", "app.yaml", "procfile") \
                    or ("k8s" in rel or "helm" in rel or "kubernetes" in rel) and fl.endswith((".yaml", ".yml")):
                evidence["infra"].append(os.path.join(rel, f))
            if ".github/workflows" in d.replace("\\", "/") or fl in (".gitlab-ci.yml", "bitbucket-pipelines.yml", "azure-pipelines.yml", "jenkinsfile"):
                evidence["ci"].append(os.path.join(rel, f))
            if fl in ("schema.prisma", "schema.rb", "structure.sql") or (fl.endswith(".sql") and "migrat" in d.lower()):
                evidence["pii"].append(os.path.join(rel, f))
        if any(x in rel.lower().replace("\\", "/").split("/") for x in ("webhooks", "webhook", "jobs", "workers", "queues", "consumers")):
            evidence["integ"].append(rel + "/")
        if any(x in rel.lower() for x in ("tenant", "organization", "workspace")):
            evidence["tenant"].append(rel + "/")
    return apps, evidence, all_deps, has_tests


def areas(apps, ev, deps, has_tests):
    fe = [a for a in apps if "frontend" in a["kind"]]
    be = [a for a in apps if "backend" in a["kind"]]
    lst = lambda xs, n=3: ", ".join(xs[:n]) + (f" (+{len(xs) - n} more)" if len(xs) > n else "")
    rows = []
    add = lambda area, skill, yes, why: rows.append((area, skill, yes, why))
    add("Application security", "appsec-audit", "Yes" if be or fe else "Partly", "always runs; backend apps: " + (lst([a["path"] + " " + "/".join(a["frameworks"]) for a in be]) or "none found"))
    add("Tenants, roles, permissions", "tenant-rbac-audit", "Yes" if be else "Partly",
        ("tenancy hints: " + lst(ev["tenant"])) if ev["tenant"] else "no tenancy library or folder seen; recon confirms single- or multi-tenant")
    add("Accounting and billing", "accounting-integrity-audit", "Yes" if ev["money"] else "No", lst(ev["money"]) or "no payment or billing library seen")
    add("Infrastructure", "infra-audit", "Yes" if ev["infra"] or ev["ci"] else "Partly", lst(ev["infra"] + ev["ci"]) or "no infra or CI files in repo; cloud review needs access")
    add("Integrations and queues", "integration-broker-audit", "Yes" if ev["integ"] or ev["money"] else "No", lst(ev["integ"]) or ("payment webhooks likely" if ev["money"] else "no queue, job or webhook code seen"))
    add("Frontend", "frontend-audit", "Yes" if fe else "No", lst([a["path"] + " " + "/".join(a["frameworks"]) for a in fe]) or "no web UI found in this repo")
    add("UX and UI", "ux-ui-audit", "Yes" if fe else "No", "has a user interface" if fe else "no user interface in this repo")
    add("Data privacy", "data-privacy-audit", "Yes", ("schemas: " + lst(ev["pii"])) if ev["pii"] else "always runs (every SaaS holds personal data)")
    add("Reliability and performance", "reliability-performance-audit", "Yes" if be else "Partly", "backend services present" if be else "frontend-only repo: backend reliability needs the API repo")
    add("Code quality and tests", "code-quality-audit", "Yes", "always runs; test files " + ("found" if has_tests else "NOT found"))
    add("AI features", "ai-features-audit", "Yes" if ev["llm"] else "No", lst(ev["llm"]) or "no LLM or vector SDK seen")
    rails = [a for a in apps if a["rails"]]
    nest = [a for a in apps if a["nest"]]
    add("Rails specifics", "rails-audit", "Yes" if rails else "No", lst([a["path"] for a in rails]) or "no Rails app")
    add("NestJS specifics", "nestjs-audit", "Yes" if nest else "No", lst([a["path"] for a in nest]) or "no NestJS app")
    notes = []
    if fe and not be:
        notes.append("This repo looks frontend-only. Access rules are enforced by the backend: audit the API repo too.")
    if be and not fe:
        notes.append("This repo looks backend-only. If customers use a web UI from another repo, audit that repo with frontend-audit and ux-ui-audit.")
    if len(apps) > 1:
        notes.append("Several apps found (monorepo). Audit each app; findings should name the app path.")
    return rows, notes


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0 if len(argv) >= 2 else 1
    root = argv[1]
    apps, ev, deps, has_tests = detect(root)
    rows, notes = areas(apps, ev, deps, has_tests)
    if "--json" in argv:
        print(json.dumps({"apps": apps, "areas": [dict(zip(("area", "skill", "applies", "why"), r)) for r in rows], "notes": notes}, indent=2))
        return 0
    o = [f"# Stack and audit areas: {os.path.basename(os.path.abspath(root))}\n\n## Apps found\n"]
    o.append("| Path | Manifest | Frameworks | Kind |\n|---|---|---|---|\n" + "".join(
        f"| {a['path']} | {a['manifest']} | {', '.join(a['frameworks']) or '-'} | {a['kind']} |\n" for a in apps) if apps else "_No app manifests found._\n")
    o.append("\n## Audit areas\n| Area | Skill | Applies | Why |\n|---|---|---|---|\n" + "".join(f"| {r[0]} | `{r[1]}` | {r[2]} | {r[3].replace('|', '/')} |\n" for r in rows))
    if notes:
        o.append("\n## Notes\n" + "".join(f"- {n}\n" for n in notes))
    text = "".join(o)
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        open(out, "w", encoding="utf-8").write(text)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

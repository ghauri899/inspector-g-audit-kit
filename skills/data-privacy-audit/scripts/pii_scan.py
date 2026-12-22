#!/usr/bin/env python3
"""
pii_scan.py - find where personal data lives and where it may leak.

Usage:
    python3 pii_scan.py <project-root> [--out report.md]

Finds (as LEADS, not findings):
  1. Personal-data fields in schemas and models (Prisma, SQL migrations, Django/SQLAlchemy
     models, TypeORM/Sequelize/Mongoose/Drizzle, Rails schema, GraphQL types).
  2. Logging and error-reporting calls that print personal data or whole objects.
  3. Third-party SDKs that receive data (email, SMS, analytics, error tracking, AI, CRM).
  4. Soft-delete patterns (rows that may never be purged).

Pure standard library. Python 3.9+. Never executes project code, never reads databases.
"""
import os
import re
import sys

SKIP_DIRS = {"node_modules", ".next", ".git", "dist", "build", "out", "coverage", ".venv", "venv",
             "env", "__pycache__", ".tox", "vendor", "target", ".turbo", "audit-output"}
EXT = (".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".rb", ".go", ".java", ".kt", ".cs",
       ".php", ".prisma", ".sql", ".graphql", ".gql", ".ex", ".exs")
MAX_BYTES = 1_000_000

PII = {
    "contact": r"e_?mail|phone|mobile|msisdn|address_?line|street|postal_?code|zip_?code",
    "identity": r"first_?name|last_?name|full_?name|surname|date_?of_?birth|\bdob\b|birth_?date|gender|nationality",
    "government id": r"\bssn\b|social_?security|passport|national_?id|tax_?id|\btin\b|driver_?licen[cs]e|\bnin\b|\bcnic\b|aadhaar",
    "financial": r"iban|account_?number|routing_?number|card_?number|\bpan\b|\bcvv\b|\bcvc\b|bank_?account",
    "location / device": r"ip_?address|\bip\b|latitude|longitude|geo_?location|device_?id|user_?agent|fingerprint",
    "special category": r"health|medical|diagnos|disabilit|religio|ethnic|sexual|biometric|face_?id|political",
    "secrets": r"password(?!_?reset_?sent)|passwd|secret|api_?key|access_?token|refresh_?token|otp|totp|mfa_?secret",
}
PII_RE = {k: re.compile(v, re.I) for k, v in PII.items()}
SCHEMA_FILE = re.compile(r"(schema\.prisma$|\.sql$|models?\.py$|/models?/|schema\.(rb|ts|js)$|\.graphql$|\.gql$|"
                         r"entity\.(ts|js)$|/entities/|/schema/|migrations?/)", re.I)
FIELD_LINE = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*(?:[:=]|\s+(?:String|Int|VARCHAR|TEXT|varchar|text|"
                        r"Column|models\.|CharField|EmailField|DateField|t\.|String\?|DateTime))", re.M)
LOG_CALL = re.compile(r"\b(console\.(log|info|warn|error|debug)|logger\.\w+|log\.(info|warn|error|debug)|"
                      r"logging\.\w+|print|puts|Rails\.logger\.\w+|Sentry\.capture\w+|captureException|"
                      r"captureMessage|fmt\.Print\w*|System\.out\.print\w*)\s*\((.{0,200})", re.S)
WHOLE_OBJECT = re.compile(r"\b(req(uest)?\.body|req\.headers|request\.(data|json|form|POST)|user\b|session\b|"
                          r"customer\b|payload\b|params\b|JSON\.stringify\()", re.I)
SDKS = {
    "Email": ["sendgrid", "@sendgrid", "postmark", "mailgun", "resend", "nodemailer", "@aws-sdk/client-ses", "mailchimp", "brevo", "sparkpost", "loops"],
    "SMS / voice": ["twilio", "vonage", "nexmo", "messagebird", "plivo", "sinch"],
    "Analytics / product": ["segment", "mixpanel", "amplitude", "posthog", "heap", "rudderstack", "june", "@vercel/analytics", "google-analytics", "gtag"],
    "Session replay": ["logrocket", "fullstory", "hotjar", "clarity", "replayIntegration", "mouseflow", "smartlook"],
    "Error tracking": ["@sentry", "sentry_sdk", "bugsnag", "rollbar", "honeybadger", "datadog", "newrelic", "raygun"],
    "Support / CRM": ["intercom", "zendesk", "hubspot", "salesforce", "freshdesk", "crisp", "drift", "helpscout", "front"],
    "AI / LLM": ["openai", "@anthropic-ai", "anthropic", "@google/generative-ai", "google-genai", "cohere", "mistral", "replicate", "together", "groq", "bedrock", "vertexai", "langchain", "llamaindex", "pinecone", "weaviate", "qdrant", "chroma"],
    "Payments": ["stripe", "paddle", "braintree", "adyen", "paypal", "lemonsqueezy", "chargebee", "recurly"],
    "Data / enrichment": ["clearbit", "apollo.io", "zoominfo", "fullcontact", "snowflake", "bigquery", "redshift", "fivetran", "airbyte"],
}
SOFT_DELETE = re.compile(r"\b(deleted_?at|is_?deleted|deletedAt|isDeleted|paranoid\s*:\s*true|acts_as_paranoid|"
                         r"SoftDeletes|soft_?delete|discard)\b")


def walk(root):
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not x.startswith(".")]
        for fn in files:
            if fn.endswith(EXT):
                yield os.path.join(d, fn)


def read(p):
    try:
        if os.path.getsize(p) > MAX_BYTES:
            return ""
        with open(p, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def classify(name):
    return [k for k, rx in PII_RE.items() if rx.search(name)]


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0 if len(argv) >= 2 else 1
    root = argv[1]
    if not os.path.isdir(root):
        print(f"Not a folder: {root}", file=sys.stderr)
        return 1
    out = argv[argv.index("--out") + 1] if "--out" in argv else None
    fields, logs, sdks, soft = [], [], {}, []
    for p in walk(root):
        rp = os.path.relpath(p, root).replace("\\", "/")
        t = read(p)
        if not t:
            continue
        if SCHEMA_FILE.search("/" + rp):
            seen = set()
            for m in FIELD_LINE.finditer(t):
                nm = m.group(1)
                cats = classify(nm)
                if cats and (nm, rp) not in seen:
                    seen.add((nm, rp))
                    fields.append((", ".join(cats), nm, rp, t.count("\n", 0, m.start()) + 1))
            for m in re.finditer(r"CREATE TABLE[^(]*\(([^;]*)\)", t, re.I | re.S):
                for col in re.findall(r"^\s*\"?([A-Za-z_][A-Za-z0-9_]*)\"?\s+\w", m.group(1), re.M):
                    cats = classify(col)
                    if cats and (col, rp) not in seen:
                        seen.add((col, rp))
                        fields.append((", ".join(cats), col, rp, t.count("\n", 0, m.start()) + 1))
        for m in LOG_CALL.finditer(t):
            args = m.group(m.lastindex)
            args = args.split(")")[0] if ")" in args else args
            cats = classify(args)
            whole = WHOLE_OBJECT.search(args)
            if cats or whole:
                why = ", ".join(cats) if cats else "whole object: " + whole.group(0)
                logs.append((rp, t.count("\n", 0, m.start()) + 1, m.group(1), why, args.strip().replace("\n", " ")[:80]))
        tl = t.lower()
        for g, names in SDKS.items():
            for n in names:
                if re.search(r"(from|require\(|import)\s*['\"]?" + re.escape(n.lower()), tl):
                    sdks.setdefault(g, set()).add(n)
        for m in SOFT_DELETE.finditer(t):
            soft.append((rp, t.count("\n", 0, m.start()) + 1, m.group(0)))

    def table(rows, hdr):
        if not rows:
            return "_None found._\n"
        s = "| " + " | ".join(hdr) + " |\n|" + "---|" * len(hdr) + "\n"
        return s + "".join("| " + " | ".join(str(x).replace("|", "\\|") for x in r) + " |\n" for r in rows)

    o = [f"# Personal data scan: {os.path.basename(os.path.abspath(root))}\n\nLeads only. Field names suggest personal data; read the code to confirm.\n\n",
         "## 1. Personal-data fields in schemas and models\n", table(sorted(fields), ["Kind", "Field", "File", "Line"]),
         "\n## 2. Logging / error-reporting calls that may include personal data (PRIV-SEC-04)\n",
         table(logs, ["File", "Line", "Call", "Why flagged", "Arguments (start)"]),
         "\n## 3. Third parties that may receive personal data (PRIV-3P-01)\nCompare with the published subprocessors list.\n\n"]
    o += [f"- **{g}:** {', '.join(sorted(s))}\n" for g, s in sorted(sdks.items())] or ["_None found._\n"]
    o += ["\n## 4. Soft-delete markers (check data is purged later, PRIV-DEL-02)\n",
          table(soft[:200], ["File", "Line", "Marker"]) + (f"\n_{len(soft) - 200} more not shown._\n" if len(soft) > 200 else "")]
    text = "".join(o)
    if out:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"Wrote {out}: {len(fields)} personal-data fields, {len(logs)} logging leads, "
              f"{sum(len(s) for s in sdks.values())} third-party SDKs, {len(soft)} soft-delete markers")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

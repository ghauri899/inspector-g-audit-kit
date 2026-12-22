# AI features checklist
Mark every item PASS / FAIL / POSSIBLE / NOT APPLICABLE / COULD NOT CHECK.
Sources: OWASP Top 10 for LLM Applications 2025 (LLM01-LLM10), OWASP Top 10 for Agentic Applications (Dec 2025), EU AI Act Article 50 transparency obligations (applying from 2 August 2026), NIST AI RMF. The audit-retro skill checks these for newer versions.

## Inventory
- AI-INV-01 Every AI feature is listed with: model and provider, inputs, tools, output destination, users who can reach it, and the data it can read.
- AI-INV-02 Model and provider versions are pinned or tracked, and changes are tested before rollout.

## Prompt injection and untrusted input (LLM01)
- AI-INJ-01 The design assumes any content the model reads may contain instructions (user messages, uploaded files, retrieved documents, web pages, emails, tool outputs, other users' content).
- AI-INJ-02 Security decisions (who may see what, which action is allowed) are made in code, not by asking the model to behave.
- AI-INJ-03 Content from other users or outside sources is clearly separated from instructions in the prompt, and features that mix outside content with powerful tools get extra controls (no tools, read-only tools, or human approval).
- AI-INJ-04 Indirect injection was tested with a planted payload in a document or record the model will read.

## Sensitive information and tenant isolation (LLM02, LLM08)
- AI-DATA-01 Prompts include only the data the current user may see. Data is fetched with the user's permissions, not with an admin or service account that sees everything.
- AI-DATA-02 Vector stores and search indexes filter by tenant and by document permission in the query itself, on the server, every time (namespace or collection per tenant, or a mandatory metadata filter that the caller cannot change).
- AI-DATA-03 When a document's permissions change or it is deleted, its embeddings and cached chunks are updated or removed.
- AI-DATA-04 Conversation memory, caches of model responses and fine-tuning data are scoped per tenant and per user. Cached answers are never served across tenants.
- AI-DATA-05 Secrets, API keys, internal URLs and other customers' data are never placed in prompts.
- AI-DATA-06 Personal data sent to the provider is minimised; obvious identifiers are removed when not needed.

## Output handling (LLM05)
- AI-OUT-01 Model output is treated as untrusted: escaped or sanitised before rendering as HTML or Markdown (no raw HTML, no `javascript:` links, image URLs limited to avoid data exfiltration through image requests).
- AI-OUT-02 Model output is never placed directly into SQL, shell commands, file paths, code `eval`, templates or HTTP requests. Structured outputs are parsed and validated against a schema.
- AI-OUT-03 Generated code, formulas or queries are not executed without sandboxing and review.
- AI-OUT-04 Outputs that users may rely on (summaries of contracts, numbers, advice) state that they are AI-generated and may be wrong, and link to sources where possible (LLM09 misinformation).

## Tools, agents and excessive agency (LLM06, Agentic Top 10)
- AI-AGT-01 Each tool is listed with what it can do. Tools follow least privilege: narrow functions, the current user's permissions, tenant-scoped.
- AI-AGT-02 Destructive, financial, external-communication and permission-changing actions require explicit human confirmation showing exactly what will happen.
- AI-AGT-03 Tool arguments chosen by the model are validated in code (IDs belong to the user's tenant, URLs are on an allow-list to prevent SSRF, amounts are within limits).
- AI-AGT-04 Agents have step, time and cost limits; loops are detected and stopped.
- AI-AGT-05 Every tool call is logged with user, tenant, arguments and result, so actions can be audited and undone.
- AI-AGT-06 Third-party tools, MCP servers or plugins the agent can use are reviewed, pinned and trusted; tool descriptions from outside sources are treated as untrusted input.
- AI-AGT-07 Agent identities and credentials are separate from human users' credentials, short-lived, and revocable.

## System prompts (LLM07)
- AI-SYS-01 System prompts contain no secrets, credentials or information that would cause harm if revealed; the team assumes the prompt can be extracted.
- AI-SYS-02 Rules that matter (limits, permissions, pricing) are enforced in code, not only described in the system prompt.

## Supply chain and models (LLM03, LLM04)
- AI-SUP-01 Model providers, SDKs and AI libraries are from trusted sources and kept updated; self-hosted model files come from verified sources (checksums, safe formats such as safetensors).
- AI-SUP-02 Fine-tuning or RAG source data is controlled; users cannot inject content into shared knowledge bases that others will retrieve without moderation (data poisoning).

## Cost and availability (LLM10 unbounded consumption)
- AI-CST-01 Per-user and per-tenant rate limits and monthly usage caps exist on AI features; plan limits are enforced on the server.
- AI-CST-02 Input size and output tokens are limited; very long documents are chunked with limits.
- AI-CST-03 Spend alerts exist with the provider and in the app; a kill switch can disable a feature quickly.
- AI-CST-04 Provider outages and rate-limit errors are handled (timeouts, retries with backoff, fallback model or a clear message).

## Provider settings, logging and privacy
- AI-PRV-01 Provider data settings match what customers were told: no training on customer data, retention period (zero data retention where promised), processing region.
- AI-PRV-02 Prompts and responses stored for debugging or analytics have a retention limit, access control, and personal-data protection; they are covered by data export and deletion.
- AI-PRV-03 The AI provider is on the subprocessors list and in the privacy policy.

## Quality and safety evaluation
- AI-EVL-01 Key AI tasks have an evaluation set (examples with expected results) that runs before model or prompt changes.
- AI-EVL-02 Harmful or off-topic use is handled (moderation, topic limits) proportionate to the audience.
- AI-EVL-03 Users can report bad answers, and reports are reviewed.

## Transparency and law
- AI-LAW-01 Where the EU AI Act applies, users are told when they interact with an AI system (chatbots, voice agents, AI agents contacting people) unless it is obvious, and AI-generated or manipulated content is labelled as required by Article 50. New systems must comply from launch; systems already on the market before 2 August 2026 had until 2 December 2026.
- AI-LAW-02 The product is checked against the AI Act's prohibited practices and high-risk categories (for example AI in hiring, credit scoring, education, essential services). High-risk use needs a legal review.
- AI-LAW-03 Customer contracts and terms describe AI features, data use and limitations.

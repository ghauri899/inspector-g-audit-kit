# Data privacy checklist
Mark every item PASS / FAIL / POSSIBLE / NOT APPLICABLE / COULD NOT CHECK.
Sources: GDPR (Arts. 5, 6, 7, 15-22, 25, 28, 30, 32-34, 44-49), UK GDPR, CCPA/CPRA, OWASP Top 10 Privacy Risks v2.0, ISO/IEC 27701. This is a technical review, not legal advice.

## Inventory and purpose
- PRIV-INV-01 A data inventory exists (or was built during this audit) listing every kind of personal data, where it is stored, why, who accesses it, how long it is kept and how it is deleted.
- PRIV-INV-02 Special-category or high-risk data (health, biometrics, government IDs, precise location, financial account data, children's data) is identified and has extra protection.
- PRIV-INV-03 Each kind of data has a stated purpose; data is not reused for unrelated purposes (for example, product analytics or AI training) without a basis and disclosure.
- PRIV-INV-04 A record of processing activities (GDPR Art. 30) exists if required.

## Collection and minimisation
- PRIV-MIN-01 Forms and APIs collect only fields that are needed. Optional fields are marked optional.
- PRIV-MIN-02 APIs and pages return only the personal fields the caller needs (no full user objects with phone, address, IP, internal notes).
- PRIV-MIN-03 IP addresses, device IDs and user agents are kept only as long as needed, or truncated.
- PRIV-MIN-04 Free-text fields (notes, support tickets, chat, AI prompts) are recognised as places where users put sensitive data.

## Consent, cookies and tracking
- PRIV-CON-01 Where consent is the legal basis (marketing emails, non-essential cookies, tracking), it is opt-in, specific, recorded with time and version, and as easy to withdraw as to give.
- PRIV-CON-02 Non-essential cookies and trackers do not load before consent where required; withdrawal stops them. Global Privacy Control and "do not sell or share" choices are honoured where required.
- PRIV-CON-03 Marketing emails have a working one-click unsubscribe; transactional emails do not carry marketing without consent.
- PRIV-CON-04 Children: if the service could be used by children, age rules (COPPA, GDPR Art. 8, UK Children's Code) are considered.

## Storage and security of personal data
- PRIV-SEC-01 Personal data is encrypted in transit everywhere, including internal service calls and database connections.
- PRIV-SEC-02 Encryption at rest for databases, file storage and backups. High-risk fields (government IDs, bank details, health data, tokens) have field-level encryption or tokenisation with keys managed separately.
- PRIV-SEC-03 Staff access to customer personal data is limited by role, needs a reason for sensitive access, and is logged. Support "view as customer" tools are audited.
- PRIV-SEC-04 Personal data (emails, names, addresses, phone numbers, request bodies with personal data) is not in logs, error trackers, analytics events, URLs or query strings; logging libraries have redaction configured. (Secrets in logs: appsec-audit LOGG-02.)
- PRIV-SEC-05 Production personal data is not copied into development, staging, preview or local environments, or it is masked or synthetic first. Database dumps are not shared in chat tools or tickets.
- PRIV-SEC-06 Exports, reports and files with personal data are stored with expiry, access control and private links (no public buckets, no guessable URLs).
- PRIV-SEC-07 Search indexes, caches, queues, data warehouses and AI vector stores holding personal data have the same protection and tenant isolation as the main database.

## Retention and deletion
- PRIV-DEL-01 Retention periods are defined for each kind of data and enforced by code or scheduled jobs (not by hope).
- PRIV-DEL-02 Account and workspace deletion removes or anonymises personal data in every store from the inventory: database tables (including soft-deleted rows), file storage, search indexes, caches, analytics, email and CRM tools, data warehouse, AI vector stores, and third parties via their APIs.
- PRIV-DEL-03 Backups: deleted data expires from backups within a stated period, and restoring a backup does not bring deleted users back into live systems silently.
- PRIV-DEL-04 Logs containing personal data have a retention limit.
- PRIV-DEL-05 When a customer (tenant) ends its contract, its data is returned and then deleted within the time promised in the DPA, and this is tested.
- PRIV-DEL-06 Anonymisation is real: data called "anonymised" cannot be easily re-linked to people (hashing an email is pseudonymisation, not anonymisation).

## Rights of individuals
- PRIV-DSR-01 Access and portability: a user or the customer admin can export a person's data in a machine-readable format, covering all stores in the inventory.
- PRIV-DSR-02 Correction: users can fix their profile data; admins can fix data on request.
- PRIV-DSR-03 Deletion requests are handled within legal deadlines (GDPR: one month) with a tracked process.
- PRIV-DSR-04 Objection and restriction (stop processing for marketing or analytics) are possible.
- PRIV-DSR-05 Requests are verified so an attacker cannot get or delete someone else's data by asking.
- PRIV-DSR-06 For B2B: the product gives customer admins the tools to answer their own users' requests (the SaaS is usually the processor).

## Third parties and transfers
- PRIV-3P-01 Every third party that receives personal data in code (email, SMS, analytics, error tracking, session replay, support chat, payment, AI providers, data enrichment) is on the published subprocessors list, with a DPA.
- PRIV-3P-02 Data sent to each third party is minimised (for example, error trackers do not get request bodies; AI providers do not get more customer data than needed).
- PRIV-3P-03 AI and LLM providers are configured not to train on or retain customer data beyond what the contract and privacy policy say (zero data retention where promised).
- PRIV-3P-04 Cross-border transfers (for example EU to US) have a mechanism (EU-US Data Privacy Framework certification, Standard Contractual Clauses) and data residency promises to customers are true in the code and infrastructure (region settings of databases, backups, logs, AI calls, CDNs).
- PRIV-3P-05 Webhooks and integrations that send personal data to customer-configured endpoints use HTTPS and signatures, and send only needed fields.

## Transparency
- PRIV-TRN-01 The privacy policy matches what the code does (data collected, purposes, third parties, retention, transfers, AI use).
- PRIV-TRN-02 Users are told at collection time about non-obvious uses (for example "your messages are processed by an AI provider").
- PRIV-TRN-03 Customer-facing DPA terms (deletion timelines, breach notice timelines, subprocessor notice) are achievable with current systems.

## Breach readiness
- PRIV-BRE-01 Logging and alerting can show what personal data was accessed and by whom, so the scope of a breach can be measured.
- PRIV-BRE-02 A breach response process exists with owners, and can meet notice deadlines (GDPR: supervisory authority within 72 hours; customers per DPA, often sooner).
- PRIV-BRE-03 Contact details of customers' security and privacy contacts are kept current.

## Privacy by design
- PRIV-PBD-01 Defaults are privacy-friendly (profiles private by default, sharing off by default, minimal tracking).
- PRIV-PBD-02 New features that process personal data at scale or in new ways have a privacy review or DPIA (GDPR Art. 35) when required.

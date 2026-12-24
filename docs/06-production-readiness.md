# Production readiness

> **AI QA Assistant docs:** [01 Business case](01-business-case.md) · [02 Problems & solutions](02-user-problems-and-solutions.md) · [03 Personas & interviews](03-user-personas-and-interview-guide.md) · [04 Product requirements](04-product-requirements.md) · [05 Architecture](05-architecture.md) · [06 Production readiness](06-production-readiness.md) · [07 Security & compliance](07-security-and-compliance.md) · [08 Evaluation plan](08-evaluation-plan.md) · [09 Demo script](09-demo-script.md) · [10 Decisions](10-decisions.md)


Divya flagged this VERY IMPORTANT (2026-12-23). Rule: tick with evidence
or mark N/A with reason; never silently skip security/data items.
Nothing is live yet, so every item below is currently TODO for Week 5
unless marked starter-done.

## Starter-done (evidence in repo)
- [x] Unit tests + demo + eval smoke script run green, no installs
- [x] Human approval gate enforced in code + tests
- [x] Input caps, PII/injection flags, CSV formula neutralisation
- [x] Secrets hygiene: .gitignore + .env.example names only
- [x] README/docs, synthetic-data + no-HIPAA-claim statements

## Week 5 gate (before any public link)
Build/test: CI green; staging/preview; rollback tested; devices + slow
network; 404/500/empty/loading states; accessibility check.
Security/privacy: auth on every endpoint (endpoint test list); RLS proof
(user A cannot read user B); dependency audit; secrets scan; rate limits
+ quotas; privacy/terms pages; account/data deletion; CORS allowlist.
Data/ops: backup export + restore tested; spend caps $0 + alerts;
error/uptime/latency monitoring with one real test alert received;
structured logs without requirement text; health endpoint.
AI-specific: golden eval report; injection case passing; provider-kill
drill; token/cost per request tracked; quota-exhausted UI state.

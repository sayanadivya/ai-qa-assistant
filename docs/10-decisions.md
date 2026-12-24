# Decisions

> **AI QA Assistant docs:** [01 Business case](01-business-case.md) · [02 Problems & solutions](02-user-problems-and-solutions.md) · [03 Personas & interviews](03-user-personas-and-interview-guide.md) · [04 Product requirements](04-product-requirements.md) · [05 Architecture](05-architecture.md) · [06 Production readiness](06-production-readiness.md) · [07 Security & compliance](07-security-and-compliance.md) · [08 Evaluation plan](08-evaluation-plan.md) · [09 Demo script](09-demo-script.md) · [10 Decisions](10-decisions.md)


## Recorded
- Portfolio-first, not selling (Divya, 2026-12-23).
- FDE explored privately; no public FDE wording yet (Divya, 2026-12-23).
- Synthetic data only; employer-IP separation; original code only.
- Human approval + merge gates; production readiness is a hard gate.
- Router narrowed to Groq -> Workers AI first [RECOMMENDATION in
  portfolio research; confirm Week 1]. Branded Jira/TestRail CSVs,
  uploads, user RAG corpus, agents, billing: deferred/out of v1.
- Cut order if a week slips: branded exports -> generate-more-for-gaps
  -> LLM-judge sampling -> dashboard polish -> HF final project ->
  shrink RAG corpus -> course completion. Never cut schema validation,
  human gate, golden eval, auth/rate limits, deploy proof, case study.

## Pending for Divya (Monday laptop session)
1. Language ADR: TypeScript product + Python evals (recommended) vs
   Python/FastAPI product. Starter core does not lock this in.
2. Harness (OpenCode recommended) + single Week 1 provider (Groq rec.).
3. Repo name, public vs private start, employer side-project policy.
4. Cert-first vs build-first; Dec 31/Jan 1 availability; laptop specs.
5. Existing GitHub/HF/LinkedIn Premium accounts; $0 Week 1 ceiling.
6. Public signup vs gated demo; shareable framework metrics (none assumed).

## Saved-concepts pass (2026-12-24)
- See `saved-concepts-applied-2026-12-24.md` in this folder. Pending Divya: harness/provider, demo openness, build-in-public cadence. No installs/signups from saved reels without license/terms check + approval.

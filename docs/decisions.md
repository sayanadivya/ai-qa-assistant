# Decisions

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

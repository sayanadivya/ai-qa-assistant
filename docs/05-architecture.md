# Architecture

> **AI QA Assistant docs:** [01 Business case](01-business-case.md) · [02 Problems & solutions](02-user-problems-and-solutions.md) · [03 Personas & interviews](03-user-personas-and-interview-guide.md) · [04 Product requirements](04-product-requirements.md) · [05 Architecture](05-architecture.md) · [06 Production readiness](06-production-readiness.md) · [07 Security & compliance](07-security-and-compliance.md) · [08 Evaluation plan](08-evaluation-plan.md) · [09 Demo script](09-demo-script.md) · [10 Decisions](10-decisions.md)


Status: starter core built; production shape is a research recommendation,
not built. Labels: [FACT] from saved research files dated 2026-12-23/24,
[RECOMMENDATION] judgement, [PLACEHOLDER] unknown for Divya.

**Full design: [technical-architecture.md](technical-architecture.md)**
— component/data-flow/sequence diagrams, proposed Postgres
schema (Supabase over D1), REST API contracts on the `aiqa/v1/*` schema
IDs, ADR table per tool/service with alternatives/cost/reversibility,
dev standards, observability, zero-loose-ends security checklist
(closed-now vs gated-with-trigger), deployment phases, scaling triggers,
failure modes. This page stays the one-screen summary. Every
recommendation there is pending the owner's approval for signup/spend/publish
and the final language choice.

## Today (starter)
Python stdlib package `src/aiqa`: validation -> mock generation ->
coverage/score -> approval gate -> CSV/YAML export. Contracts in
`schemas/` (JSON Schema draft 2020-12). No network, no key, no deps.

## Planned MVP [RECOMMENDATION]
- UI: Cloudflare Pages (React+TS+Vite). API: Cloudflare Worker (TS):
  JWT auth check, rate limit, validation, LLM routing, scoring.
- Data/auth: Supabase Postgres + pgvector + Auth, RLS per user,
  service-role key server-only. Free tier pauses after ~1 week idle
  [FACT, research] -> keep-alive + weekly export/restore test.
- Router: Groq primary -> Workers AI fallback -> deterministic mock
  final fallback, always labelled (narrowed from 4 lanes; add lanes only
  on evidence). Cache by input hash + prompt version.
  Temperature 0-0.2. One repair retry, then graceful failure.
- RAG (Week 3): synthetic sample corpus only, top-k<=5, citations
  validated server-side; weak retrieval says so, never invents policy.
- Observability: Langfuse traces (prompt version/model/tokens/latency),
  Sentry errors, UptimeRobot health + keep-alive, structured logs that
  never contain requirement text by default.
- CI: unit+schema every PR; eval subset on prompt/schema change;
  human merge gate always.

## ADRs (from blueprint; ADR-1 pending Divya confirmation)
1. TypeScript product + Python evals [RECOMMENDATION, reversible: schemas
   are language-neutral]. 2. Schema-first output, always re-validate.
3. Provider abstraction day one. 4. Human approval before export.
5. Synthetic data only. 6. Deterministic scoring before LLM-judge.
7. Repo visibility: [PLACEHOLDER] public vs private start is the owner's call
   (blueprint assumed public; week-1 pack recommends deciding explicitly).
8. No agents/tool-calling in v1. 9. Cache by hash+prompt version.
10. Own YAML schema `aiqa.playwright-plan/v1`.

## Failure design
Provider 429/down -> fallback, cache, graceful quota state. Bad output ->
quarantine, never export silently. Injection -> requirement is data,
delimited, no tools, schema constrains output. Cost -> no card where
avoidable, $0 spend caps, per-user + global daily caps. Data loss ->
weekly export + tested restore. Rollback -> previous Pages/Worker deploy
+ prompt version pinning, tested once in Week 5.


## Automated test generation
After a reviewer approves test cases, the next step generates automated tests for the approved cases only. The user selects Selenium .NET (C#) or Playwright YAML, downloads an individual script per approved case, or downloads a full repo zip with setup README. Starter repos for both frameworks are in `starters/` and linked from the UI as prerequisites.


## Current flow
Requirement -> test cases -> coverage/duplicate score -> approval -> Selenium .NET/Playwright YAML automated scripts -> script/repo zip download -> demo run results -> Jira/Azure export. Architecture: Cloudflare Pages/Functions, Groq, Supabase, PostHog, logs/evals/alerts/monitoring.

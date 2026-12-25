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

## Recommended decisions from technical architecture (2026-12-24, pending Divya)
Full rationale/reversibility: `technical-architecture.md` §7 + §13.
Divya said "Make bestest decision Tim" — these are Tim's single
recommendations; signup/spend/publish/final language still need her approval.
1. Language: TypeScript product + Python evals (reversible until Week 2 build).
2. Hosting/API: Cloudflare Pages + Workers. Rejected: Vercel Hobby and
   GitHub Pages (non-commercial traps), Netlify = fallback host only.
3. Database/auth: Supabase Postgres + Auth + RLS over Cloudflare D1
   (bundled auth/RLS; pause risk mitigated by keep-alive + weekly
   export/tested restore).
4. LLM router: Groq -> Workers AI -> labelled deterministic mock;
   Workers AI/Langfuse/UptimeRobot free limits unverified — verify at
   signup, no numbers assumed.
5. PostHog (Phase 1), Sentry + Resend + UptimeRobot (Phase 4), Langfuse
   (Phase 3) — accounts only when their phase starts, no card anywhere.
6. API: REST /v1 on existing aiqa/v1/* schema IDs, Supabase JWT auth,
   per-user 5 generations/day beta cap, idempotency keys, approval-gated
   exports (403 without approval).
7. Beta: invite-only, synthetic-only; public signup is a separate decision.
8. Security: zero-loose-ends checklist (technical-architecture.md §9.3) —
   S1-S17 closed now with evidence, S18-S30 gated with trigger/owner/
   verification. Nothing vague.

## Approved by Divya (2026-12-24 evening, Monday setup finished early)
1. Working name kept: AI QA Assistant (final name check later).
2. Language: TypeScript product + Python evals.
3. Database/auth: Supabase Postgres + Auth + RLS over D1.
4. Beta: invite-only, synthetic data only.
5. Public sees demo app only (paste/upload -> generate -> approval ->
   CSV export); product/admin internal only (internal-access-plan.md).
6. Cloudflare Pages live: https://ai-qa-assistant.pages.dev/
   (account sayanadivya@gmail.com, no card, GitHub access only this repo).
7. Groq, Supabase, PostHog free accounts approved to create, no card,
   keys to vault only. Sentry/Resend wait for Phase 4.
8. Employer side-project policy: still to confirm before public launch.

## Setup evidence (2026-12-24)
- Groq free account created: sayanadivya@gmail.com, org Personal,
  Default Project, no card. API key not created yet (one-time display,
  needs secure vault storage step). Free limits seen in console:
  gpt-oss-120b/20b and qwen3.8-27b: 10 RPM, 100 RPD, 8K TPM, 200K TPD.
- Supabase free org Divya, project ai-qa-assistant, us-east-1, Healthy,
  no card. DB password set by Divya herself, not recorded here.
  Project ref recorded in internal notes only, keys not in repo/chat.
- PostHog free US account, org/project ai-qa-assistant, no card.
  Product Analytics only; Session Replay declined; autocapture/
  heatmaps/session recording off. Counts only, never requirement text.
  Project key exists in PostHog settings, not in repo/chat.
- Remaining setup: Cloudflare 2FA (Divya authenticator), Groq API key
  secure storage, employer policy before public launch.
- Cloudflare 2FA enabled by Divya 2026-12-24; backup codes saved by her
  in Google Password Manager note (values never in repo/chat records).
- Groq API key ai-qa-assistant created and stored in Muse secure vault
  2026-12-24; value not in repo/chat. Monday setup complete except
  employer policy before public launch.

- Backend live 2026-12-24: Cloudflare Pages Function POST /api/generate
  calls Groq (openai/gpt-oss-20b) with GROQ_API_KEY secret added by
  Divya in Cloudflare; verified live returning typed cases. Local mock
  fallback remains. Next: Supabase login/save, admin, PostHog counts.

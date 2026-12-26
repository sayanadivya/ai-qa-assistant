# Changelog

## 2026-12-24 (Monday setup approved)
- Divya approved defaults: working name, TypeScript + Python evals,
  Supabase, invite-only synthetic beta, Groq/Supabase/PostHog free
  accounts, no card, keys vault only. Recorded in docs/10-decisions.md.

## 2026-12-24 (paste or upload)
- Demo app accepts paste or multiple-file upload (.xlsx, .docx, .csv,
  .txt, max 10 files/5MB each), parsed locally in browser, extracted
  lines shown for review before Generate. CSV export kept; no .xlsx
  export yet per Divya.

## 2026-12-24 (internal-only admin/product)
- Public site is demo app only + noindex/robots. Added
  docs/internal-access-plan.md: private repo/docs, future /admin
  behind Cloudflare Access allowlist Divya only, RLS, private
  dashboards, secrets/audit rules.

## 2026-12-24 (app-only live page)
- Live site/index.html is now only the demo app (requirement -> cases ->
  coverage -> approval -> export), no landing/marketing sections, per
  Divya feedback. Full overview stays in docs/overview.html.

## 2026-12-24 (Cloudflare Phase 1 prep)
- Added dedicated `site/` deploy folder: `site/index.html` (copy of
  docs/overview.html) + `site/_headers` security headers. Cloudflare
  Pages must publish `site` only, never `docs/`. Deployed 2026-12-24 to https://ai-qa-assistant.pages.dev/ (Cloudflare Pages, output `site`,
  GitHub access only this repo, no card). PostHog pending.

## 2026-12-24 (human language; mandatory labels only)
- Added docs/human-language-policy.md; README/landing copy reworded plainly.
  Product working name and accurate technical terms kept.
## 2026-12-24 (technical architecture deep-dive)
- Added `docs/technical-architecture.md`: FACT/RECOMMENDATION/DECISION
  PENDING DIVYA labels; component + data-flow + sequence Mermaid;
  current in-memory/file model; proposed Supabase Postgres schema SQL
  (users, requirements, generations, test_cases, approvals, exports,
  eval_runs, audit_events, RLS) with Supabase-over-D1 decision; REST API
  contracts on existing aiqa/v1/* schema IDs (errors, JWT auth, rate
  limits, idempotency); ADR table per tool/service (TS vs Python,
  Cloudflare Pages/Workers, Groq->Workers AI->mock, PostHog/Sentry/
  Resend/Langfuse/UptimeRobot, rejected Vercel Hobby/GitHub Pages/
  Netlify-as-primary) with alternatives/cost/free limits from the
  free-stack doc only; dev standards, logging/observability, deployment
  phases, scaling triggers, failure modes.
- Zero-loose-ends security checklist (§9.3): S1-S17 closed now with
  evidence (secret scan 54 tracked files/0 hits, .gitignore, gate/CSV/
  PII/injection tests, demo has no external assets), S18-S30 gated with
  exact trigger/owner/verification. SECURITY.md points to it.
- One recommended decision per choice with rationale + reversibility;
  signup/spend/publish/final language remain pending Divya.
- Docs 05 (summary + link, router line aligned), 10 (recommended
  decisions pending), README, SKILLS updated. Nothing signed up for,
  spent, deployed, or published.
## 2026-12-24 (free-stack plan + landing/demo)
- Direction update: real outside product, entirely on free tiers (record in
  docs/10-decisions.md Monday; supersedes portfolio-first framing).
- Added `docs/free-stack-and-deployment-plan.md`: verified Dec 2026 free
  tiers with official URLs (Cloudflare Pages/Workers/D1, GitHub Pages,
  Vercel, Netlify, Supabase, Groq, Sentry, PostHog, Resend, Hugging Face),
  commercial-use trap, phased plan, $0 guardrails, upgrade triggers,
  Monday signup steps. Facts/estimates/recommendations labelled.
- Beautified `docs/overview.html` into a standalone product landing page
  with an interactive synthetic demo in-browser (requirement -> typed
  cases -> coverage/gaps -> named-reviewer approval -> CSV/YAML export
  download; mock generator, no backend, no external assets, labelled demo).
- README/SKILLS link both. Nothing deployed, published, or signed up for.
## 2026-12-24 (research update + overview)
- Added `docs/research-update-2026-12-24.md`: Dec 23–24 research/work
  summary, free-cert findings, OpenCode/Groq recommendation (labelled),
  portfolio MVP scope, next steps, Monday Dec 28 Surface Pro 7 setup
  checklist, open decisions.
- Added standalone `docs/overview.html` (inline CSS, no external assets).
- README/SKILLS link both; relative links cross-checked.

## 2026-12-24 (README + SKILLS)
- README start-here index; added SKILLS.md (skills/workflows/agent loop/hard rules).


## 0.1.0 — 2026-12-24 (starter base, pre-Week-1)
- Language-neutral JSON Schemas (requirement, test case, generation,
  coverage report, approval).
- Stdlib-only Python core: validation, PII/injection flags, deterministic
  quality score, coverage gaps, mock LLM, pipeline, golden-set scoring.
- Human approval gate enforced in code; CSV (formula-neutralised) and
  Playwright YAML plan (`aiqa.playwright-plan/v1`) exporters.
- 8 original synthetic golden items incl. prompt-injection + ambiguous.
- 13 unit tests passing; demo + eval scripts run with no key/installs.
- Docs: architecture, production readiness, security/privacy, eval plan,
  demo outline, licenses/IP checklist, decisions/ADRs.
- No accounts, keys, installs, deployment, or publishing. Local git only.
- 2026-12-24: Documents reorganized 01–10 in repo only (business case, problems/solutions, personas/interviews, requirements added; licenses merged into 07).

## 2026-12-24 (backend start)
- Cloudflare Pages Function POST /api/generate added: Groq real
  generation when GROQ_API_KEY secret set in Cloudflare, local mock
  fallback otherwise. Synthetic-only validation, size caps.
- GROQ_API_KEY secret added in Cloudflare by Divya 2026-12-24;
  redeploy triggered by this commit.
- Admin docs live at /admin, password-gated (ADMIN_PASSWORD secret set by Divya 2026-12-24).

- Automated tests after approval: Selenium .NET / Playwright YAML scripts, repo zip, starter repos.


## Current flow
Requirement -> test cases -> coverage/duplicate score -> approval -> Selenium .NET/Playwright YAML automated scripts -> script/repo zip download -> demo run results -> Jira/Azure export. Architecture: Cloudflare Pages/Functions, Groq, Supabase, PostHog, logs/evals/alerts/monitoring.

# AI QA Assistant (working name — Divya can rename)

A test-design tool that drafts cases for human review. **Direction:** a real
product for outside users, run entirely on free tiers (see
[free-stack plan](docs/free-stack-and-deployment-plan.md)); this supersedes
the earlier portfolio-first framing — record it in `docs/10-decisions.md`
live. Status: **live demo app with real Groq generation** at https://ai-qa-assistant.pages.dev/ (app only, noindex). Nothing here
is deployed, published, or connected to any account. No API keys exist yet.
Private repo: `sayanadivya/ai-qa-assistant` (personal project #1, QA-specific;
project #2 is clinic-ops-copilot).

**Start here:** [Overview / landing + interactive demo](docs/overview.html) · deploy copy: `site/index.html` (Cloudflare Pages output: `site`) · **Live demo app only:** https://ai-qa-assistant.pages.dev/ · internal/admin plan: `docs/internal-access-plan.md` ·
[Free-stack & deployment plan](docs/free-stack-and-deployment-plan.md) ·
[Technical architecture](docs/technical-architecture.md) ·
[Research update](docs/research-update-2026-12-24.md) ·
[SKILLS.md](SKILLS.md) (skills/workflows/agents + hard rules) ·
[AGENTS.md](AGENTS.md) · [CONTRIBUTING.md](CONTRIBUTING.md) ·
[CHANGELOG.md](CHANGELOG.md)

## The MVP loop

Synthetic requirement → schema-valid typed test cases (positive / negative /
edge / boundary) mapped to numbered requirement lines → coverage gaps +
transparent deterministic quality score → **human approve gate** → export
approved cases only (CSV + Playwright YAML plan).

Differentiator (from research): *auditable test design, not autonomous
testing*. Never claim: fully autonomous, self-healing, complete coverage,
or HIPAA compliance.

## What runs today (no installs, no key, $0)

Requires Python 3.10+ standard library only.

```bash
python3 -m unittest discover -s tests -v   # 13 tests
python3 scripts/demo.py                    # full loop, mock LLM
python3 scripts/run_evals.py               # starter golden-set smoke score
```

The demo uses a deterministic **mock LLM** and a clearly labelled synthetic
demo reviewer. It proves pipeline shape and the approval gate — it does
**not** prove generation quality. Sample outputs land in `examples/`.

## Architecture

```mermaid
flowchart LR
  R[Synthetic requirement] --> V[Validate + scan<br/>PII / injection flags]
  V --> G[Generate typed cases<br/>Groq live, mock fallback]
  G --> S[Coverage map + gaps<br/>deterministic quality score]
  S --> H{Human review<br/>approve / reject}
  H -->|approved only| E[Export CSV +<br/>Playwright YAML plan]
  H -->|no approval| X[Export refused in code]
```

Planned production shape (research recommendation, **not built yet**):
Cloudflare Pages UI + Workers API (TypeScript), Supabase Postgres/pgvector/
Auth with RLS, Groq primary → Workers AI → labelled mock fallback router,
Langfuse traces, Sentry + UptimeRobot. Free tiers only; recheck
limits/terms at signup. Full design — diagrams, DB schema, API contracts,
ADR table, zero-loose-ends security checklist — in
[docs/technical-architecture.md](docs/technical-architecture.md)
(recommendations pending Divya's approval for signup/spend/publish/language).

## Stack decision — recommendation, reversible

**[RECOMMENDATION]** TypeScript for the product
(UI + Worker + Playwright, Workers-native) with Python for eval/CLI scripts.
That is why this starter core is Python stdlib: it is the eval lane, runs
anywhere with zero installs, and every contract lives in language-neutral
JSON Schema under `schemas/`, so porting the core to TypeScript later is a
rewrite of ~400 lines against the same schemas, tests, and golden set —
not a redesign. Alternative considered: Python/FastAPI product on Render
(documented fallback; free tier cold-starts ~1 min). Do not build both.

## Repo map

| Path | What |
|---|---|
| `schemas/` | Language-neutral JSON Schemas: requirement, test case, generation, coverage report, approval |
| `src/aiqa/` | Stdlib core: validation, scoring, exporters (approval gate), mock LLM, pipeline, evals |
| `tests/` | unittest suite (gate, escaping, injection/PII flags, golden set) |
| `scripts/` | `demo.py` (full loop), `run_evals.py` (golden smoke score) |
| `evals/golden/` | 8 original synthetic starter items (target: 24 by Week 4), incl. prompt-injection + ambiguous cases |
| `prompts/` | Versioned minimal-token prompt templates |
| `docs/` | Documents 01–10 (in this repo only), see below |
| `examples/` | Generated sample CSV/YAML/run JSON (synthetic) |

## Documents (in this repo only)

1. [01 Business case](docs/01-business-case.md)
2. [02 User problems and solutions](docs/02-user-problems-and-solutions.md)
3. [03 User personas and interview guide](docs/03-user-personas-and-interview-guide.md)
4. [04 Product requirements](docs/04-product-requirements.md)
5. [05 Architecture](docs/05-architecture.md)
6. [06 Production readiness](docs/06-production-readiness.md)
7. [07 Security and compliance](docs/07-security-and-compliance.md)
8. [08 Evaluation plan](docs/08-evaluation-plan.md)
9. [09 Demo script](docs/09-demo-script.md)
10. [10 Decisions](docs/10-decisions.md)

Plus: [Technical architecture](docs/technical-architecture.md)
(component/data-flow/sequence diagrams, proposed Supabase Postgres schema,
REST API contracts, per-tool ADR table, dev standards,
zero-loose-ends security checklist, scaling triggers, failure modes),
[Free-stack & deployment plan](docs/free-stack-and-deployment-plan.md)
(verified Dec 2026 free tiers, commercial-use trap, phases, $0 guardrails,
upgrade triggers, account setup), [Research update](docs/research-update-2026-12-24.md)
(summary, laptop setup, open decisions) and the
standalone [overview page](docs/overview.html) — product landing with an
interactive synthetic demo (requirement → cases → coverage → approval →
export, mock generator in-browser; open it in a browser, no external
assets, no backend).

## Week 1–6 roadmap (Dec 28, 2026 – Feb 7, 2027, 5–7 h/week)

1. **Foundations:** name/IP check, language ADR, repo hygiene, one real
   provider structured-JSON call (Groq recommended), cert if it fits.
2. **Core loop:** `/generate` behind auth, router + fallback, schema
   validation + 1 repair retry, minimal UI, Workers CPU spike test.
3. **RAG + gate + exports:** synthetic corpus with citations, coverage UI,
   approve/edit, CSV/YAML export.
4. **Evals:** golden set to 24, scoring, traces, injection tests,
   prompt v1→v2 before/after report, CI gate.
5. **Deploy:** live URL, auth/RLS proof, rate limits, alerts, backup +
   tested restore, rollback + provider-kill drills.
6. **Package:** monitoring view, case study, 2-min demo, resume/LinkedIn
   bullets from eval numbers only. No public FDE wording until Divya approves.

Cut order and non-goals are in `docs/10-decisions.md`. Never cut: schema
validation, human gate, golden eval, auth/rate limits, deploy proof.

## Setup status

1. Confirm laptop OS/tools, employer side-project policy, repo name and
   public-vs-private start (decisions below).
2. Clone/copy this repo; run tests + demo above; confirm green.
3. Divya creates accounts herself, keys to secure vault only — Week 1:
   GitHub + one LLM provider (Groq recommended). Defer Cloudflare/Supabase/
   Langfuse/Sentry until the week each is first used.
4. Copy `.env.example` to `.env` locally (gitignored); never commit keys.
5. Record decisions in `docs/10-decisions.md` before writing product code.

## Safety / IP rules (hard rules)

- **Synthetic data only**, always, on every tier. No real patient, customer,
  or employer data in prompts, code, logs, or screenshots. Healthcare angle
  uses fictional scheduling-style requirements only.
- **Employer-IP separation:** zero employer code, YAML flows, selectors,
  data, names, or metrics in this repo or its history.
- **Original code/content only.** Competitors/creators are pattern reference,
  never copied UI, copy, branding, or schemas. Own YAML schema:
  `aiqa.playwright-plan/v1` (no official Playwright YAML standard exists).
- **License-check every** tool/library/skill/model before install; record in
  `docs/07-security-and-compliance.md`. Unknown/no license = do not use. Copyleft (GPL/AGPL)
  code is never copied in without legal review.
- **Human gates:** no auto-merge, no export-as-approved without a named
  reviewer + timestamp, no deploy/spend/message without Divya's approval.
- Product name needs web/USPTO/GitHub/npm/domain/handle checks before any
  public launch. "AI QA Assistant" is a descriptive working name only.

## Next decisions for Divya

1. Language: TypeScript product + Python evals (recommended) vs Python product.
2. Single Week 1 provider (Groq recommended) and harness (OpenCode recommended).
3. Repo name; public vs private start; employer policy constraints.
4. Cert-first vs build-first if Week 1 is ~5 h; Dec 31/Jan 1 availability.
5. Public demo signup vs gated demo account (Week 5 decision, note now).
6. Framework metrics she can share (none assumed anywhere in this repo).

## License

Private/proprietary until Divya decides (see `LICENSE`). Research suggested
MIT for a public portfolio repo; that switch is her explicit decision,
after the name/IP checklist in `docs/07-security-and-compliance.md`.

## Security
- [SECURITY.md](SECURITY.md) — rules: no secrets/PHI in repo or logs, human approval gate, synthetic-only on free tiers.
- [Security audit](docs/security-audit-2026-12-24.md) — findings, fixes, loose ends.

## Saved concepts applied
- [Saved concepts — considered & applied](docs/saved-concepts-applied-2026-12-24.md) — every saved reel/video concept reviewed, original adaptations only, rejected items listed.

Human language: [docs/human-language-policy.md](docs/human-language-policy.md) — mandatory labels only, plain wording elsewhere.
## Links
- Portfolio: https://sayanadivya.pages.dev
- AI QA live: https://ai-qa-assistant.pages.dev · admin: https://ai-qa-assistant.pages.dev/admin
- Clinic live: https://clinic-ops-copilot.pages.dev · admin: https://clinic-ops-copilot.pages.dev/admin


## Automated test generation
After a reviewer approves test cases, the next step generates automated tests for the approved cases only. The user selects Selenium .NET (C#) or Playwright YAML, downloads an individual script per approved case, or downloads a full repo zip with setup README. Starter repos for both frameworks are in `starters/` and linked from the UI as prerequisites.

Runnable scripts use the app URL and synthetic test data entered in the UI. Demo run results and Jira/Azure DevOps CSV export are available after approval.
Coverage score shows types covered, duplicates, approved count.


## Current flow
Requirement -> test cases -> coverage/duplicate score -> approval -> Selenium .NET/Playwright YAML automated scripts -> script/repo zip download -> demo run results -> Jira/Azure export. Architecture: Cloudflare Pages/Functions, Groq, Supabase, PostHog, logs/evals/alerts/monitoring.

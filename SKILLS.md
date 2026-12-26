# SKILLS.md — AI QA Assistant skills, workflows, and agents

How work gets done in this repo. Problem-solving product: documents live in
this repo only, named 01–10 (see [README](README.md)). Direction 2026-12-24: real outside product, all free tiers. Latest status: [research update 2026-12-24](docs/research-update-2026-12-24.md);
visual summary + interactive synthetic demo: [overview page](docs/overview.html);
$0 product plan: [free-stack & deployment plan](docs/free-stack-and-deployment-plan.md);
full technical design + security checklist: [technical architecture](docs/technical-architecture.md).
Agent operating rules: [AGENTS.md](AGENTS.md). Contribution rules:
[CONTRIBUTING.md](CONTRIBUTING.md).

## Hard rules (every skill, every agent)
- Synthetic data only, always. No real patient/customer/employer data in
  prompts, code, logs, screenshots, or evals.
- Employer-IP separation: zero employer code, YAML flows, selectors, data,
  names, or metrics. Never access HSTM/CloudCME.
- Human gates: no auto-merge, no export-as-approved without named reviewer +
  timestamp, no deploy/spend/message/publish without Divya's approval.
- Original code/content only; competitors are pattern reference, never copied.
  License-check every tool/library/model before install; unknown license =
  do not use; copyleft never copied in without legal review.
- Free tiers first, $0 until validation. Keys via env/vault only, never repo.
- Never claim: fully autonomous, self-healing, complete coverage, HIPAA.

## Core skills / workflows
| Skill | What it does | Where |
|---|---|---|
| Requirement intake | Validate + scan PII / prompt-injection flags | `src/aiqa/validation.py`, `schemas/requirement.schema.json` |
| Test-case generation | Schema-valid typed cases (positive/negative/edge/boundary) mapped to requirement lines; mock LLM today, provider router Week 2 | `src/aiqa/pipeline.py`, `src/aiqa/mock_llm.py`, `prompts/generate-v1.md`, `prompts/repair-v1.md` |
| Coverage & scoring | Coverage gaps + transparent deterministic quality score | `src/aiqa/scoring.py`, `schemas/coverage-report.schema.json` |
| Human approval gate | Export refused in code without named reviewer + timestamp + approved case IDs | `src/aiqa/exporters.py`, `schemas/approval.schema.json` |
| Export | Approved cases only: CSV (formula-prefix neutralised) + Playwright YAML plan `aiqa.playwright-plan/v1`, TODO selectors, no sleeps | `src/aiqa/exporters.py`, `examples/` |
| Golden evals | 8 synthetic starter items (target 24 by Week 4), incl. injection + ambiguous; format-valid + keyword recall smoke score | `evals/golden/`, `src/aiqa/evals.py`, `scripts/run_evals.py` |
| Demo | Full loop end-to-end, mock LLM, labelled synthetic reviewer | `scripts/demo.py` |
| Landing + browser demo | Standalone product landing; interactive synthetic demo (requirement → cases → coverage → approval → CSV/YAML export), mock generator, no backend/external assets | `docs/overview.html` |
| Technical architecture | Diagrams, DB schema (Supabase over D1), API contracts, ADR table, zero-loose-ends security checklist (closed vs gated) | `docs/technical-architecture.md` |
| Free-stack deployment | Verified free tiers, commercial-use trap, phases, $0 guardrails, upgrade triggers, Monday signups | `docs/free-stack-and-deployment-plan.md` |
| Tests | Gate, escaping, injection/PII flags, golden set | `tests/test_core.py` |

## Agent workflow (FDE build loop)
1. Read docs 01–04 (business case → problems → personas/interviews →
   requirements) before coding a feature.
2. One phase at a time, small reviewable change, reuse existing helpers
   first, least new code, no new dependency without asking.
3. Evals before/after any prompt/model change: coverage, hallucination,
   format, latency, tokens/case. Ship only if no regression.
4. Verify before claiming done: run tests/demo/evals, attach proof.
   No proof = not done.
5. Log decisions in `docs/10-decisions.md`; production/security checks in
   docs 06–07; demo from `docs/09-demo-script.md`.

## How to run
```bash
python3 -m unittest discover -s tests -v   # 13 tests
python3 scripts/demo.py                    # full loop, mock LLM
python3 scripts/run_evals.py               # golden-set smoke score
```
Python 3.10+ standard library only. No installs, no key, $0.

## Status & next steps
- Starter base structure, pre-Week-1. Nothing deployed/published/connected.
  Private repo: sayanadivya/ai-qa-assistant (snapshot pushes).
- Week 1–6 plan Dec 28, 2026 – Feb 7, 2027, 5–7 h/week (README roadmap).
- Decisions pending Divya: language (TypeScript product + Python evals
  recommended), Week 1 provider/harness, repo name, cert-first vs
  build-first, shareable framework metrics (none assumed).

## Security
- [SECURITY.md](SECURITY.md) — rules: no secrets/PHI in repo or logs, human approval gate, synthetic-only on free tiers.
- [Security audit 2026-12-24](docs/security-audit-2026-12-24.md) — findings, fixes, loose ends.

## Saved concepts rule
- Before adding a feature/format from a saved reel/video, check `docs/saved-concepts-applied-2026-12-24.md`: adapt the pattern originally, never copy text/art/code/UI, keep approval gate + synthetic/public-data rules.

Human language: [docs/human-language-policy.md](docs/human-language-policy.md) — mandatory labels only, plain wording elsewhere.

- Automated tests after approval: Selenium .NET / Playwright YAML scripts, repo zip, starter repos.


## Current flow
Requirement -> test cases -> coverage/duplicate score -> approval -> Selenium .NET/Playwright YAML automated scripts -> script/repo zip download -> demo run results -> Jira/Azure export. Architecture: Cloudflare Pages/Functions, Groq, Supabase, PostHog, logs/evals/alerts/monitoring.

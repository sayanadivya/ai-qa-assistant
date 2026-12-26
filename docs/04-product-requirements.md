# 04 — Product Requirements

> **AI QA Assistant docs:** [01 Business case](01-business-case.md) · [02 Problems & solutions](02-user-problems-and-solutions.md) · [03 Personas & interviews](03-user-personas-and-interview-guide.md) · [04 Product requirements](04-product-requirements.md) · [05 Architecture](05-architecture.md) · [06 Production readiness](06-production-readiness.md) · [07 Security & compliance](07-security-and-compliance.md) · [08 Evaluation plan](08-evaluation-plan.md) · [09 Demo script](09-demo-script.md) · [10 Decisions](10-decisions.md)

## Scope
Synthetic requirement in → schema-valid typed test cases mapped to requirement lines → coverage gaps + deterministic quality score → human approve/edit → approved-only export (CSV, Playwright YAML `aiqa.playwright-plan/v1`). Portfolio-first, $0, synthetic only [Decision].

## Functional requirements
- **Input:** requirement text (cap 8,000 chars), numbered lines; PII-pattern and injection-marker flags warn human; requirement treated as data, never instructions.
- **Generation:** typed cases (positive/negative/edge/boundary, cap 20), each mapped to ≥1 requirement line; JSON-Schema re-validation; unknown coverage tags invalid; one repair retry planned (Week 2), then graceful failure.
- **Coverage/score:** per-line coverage map, explicit gaps, transparent deterministic score with rubric; duplicates flagged.
- **Approval gate:** export requires named reviewer + timestamp + approved case ids; code never invents approver; unapproved export refused (built + tested).
- **Export:** CSV with formula-prefix neutralisation; YAML with quoted values, TODO selectors (never invented), no sleeps.
- **Evals:** golden set (8 starter → 24 Week 4), format validity, coverage recall, duplicates, injection case; CI gate planned.

## Non-functional / safety
Auth + rate limits before public link; RLS proof; secrets vault-only; logs without requirement text by default; spend caps $0; rollback + restore drills Week 5. Detail: [06](06-production-readiness.md), [07](07-security-and-compliance.md).

## Out of scope (v1)
Autonomous execution, self-healing, agents/tool-calling, branded Jira/TestRail exports, uploads, user RAG corpus, billing, real data of any kind.

## Acceptance criteria
13 unit tests pass; demo full loop with mock LLM; export refused pre-approval; eval smoke script runs (smoke only, not quality claim).


## Automated test generation
After a reviewer approves test cases, the next step generates automated tests for the approved cases only. The user selects Selenium .NET (C#) or Playwright YAML, downloads an individual script per approved case, or downloads a full repo zip with setup README. Starter repos for both frameworks are in `starters/` and linked from the UI as prerequisites.


## Current flow
Requirement -> test cases -> coverage/duplicate score -> approval -> Selenium .NET/Playwright YAML automated scripts -> script/repo zip download -> demo run results -> Jira/Azure export. Architecture: Cloudflare Pages/Functions, Groq, Supabase, PostHog, logs/evals/alerts/monitoring.

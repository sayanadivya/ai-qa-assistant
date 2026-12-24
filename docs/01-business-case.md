# 01 — Business Case

> **AI QA Assistant docs:** [01 Business case](01-business-case.md) · [02 Problems & solutions](02-user-problems-and-solutions.md) · [03 Personas & interviews](03-user-personas-and-interview-guide.md) · [04 Product requirements](04-product-requirements.md) · [05 Architecture](05-architecture.md) · [06 Production readiness](06-production-readiness.md) · [07 Security & compliance](07-security-and-compliance.md) · [08 Evaluation plan](08-evaluation-plan.md) · [09 Demo script](09-demo-script.md) · [10 Decisions](10-decisions.md)

**Date:** 2026-12-24 · **Owner:** Divya Sayana · **Status:** Portfolio-first QA product, synthetic data only, not for sale
**One line:** Auditable AI test design — a requirement becomes schema-valid, traceable test cases with visible coverage gaps, and nothing exports without a named human approving it.

**How to read:** **[Fact]** = sourced evidence (citations in [02](02-user-problems-and-solutions.md), vendor surveys labelled). **[Estimate]** = judgement/target, not measured. **[Decision]** = Divya's choice. No employer/customer data, no autonomous-testing claims, ever.

## Executive summary
QA teams already use AI to draft test cases [Fact, S-QA1/S-QA2], but generic chat output is hard to trust: no schema, no traceability to requirement lines, no coverage-gap view, no approval record. This product makes AI test design **auditable**: typed cases (positive/negative/edge/boundary) mapped to numbered requirement lines, deterministic quality score, coverage gaps, human approve gate, CSV + Playwright YAML export of approved cases only. Problems/solutions: [02](02-user-problems-and-solutions.md). Users/interviews: [03](03-user-personas-and-interview-guide.md). Requirements: [04](04-product-requirements.md).

## Business model (later — portfolio first)
**Now [Decision]:** portfolio/resume/LinkedIn artifact, $0 spend, synthetic data, not selling.
**Later options [Estimate]:** per-seat SaaS for small QA teams; team workspace with shared golden sets; export integrations (Jira/TestRail) as paid tier. Wedge = regulated/healthcare-adjacent QA teams who need traceability and approval records, not autonomous agents. Market is crowded [Estimate] — differentiation is auditability (schema + traceability + gate + evals), not raw generation.

## MVP scope
**In:** synthetic requirement → validated typed cases → coverage map/gaps + score → human approve/edit → approved-only CSV/YAML export; golden evals; demo + case study.
**Out:** autonomous test execution, self-healing, real customer/employer data, Jira/TestRail branded exports, billing, agents/tool-calling.
**Starter status [Fact, 2026-12-24]:** local repo, Python stdlib core, 13 tests passing, mock-LLM demo + eval smoke run, approval gate enforced in code.

## Success criteria
**Portfolio (6 weeks) [Estimate]:** deployed synthetic demo, golden set 24 with CI regression gate, before/after prompt report, 2-min demo, case study with eval numbers only.
**Product (later) [Estimate targets]:** draft acceptance >50%, time-to-first-approved-suite down vs manual baseline, zero unapproved exports, coverage-gap recall measured on golden set.

## Pitches
**30 seconds:** "QA teams use AI to draft tests, but chat output can't be audited. AI QA Assistant turns a requirement into typed, traceable test cases, shows exactly which requirement lines have no coverage, scores quality deterministically, and exports nothing until a named human approves. Faster test design, with receipts."
**2 minutes:** Problem (lack of time is top QA challenge [S-QA1]; AI test-case drafting already mainstream [S-QA1/S-QA2]; trust/privacy/hallucination block scaling [S-QA3]) → users (SDET, QA lead, product manager) → product (schema-valid cases, line traceability, gaps, score, gate, exports) → safety (synthetic only, PII/injection flags, approval record, evals) → value (hours saved drafting, fewer missed edge cases, audit trail) → why me (Senior SDET, healthcare, Playwright/YAML framework builder; evals and gates are the product) → ask (feedback / discovery conversation).

## Sources
- [S-QA1] Applause, State of Digital Quality in Functional Testing 2025 (vendor survey, 2,100+ professionals): https://www.applause.com/blog/2025-state-of-digital-quality-functional-testing/
- [S-QA2] Katalon, State of Quality Report 2025 summary (vendor survey, 1,400 QA professionals): https://www.katalon.com/resources-center/blog/test-automation-statistics-for-2025
- [S-QA3] World Quality Report 2024 (Capgemini/Sogeti/OpenText, 1,750+ executives): https://www.opentext.com/de/about/press-releases/world-quality-report-2024-shows-68-of-organizations-now-utilizing-gen-ai-to-advance-quality-engineering

*Unknowns flagged:* real user access for discovery, manual-drafting baseline hours, employer side-project policy, Divya's total weekly capacity across QA + Clinic Ops + Tiroo, shareable framework metrics (none assumed). Vendor surveys labelled; do not quote as neutral census data.

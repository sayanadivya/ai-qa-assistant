# 03 — User Personas and Interview Guide

> **AI QA Assistant docs:** [01 Business case](01-business-case.md) · [02 Problems & solutions](02-user-problems-and-solutions.md) · [03 Personas & interviews](03-user-personas-and-interview-guide.md) · [04 Product requirements](04-product-requirements.md) · [05 Architecture](05-architecture.md) · [06 Production readiness](06-production-readiness.md) · [07 Security & compliance](07-security-and-compliance.md) · [08 Evaluation plan](08-evaluation-plan.md) · [09 Demo script](09-demo-script.md) · [10 Decisions](10-decisions.md)

Personas are [Estimate] archetypes to validate; no real user data. Synthetic examples only.

## Personas
1. **Senior SDET (primary)** — builds Playwright/YAML frameworks, owns coverage quality. Pain: drafting suites for every requirement, proving coverage to leads. Success: traceable suite + gap list in minutes, export to YAML plan.
2. **QA Lead / Manager** — accountable for release confidence and audit. Pain: inconsistent test design across team, no approval record. Success: standard typed cases, deterministic score, named approver.
3. **Manual QA Tester** — writes cases in spreadsheets/test-management tools. Pain: blank page, edge cases missed. Success: strong first draft to edit, CSV export.
4. **Product Manager** — writes requirements, reviews coverage. Pain: ambiguous requirements discovered late. Success: ambiguity flags + line-level coverage view.
5. **Regulated-industry QA (healthcare/finance)** — traceability is mandatory. Pain: AI tools that can't show provenance. Success: schema + traceability + gate + audit-ready exports. (No HIPAA/compliance claims [Decision].)

## FDE discovery interview script (problem validation)
1. Walk me through how a requirement becomes test cases today. Where does time go?
2. What do you use AI for in testing now? What do you not trust it with?
3. How do you know a requirement line has no test? Show me.
4. Tell me about a defect that escaped because an edge case was missed.
5. How are test cases reviewed/approved? Is there a record of who approved?
6. What formats do cases need to land in (CSV, YAML, Jira, TestRail)?
7. What data can never go into an AI tool here? Who decides?
8. How do you measure test-design quality today?
9. If drafting were instant, what would you spend the saved time on?
10. What would make you refuse to use an AI test-design tool?

**Rules:** ask about past behaviour, not future intent; no pitching during discovery; label simulated discovery as simulated if real access is unavailable; never request employer/customer data or artifacts.

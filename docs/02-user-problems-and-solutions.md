# 02 — User Problems and Solutions

> **AI QA Assistant docs:** [01 Business case](01-business-case.md) · [02 Problems & solutions](02-user-problems-and-solutions.md) · [03 Personas & interviews](03-user-personas-and-interview-guide.md) · [04 Product requirements](04-product-requirements.md) · [05 Architecture](05-architecture.md) · [06 Production readiness](06-production-readiness.md) · [07 Security & compliance](07-security-and-compliance.md) · [08 Evaluation plan](08-evaluation-plan.md) · [09 Demo script](09-demo-script.md) · [10 Decisions](10-decisions.md)

**Labels:** [Fact] sourced (vendor surveys labelled) · [Estimate] judgement/target · [Decision] the owner's choice.

## Problem statements
1. **Not enough time to test thoroughly.** [Fact] Lack of time for sufficient testing was the most prevalent challenge, 36.8% of 1,716 respondents rating it very/extremely challenging; changing requirements 34.8% [S-QA1]. Katalon: insufficient time 55%, high workload 44% [S-QA2, vendor].
2. **AI drafting is already normal, but unauditable.** [Fact] 59.6% of organisations use AI in testing; 70.3% of AI users create test cases with it [S-QA1]. Katalon: 72% use AI for test case/script generation [S-QA2, vendor]. Chat output typically has no schema, traceability, or approval record [Estimate — product hypothesis to validate in interviews, see 03].
3. **Coverage gaps are invisible.** Teams report coverage as a headline metric (39.9% track test coverage [S-QA1]) but requirement-line-level gaps — which sentence has no test — are rarely shown [Estimate].
4. **Trust blocks scaling AI in QA.** [Fact] World Quality Report 2024: 68% using/roadmapping GenAI in QE, with strategy/legacy barriers; later editions name privacy, integration, hallucination/reliability as scaling barriers [S-QA3; see 01 sources]. Only 32.5% have comprehensive test documentation [S-QA1].
5. **Edge/boundary cases get missed under deadline.** [Estimate — validate in discovery] Happy paths are drafted first; negative/edge/boundary typing is inconsistent across testers.

## How the product resolves each problem
| Problem | Solution in product |
|---|---|
| Time | One requirement → full typed draft suite in one run; human edits/approves instead of blank-page writing |
| Unauditable AI | JSON-Schema-valid cases only; every case maps to numbered requirement lines; invalid/untraceable output rejected in code |
| Invisible gaps | Coverage map + explicit gap list per requirement line; deterministic quality score with rubric |
| Trust/privacy | Synthetic-data-only rule, PII/injection flags, named-reviewer approval gate, export refused without approval, evals with golden set |
| Missed edge cases | Forced type balance: positive/negative/edge/boundary; ambiguous-requirement golden cases; forbidden-hallucination checks |

## Before / after [Estimate]
| | Before (chat/manual) | After (this product) |
|---|---|---|
| Drafting | Blank page or copy-paste chat | Typed, schema-valid draft suite |
| Traceability | Tribal knowledge | Case → requirement line map |
| Gaps | Found in review/production | Gap list before approval |
| Approval | Implicit | Named reviewer + timestamp, enforced |
| Export | Manual reformat | Approved-only CSV + Playwright YAML |

## Value metrics (measure, don't assume)
Time-to-approved-suite vs manual baseline; draft acceptance/edit rate; coverage-gap recall on golden set; format validity (target 100%); duplicate rate; escaped-defect anecdotes from discovery. Resume/demo numbers come only from the Week-4 eval report [Decision].

## Sources
[S-QA1] Applause SDQ Functional Testing 2025 (vendor): https://www.applause.com/blog/2025-state-of-digital-quality-functional-testing/
[S-QA2] Katalon State of Quality 2025 (vendor): https://www.katalon.com/resources-center/blog/test-automation-statistics-for-2025
[S-QA3] World Quality Report 2024: https://www.opentext.com/de/about/press-releases/world-quality-report-2024-shows-68-of-organizations-now-utilizing-gen-ai-to-advance-quality-engineering

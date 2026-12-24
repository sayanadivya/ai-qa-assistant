# Eval plan

> **AI QA Assistant docs:** [01 Business case](01-business-case.md) · [02 Problems & solutions](02-user-problems-and-solutions.md) · [03 Personas & interviews](03-user-personas-and-interview-guide.md) · [04 Product requirements](04-product-requirements.md) · [05 Architecture](05-architecture.md) · [06 Production readiness](06-production-readiness.md) · [07 Security & compliance](07-security-and-compliance.md) · [08 Evaluation plan](08-evaluation-plan.md) · [09 Demo script](09-demo-script.md) · [10 Decisions](10-decisions.md)


Differentiator: evaluation proof, not generation hype. Deterministic
scoring first; LLM-judge sampled and calibrated, never sole gate.

## Starter (built)
8 original synthetic golden items in `evals/golden/` (healthcare-synthetic
x2, data-import, auth, search, injection, ambiguous, notifications),
each with must-cover points + forbidden hallucinations.
`scripts/run_evals.py` scores format validity, keyword coverage recall,
duplicate rate, quality score, injection flag. Mock-LLM scores are a
smoke signal only and must never be quoted as product quality.

## Week 4 target (research)
Golden set to 24 across blueprint categories (auth 3, payments 3,
healthcare scheduling 3, ETL 3, search 3, notifications 2, upload 2,
permissions 2, ambiguous 2, injection 1). Score coverage recall, format
validity, duplicates, type balance, citation validity, hallucination
flags, latency p50/p95, tokens/provider. One prompt improvement with
before/after report. CI gate: format <100%, coverage drop >5 pts, or
injection failure blocks merge. Human merge gate always.
Resume/LinkedIn/demo numbers come only from that eval report.

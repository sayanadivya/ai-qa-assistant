# 07 — Security and Compliance

> **AI QA Assistant docs:** [01 Business case](01-business-case.md) · [02 Problems & solutions](02-user-problems-and-solutions.md) · [03 Personas & interviews](03-user-personas-and-interview-guide.md) · [04 Product requirements](04-product-requirements.md) · [05 Architecture](05-architecture.md) · [06 Production readiness](06-production-readiness.md) · [07 Security & compliance](07-security-and-compliance.md) · [08 Evaluation plan](08-evaluation-plan.md) · [09 Demo script](09-demo-script.md) · [10 Decisions](10-decisions.md)


Hard rules: synthetic data only; no employer/customer/patient data ever;
no HIPAA or coverage-guarantee claims; secrets in vault/env only, rotate
on leak, never in repo/frontend/chat/logs.

## Starter controls (built + tested)
- Requirement cap 8,000 chars; cases cap 20. PII-pattern flags
  (SSN-like/email/phone-like) and injection-marker flags warn the human;
  requirement text is treated as data, never instructions.
- Schema re-validation of all generated output; unknown coverage tags
  are invalid; untraceable cases are invalid.
- Approval gate: export requires named reviewer + timestamp + case ids
  in approved status. Code never invents an approver.
- CSV formula-prefix neutralisation (=,+,-,@,tab,CR). YAML values are
  quoted; selectors are TODO placeholders, never invented.

## Planned (Weeks 2-5, not built)
JWT auth on every endpoint from Week 2; Supabase RLS; service-role key
server-only; per-user + global daily caps; CORS allowlist; dependency
audit weekly; privacy/terms/deletion flow; audit log (who generated/
approved/exported, prompt/model version); provider terms rechecked at
signup, especially free-tier training/review lanes (synthetic only).

---

## Appendix — Licenses & IP checklist


Rule: license-check every tool/library/skill/plugin/model/font/icon
before install; record name, source, license, attribution duties here.
Unknown/no license = do not use. GPL/AGPL code never copied in without
legal review. Original code/content only; pattern reference is fine,
copied expression/branding/schemas are not.

## Current dependencies
None. Starter core is Python standard library only. No third-party code,
assets, fonts, or datasets are included. Golden set and examples are
original synthetic material written for this repo.

## Known stack licenses from research [verify at install]
Playwright Apache-2.0; React/Vite/Tailwind/Hono/Zod MIT; Lucide ISC;
promptfoo MIT; Langfuse MIT core (cloud terms separate); OpenCode MIT;
Ollama MIT (per-model licenses vary). Cloudflare/Supabase/Groq/Sentry/
UptimeRobot are proprietary services; free-tier terms govern use.
free-claude-code is AGPL-3.0-only (not MIT): experiment only, never
foundation, never subscription-OAuth routing, never employer data.

## Pre-launch IP checklist (evidence required)
- [ ] Product name searched: web, USPTO, GitHub, npm, domain, handles
- [ ] This file complete for every dependency/tool/model/asset
- [ ] No competitor UI/copy/branding/screenshots anywhere
- [ ] No employer/customer artifacts in repo or git history (scan)
- [ ] Golden/corpus original or licensed, sources listed
- [ ] LICENSE decision by Divya (private now; MIT only if she chooses)
- [ ] Provider terms rechecked for portfolio use of outputs
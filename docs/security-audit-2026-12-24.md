# Security Audit — 2026-12-24 (ai-qa-assistant)

Scope: tracked files (51), secrets scan, .gitignore/.env.example, logging,
approval gate, injection/PII flags, CSV/YAML export, HTML XSS, dependencies,
license, GitHub visibility. No secret values reproduced here.

## Verified good
- GitHub `sayanadivya/ai-qa-assistant`: **private=true** (2026-12-24).
- Secrets scan clean; `.env.example` names only. SSN/email pattern hits are
  synthetic test fixtures for the PII flagger, not real identifiers.
- Approval gate: export refuses without named reviewer + timestamp +
  approved-status case ids. PII + prompt-injection flags in validation.
- CSV formula-prefix neutralisation present; YAML values quoted/escaped.
- `docs/overview.html`: user text escaped via `esc()` before innerHTML;
  no external assets/fetch/storage. Dependencies: none (stdlib only).
- Logging: demo prints counts/scores only, no payloads. License private.

## Findings
- LOW (fixed): CSV `type/priority/status/approved_at` bypassed `_csv_safe`
  (enum/timestamp today, defense-in-depth). All fields now wrapped.
- MEDIUM (accepted, pre-prod): approval is caller-asserted (reviewer string),
  no auth. Before any hosted beta: real auth, per-user authorization,
  rate limits, audit log, input size caps (see docs/06, docs/07).
- LOW: free-tier LLM prompts must stay synthetic; mock fallback default.

## Loose ends
- GitHub secret scanning/Dependabot/branch protection when plan allows.
- Decide final product/commercial framing in docs/10-decisions.md.
- No deploy until Divya approves signup; no card on free tiers.

# Security & privacy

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

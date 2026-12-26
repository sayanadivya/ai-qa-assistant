# Technical upgrades
## Architecture
```mermaid
flowchart LR
 UI[Live demo] --> API[API / Functions] --> LLM[LLM]
 API --> DB[(Supabase DB)]
 API --> LOG[Structured logs]
 LOG --> ALERT[Alerts]
 API --> EVAL[Evals / golden tests]
 EVAL --> ADMIN[Admin: architecture, metrics]
```
## Implemented locally
- Evals: golden tests in evals/
- Logs: src/aiqa/observability.py structured JSON, no PII
- DB: Supabase schema below
- Alerts: threshold alert_if()
- Monitoring: health() checks
## DB schema
```sql
create table runs(id uuid primary key, created_at timestamptz default now(), status text, score numeric);
create table audit_log(id uuid primary key, created_at timestamptz default now(), event text, actor text);
```
## Links
- Portfolio https://sayanadivya.pages.dev
- AI QA https://ai-qa-assistant.pages.dev /admin
- Clinic https://clinic-ops-copilot.pages.dev /admin


## Automated test generation
After a reviewer approves test cases, the next step generates automated tests for the approved cases only. The user selects Selenium .NET (C#) or Playwright YAML, downloads an individual script per approved case, or downloads a full repo zip with setup README. Starter repos for both frameworks are in `starters/` and linked from the UI as prerequisites.
Supabase tables runs/audit_log, PostHog counts-only, alerts on failure rate. Keys in Cloudflare secrets only.

# Technical architecture — AI QA Assistant

> **AI QA Assistant docs:** [01 Business case](01-business-case.md) · [02 Problems & solutions](02-user-problems-and-solutions.md) · [03 Personas & interviews](03-user-personas-and-interview-guide.md) · [04 Product requirements](04-product-requirements.md) · [05 Architecture](05-architecture.md) · [06 Production readiness](06-production-readiness.md) · [07 Security & compliance](07-security-and-compliance.md) · [08 Evaluation plan](08-evaluation-plan.md) · [09 Demo script](09-demo-script.md) · [10 Decisions](10-decisions.md) · [Free-stack & deployment plan](free-stack-and-deployment-plan.md)

Status: **design document.** Deployment status is tracked in
[10 Decisions](10-decisions.md). Every open choice below has **one** clear
recommended decision, its rationale, and how reversible it is. A
recommendation is not an approval: **signup, spend, and publish stay
[DECISION PENDING]** until approved.

## Labels

- **[FACT]** — true of the repo today, or a free-tier limit/term verified in
  [free-stack-and-deployment-plan.md](free-stack-and-deployment-plan.md)
  (Dec 2026, official sources). Free-tier numbers in this document come
  **only** from that file; where it has no number, this document says so
  instead of inventing one.
- **[RECOMMENDATION]** — Tim's single best decision, with rationale and
  reversibility. Divya can reverse any of them before the trigger that
  makes reversal expensive.
- **[DECISION PENDING DIVYA]** — needs her explicit approval before anyone
  acts (signup, spend, publish, final language, public-vs-invite beta).

## Hard rules the architecture must never break

[FACT] From `AGENTS.md`, `SECURITY.md`, docs 04/07, and the free-stack plan:

1. **Synthetic data only**, on every tier, forever until a privacy/security
   review says otherwise. No employer/customer/patient data in prompts,
   code, logs, screenshots, or evals.
2. **Human approval before export** — no export is "approved" without a
   named reviewer, a timestamp, and approved case IDs. Enforced in code
   today (`src/aiqa/exporters.py`), enforced in API + DB tomorrow.
3. **$0 until validation** — no card on file at any vendor; hard caps and
   mock fallback instead of paid overflow; any spend needs the owner's explicit
   approval with amount + trigger.
4. **Never claim** fully autonomous, self-healing, complete coverage, or
   HIPAA compliance.
5. **Human merge gate always** — no auto-merge, no auto-deploy of API
   changes, no publish without Divya.

## 1. Where we are today [FACT]

- Python 3.10+ **standard library only** package `src/aiqa/` (~460 lines):
  `validation.py` (line splitting, PII/injection flags, generation
  validation), `mock_llm.py` (deterministic fake generator,
  `mock-deterministic-v1`, prompt `generate-v1`), `scoring.py` (coverage
  report + deterministic quality rubric /100), `exporters.py` (approval
  gate, CSV with formula-prefix neutralisation, Playwright YAML plan
  `aiqa.playwright-plan/v1`), `pipeline.py` (the MVP loop),
  `evals.py` (golden-set smoke scoring).
- **Contracts are language-neutral JSON Schema (draft 2020-12)** in
  `schemas/`, with stable `$id`s: `aiqa/v1/requirement`,
  `aiqa/v1/test-case`, `aiqa/v1/generation`, `aiqa/v1/coverage-report`,
  `aiqa/v1/approval`. Key caps baked into the schemas: requirement text
  ≤ 8,000 chars, `max_cases` 1–20 (default 12), generation `cases` 1–20,
  case `type` ∈ positive/negative/edge/boundary/security/accessibility,
  `priority` ∈ P0/P1/P2, `status` ∈ draft/approved/rejected,
  `coverage_tags` ≥ 1 (requirement line IDs like `REQ-001-L3`).
- **13 unit tests** (`tests/test_core.py`) cover line splitting, caps,
  PII/injection flags, unknown coverage tags, the approval gate (refused
  without approval, refused while draft, allowed after approval), CSV
  formula neutralisation, gaps, and the 8-item golden set.
- `docs/overview.html` is a standalone landing page + in-browser synthetic
  demo: no backend, no external assets, mock generator, clearly labelled.
- No accounts, no keys, no network calls, no database, no deployment.
  `.env.example` lists names only. Private repo `sayanadivya/ai-qa-assistant`.

### Current data model: in-memory dicts + files [FACT]

There is **no persistence layer today**. One generation is one Python dict
built by `pipeline.run_generation()` and mutated in place:

```text
payload (dict, in memory only)
├── requirement_id        "REQ-001"
├── summary / assumptions[] / open_questions[]     (aiqa/v1/generation)
├── cases[]               aiqa/v1/test-case objects, status draft→approved
├── lines[]               [{id: "REQ-001-L1", text: …}]  (derived, not a schema)
├── input_flags           {pii_flags[], injection_flags[], synthetic_only_reminder}
├── validation_errors[]   [] means format-valid
├── coverage              {mapped_lines, total_lines, gaps[], gap_texts[]}
├── quality               {score, breakdown{…_30/_20/_15/_15/_10/_10}, note}
└── run                   {model, prompt_version, provider, tokens, cost_usd, latency_ms}

approval (dict, separate)  {reviewer, approved_at, approved_case_ids[], notes?}
                           (aiqa/v1/approval; caller supplies reviewer+time,
                            code never invents either)
```

Files are the only durable store: `evals/golden/GOLD-001…008.json`
(synthetic golden items), `examples/` (sample CSV/YAML/run JSON),
`prompts/generate-v1.md` + `prompts/repair-v1.md` (versioned templates).
Consequences: state dies with the process, case IDs (`TC-001…`) are only
unique inside one payload, there is no user, no history, no audit trail
beyond what a caller prints. That is correct for a $0 starter; §4 designs
the hosted model that replaces it without changing the schemas.

## 2. Recommended target architecture [RECOMMENDATION]

One sentence: **static React+TypeScript UI on Cloudflare Pages, a thin
TypeScript Cloudflare Worker API in front of Supabase Postgres (Auth +
row-level security), Groq as primary LLM with Workers AI then deterministic
mock as labelled fallbacks, Python kept as the eval/CLI lane.** Every piece
is justified in the ADR table (§7); signup for each piece is
[DECISION PENDING DIVYA] and phased (§10) so accounts are created only
when their phase starts.

### 2.1 Component diagram

```mermaid
flowchart TB
  subgraph Browser["User browser (untrusted)"]
    UI["React + TS + Vite UI<br/>landing + demo + app"]
    DEMO["In-browser mock demo<br/>(no backend, labelled)"]
  end
  subgraph CF["Cloudflare (free tier)"]
    PAGES["Pages: static hosting<br/>500 builds/mo, unlimited static req"]
    WORKER["Worker API (TypeScript, thin)<br/>auth check · rate limit · validate<br/>LLM routing · scoring · export gate"]
  end
  subgraph SB["Supabase (free tier)"]
    AUTH["Auth (magic link first)<br/>50k MAU free"]
    PG[("Postgres + RLS<br/>500 MB DB · pgvector later")]
  end
  subgraph LLM["Generation providers"]
    GROQ["Groq free tier (primary)<br/>per-model rate limits"]
    WAI["Workers AI (fallback 1)<br/>limits: verify at signup"]
    MOCK["Deterministic mock (fallback 2)<br/>always labelled in UI"]
  end
  subgraph OBS["Observability (phased, free)"]
    POSTHOG["PostHog analytics<br/>1M events/mo"]
    SENTRY["Sentry errors<br/>5k errors/mo"]
    LANGFUSE["Langfuse traces<br/>limits: verify at signup"]
    UPTIME["UptimeRobot health +<br/>Supabase keep-alive ping"]
    RESEND["Resend email<br/>3,000/mo · 100/day"]
  end
  subgraph REPO["GitHub (private repo)"]
    CODE["schemas/ · prompts/ · evals/golden/<br/>src/aiqa (Python eval lane)"]
    CI["GitHub Actions CI<br/>tests + schema + eval gate"]
  end
  UI --> PAGES
  UI -->|"HTTPS + Bearer JWT"| WORKER
  UI -->|"magic-link sign-in"| AUTH
  WORKER -->|"verify JWT, RLS-scoped queries"| PG
  WORKER --> GROQ
  WORKER -.->|"429 / timeout"| WAI
  WORKER -.->|"quota exhausted"| MOCK
  UI -.->|"funnel events only,<br/>never requirement text"| POSTHOG
  WORKER -.-> SENTRY
  WORKER -.-> LANGFUSE
  UPTIME -.->|"GET /v1/health"| WORKER
  AUTH -.-> RESEND
  CODE --> CI
  CI -->|"deploy on merge to main<br/>behind the owner's merge gate"| PAGES
```

### 2.2 Data-flow diagram (with trust boundaries)

```mermaid
flowchart LR
  subgraph T1["Trust zone: user device"]
    U["Signed-in user"] -->|"synthetic requirement<br/>≤8,000 chars"| UI2["UI"]
  end
  subgraph T2["Trust zone: our server (Worker)"]
    API["Worker API"] --> SCAN["PII / injection scan<br/>(flags warn, never block silently)"]
    SCAN --> PROMPT["Prompt assembly<br/>requirement = delimited DATA"]
    PROMPT --> ROUTER["Provider router<br/>Groq → Workers AI → mock"]
    ROUTER --> REVAL["Schema re-validation<br/>+ 1 repair retry"]
    REVAL --> SCORE["Coverage + deterministic score"]
    SCORE --> GATE{"Human approval<br/>named reviewer + timestamp"}
    GATE -->|"approved cases only"| EXP["CSV / YAML export"]
    GATE -->|"no approval"| REFUSE["403 approval_required"]
  end
  subgraph T3["Trust zone: data + third parties"]
    DB[("Supabase Postgres<br/>RLS per user")]
    PROV["LLM provider<br/>synthetic text only"]
    LOGS["Logs / traces / analytics<br/>IDs + counts + hashes ONLY<br/>never requirement text"]
  end
  UI2 -->|"JWT"| API
  PROMPT -->|"synthetic only"| PROV
  API <--> DB
  API -.-> LOGS
  EXP --> U
```

Rules that follow from the boundaries: the browser never holds a provider
key or the Supabase service-role key; the Worker is the only component
that talks to LLM providers; requirement text crosses into a third party
only as synthetic data to the chosen LLM provider, and never into logs,
analytics, error reports, or traces by default.

### 2.3 Sequence: generate → review → approve → export

```mermaid
sequenceDiagram
  actor User
  participant UI as Pages UI
  participant API as Worker API
  participant DB as Supabase Postgres (RLS)
  participant LLM as Groq → Workers AI → mock
  User->>UI: paste synthetic requirement, confirm synthetic-only
  UI->>API: POST /v1/generations (JWT, Idempotency-Key)
  API->>API: verify JWT · rate-limit check · validate aiqa/v1/requirement
  API->>API: PII/injection scan → flags (warn, shown to user)
  API->>DB: insert requirement + generation (status=pending), audit event
  API->>LLM: generate-v1 prompt, requirement as delimited data, temp 0–0.2
  alt provider 429 / timeout
    API->>LLM: next lane (Workers AI, then labelled mock)
  end
  LLM-->>API: JSON payload
  API->>API: re-validate vs aiqa/v1/generation + known line IDs
  opt invalid output
    API->>LLM: repair-v1 retry (once, with validation errors)
    LLM-->>API: corrected JSON (re-validated; still bad → 502, quarantined)
  end
  API->>API: coverage report + deterministic quality score
  API->>DB: persist cases (draft), coverage, run metadata, audit event
  API-->>UI: 201 generation + cases + coverage + quality + flags
  User->>UI: review, edit/reject cases, select cases to approve
  UI->>API: POST /v1/generations/{id}/approvals (reviewer = JWT user)
  API->>DB: insert approval, set case status=approved, audit event
  API-->>UI: 201 approval (aiqa/v1/approval)
  UI->>API: POST /v1/generations/{id}/exports {format: csv|yaml}
  API->>DB: check approval exists for requested cases
  alt no valid approval
    API-->>UI: 403 approval_required (export refused, audited)
  else approved
    API->>DB: insert export record + audit event
    API-->>UI: 200 file download (approved cases only)
  end
```

## 3. Design principles [RECOMMENDATION, mostly already ADRs in 05]

1. **Schema-first, always re-validate.** `schemas/` is the contract in
   every language; provider "structured output" is never trusted — the
   Worker re-validates against `aiqa/v1/generation` and the known
   requirement line IDs, exactly as `validation.py` does today.
2. **Provider abstraction day one.** One internal `generate()` interface
   (the shape `mock_llm.generate()` already has); Groq, Workers AI, and
   mock are interchangeable lanes behind it. No provider SDK types leak
   into domain code.
3. **Deterministic before probabilistic.** Coverage, quality score, and
   eval gates are deterministic arithmetic; an LLM judge, if ever added,
   is sampled and calibrated, never the sole gate (ADR-6 in doc 05).
4. **Thin Worker.** [FACT] Workers Free allows 100,000 requests/day but
   only **10 ms CPU time per request** (free-stack plan). So the Worker
   validates, routes, and persists; LLM calls are I/O wait, not CPU;
   scoring is small arithmetic. Spike-test CPU in Phase 2 before
   committing (already in the roadmap).
5. **Cache by input hash + prompt version** (ADR-9): identical synthetic
   requirement + same prompt version returns the cached generation instead
   of burning provider quota. Cache key never includes user identity;
   cached payloads are still per-user rows once persisted.
6. **Graceful quota state, never a hard failure.** Every quota wall ends
   in a labelled mock generation or a clear "try again later" — never a
   surprise bill, because there is no card on file anywhere.
7. **No agents / tool-calling in v1** (ADR-8). The model emits JSON data;
   it never calls tools, browses, or executes anything.


## 4. Proposed database schema [RECOMMENDATION]

**Decision: Supabase Postgres, not Cloudflare D1** (full ADR in §7.3).
Rationale in one line: bundled Auth + Postgres row-level security +
pgvector-for-later in one free project beats one-vendor simplicity, and
plain Postgres SQL is the most reversible choice we can make — the schema
below ports to any Postgres host unchanged. The known cost is the free
tier's inactivity pause ([FACT] free projects pause after inactivity;
500 MB database, 1 GB file storage, 5 GB egress, 50,000 monthly active
auth users, 2 projects), mitigated by a keep-alive ping + weekly export
with a tested restore (§10, §12).

Design rules for the schema:

- **Mirror the JSON Schemas, don't reinvent them.** Column checks repeat
  the schema enums/caps (`type`, `priority`, `status`, 8,000 chars,
  20 cases) so the DB refuses what the API would refuse. Flexible,
  list-shaped case fields (`steps`, `preconditions`, `test_data`,
  `source_refs`) are `jsonb` validated against `aiqa/v1/test-case` in the
  Worker before insert — schema-first in code, integrity in DB.
- **Every user-owned row carries `user_id`** and RLS policies scope all
  reads/writes to `auth.uid() = user_id`. The Worker uses the user's JWT
  for user queries; the service-role key (server-only secret) is reserved
  for audit/eval writes and admin jobs.
- **Append-only audit.** `audit_events` has no UPDATE/DELETE policy for
  any app role; approvals and exports are insert-only records, so "who
  approved what, when" can never be rewritten.
- **UUID primary keys** everywhere; human-facing IDs from the schemas
  (`REQ-001`, `TC-001`, line IDs `REQ-001-L3`) are stored as data
  (`client_ref`, `case_ref`, `coverage_tags`) because they are only unique
  within one requirement/generation.
- **No requirement text in logs** — but it *is* stored in
  `requirements.text` (synthetic only, RLS-scoped, deletable by the user),
  because users need their history. Retention/deletion is a Phase 4 gate
  (§9 checklist).

```sql
-- AI QA Assistant — proposed Postgres schema (Supabase). NOT applied anywhere.
-- Mirrors schemas/*.json ($id aiqa/v1/*). RLS on every table.

create extension if not exists pgcrypto;          -- gen_random_uuid()
-- create extension if not exists vector;         -- pgvector: Phase 3 RAG only

-- users: profile row per Supabase Auth user (auth.users holds credentials;
-- we never store passwords). Created by trigger on signup.
create table public.users (
  id            uuid primary key,                  -- = auth.users.id
  email         text not null unique,
  display_name  text,                              -- shown as approver name
  role          text not null default 'user'
                check (role in ('user','admin')),
  daily_generation_cap int not null default 5      -- beta cap, see §5.4
                check (daily_generation_cap >= 0),
  created_at    timestamptz not null default now(),
  deleted_at    timestamptz                        -- soft delete, then purge job
);

-- requirements: one synthetic requirement as submitted (aiqa/v1/requirement)
create table public.requirements (
  id                  uuid primary key default gen_random_uuid(),
  user_id             uuid not null references public.users(id) on delete cascade,
  client_ref          text not null check (client_ref ~ '^REQ-[A-Za-z0-9-]+$'),
  title               text,
  text                text not null check (char_length(text) between 1 and 8000),
  domain              text not null default 'generic'
                      check (domain in ('generic','healthcare-synthetic')),
  max_cases           int  not null default 12 check (max_cases between 1 and 20),
  synthetic_confirmed boolean not null check (synthetic_confirmed = true),
  lines               jsonb not null,              -- [{id:"REQ-001-L1",text:"…"}]
  input_flags         jsonb not null default '{}', -- pii_flags/injection_flags
  input_hash          text not null,               -- sha256(text) for cache
  created_at          timestamptz not null default now(),
  unique (user_id, client_ref)
);
create index requirements_user_created_idx
  on public.requirements (user_id, created_at desc);

-- generations: one provider run against one requirement (aiqa/v1/generation
-- header + run metadata). Cases live in test_cases.
create table public.generations (
  id              uuid primary key default gen_random_uuid(),
  user_id         uuid not null references public.users(id) on delete cascade,
  requirement_id  uuid not null references public.requirements(id) on delete cascade,
  status          text not null default 'pending'
                  check (status in ('pending','succeeded','failed','quarantined')),
  summary         text check (char_length(summary) <= 200),
  assumptions     jsonb not null default '[]',
  open_questions  jsonb not null default '[]',
  coverage        jsonb,                           -- aiqa/v1/coverage-report
  quality         jsonb,                           -- {score, breakdown, note}
  provider        text not null,                   -- 'groq'|'workers-ai'|'mock'
  model           text not null,                   -- pinned model id, never 'latest'
  prompt_version  text not null,                   -- e.g. 'generate-v1'
  schema_version  text not null default 'aiqa/v1',
  repair_attempts int  not null default 0 check (repair_attempts between 0 and 1),
  validation_errors jsonb not null default '[]',
  input_tokens    int, output_tokens int,
  cost_usd        numeric(10,6) not null default 0,
  latency_ms      int,
  cache_hit       boolean not null default false,
  idempotency_key text,                            -- client-supplied, see §5.5
  created_at      timestamptz not null default now(),
  unique (user_id, idempotency_key)
);
create index generations_user_created_idx
  on public.generations (user_id, created_at desc);
create index generations_cache_idx
  on public.generations (prompt_version, status);  -- + requirement input_hash join

-- test_cases: generated cases (aiqa/v1/test-case), draft → approved/rejected
create table public.test_cases (
  id            uuid primary key default gen_random_uuid(),
  user_id       uuid not null references public.users(id) on delete cascade,
  generation_id uuid not null references public.generations(id) on delete cascade,
  case_ref      text not null,                     -- 'TC-001' within generation
  title         text not null check (char_length(title) >= 1),
  type          text not null check (type in
                ('positive','negative','edge','boundary','security','accessibility')),
  priority      text not null check (priority in ('P0','P1','P2')),
  preconditions jsonb not null default '[]',
  steps         jsonb not null check (jsonb_typeof(steps) = 'array'
                                      and jsonb_array_length(steps) >= 1),
  expected      text not null check (char_length(expected) >= 1),
  test_data     jsonb not null default '{}',
  coverage_tags jsonb not null check (jsonb_typeof(coverage_tags) = 'array'
                                      and jsonb_array_length(coverage_tags) >= 1),
  source_refs   jsonb not null default '[]',       -- [{doc, chunk}] RAG citations
  risk          text,
  status        text not null default 'draft'
                check (status in ('draft','approved','rejected')),
  edited_by_user boolean not null default false,   -- human edits are first-class
  created_at    timestamptz not null default now(),
  updated_at    timestamptz not null default now(),
  unique (generation_id, case_ref)
);
create index test_cases_generation_idx on public.test_cases (generation_id, status);

-- approvals: human approval records (aiqa/v1/approval). Insert-only.
create table public.approvals (
  id                uuid primary key default gen_random_uuid(),
  user_id           uuid not null references public.users(id) on delete cascade,
  generation_id     uuid not null references public.generations(id) on delete cascade,
  reviewer          text not null check (char_length(reviewer) >= 1),
  reviewer_user_id  uuid not null references public.users(id),
  approved_at       timestamptz not null default now(),  -- server clock, not client
  approved_case_ids jsonb not null check (jsonb_typeof(approved_case_ids) = 'array'
                                          and jsonb_array_length(approved_case_ids) >= 1),
  notes             text,
  created_at        timestamptz not null default now()
);
create index approvals_generation_idx on public.approvals (generation_id);

-- exports: every export attempt that passed the gate (refusals go to audit)
create table public.exports (
  id            uuid primary key default gen_random_uuid(),
  user_id       uuid not null references public.users(id) on delete cascade,
  generation_id uuid not null references public.generations(id) on delete cascade,
  approval_id   uuid not null references public.approvals(id),
  format        text not null check (format in ('csv','yaml')),
  schema_version text not null,                    -- 'aiqa/v1' or 'aiqa.playwright-plan/v1'
  case_count    int  not null check (case_count >= 1),
  content_hash  text not null,                     -- sha256 of file bytes
  created_at    timestamptz not null default now()
);

-- eval_runs: golden-set runs (CI or manual). Service-role writes only.
create table public.eval_runs (
  id              uuid primary key default gen_random_uuid(),
  git_sha         text not null,
  prompt_version  text not null,
  provider        text not null,                   -- 'mock' until real provider
  model           text not null,
  golden_set_size int  not null check (golden_set_size >= 1),
  format_valid_pct    numeric(5,2),
  mean_coverage_recall numeric(4,3),
  duplicate_rate      numeric(4,3),
  injection_passed    boolean,
  latency_p50_ms  int, latency_p95_ms int,
  rows            jsonb not null default '[]',     -- per-item scores, no req text
  passed          boolean not null,                -- CI gate verdict, §8
  created_at      timestamptz not null default now()
);

-- audit_events: append-only who/what/when. No requirement text, ever.
create table public.audit_events (
  id          bigint generated always as identity primary key,
  user_id     uuid references public.users(id) on delete set null,
  event       text not null check (event in (
                'requirement.created','generation.requested',
                'generation.succeeded','generation.failed',
                'generation.quarantined','case.edited','case.rejected',
                'approval.created','export.created','export.refused',
                'auth.signed_in','account.deleted','quota.exceeded')),
  entity_type text, entity_id uuid,
  metadata    jsonb not null default '{}',         -- ids/counts/hashes/versions only
  request_id  text,                                -- correlates Worker logs
  created_at  timestamptz not null default now()
);
create index audit_user_created_idx on public.audit_events (user_id, created_at desc);

-- Row-level security: users see only their own rows. (Pattern shown once;
-- applied identically to requirements, generations, test_cases, approvals,
-- exports. eval_runs/audit_events: no user policies = service-role only.)
alter table public.users         enable row level security;
alter table public.requirements  enable row level security;
alter table public.generations   enable row level security;
alter table public.test_cases    enable row level security;
alter table public.approvals     enable row level security;
alter table public.exports       enable row level security;
alter table public.eval_runs     enable row level security;
alter table public.audit_events  enable row level security;

create policy users_self on public.users
  for all using (auth.uid() = id) with check (auth.uid() = id);
create policy requirements_own on public.requirements
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy generations_own on public.generations
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy test_cases_own on public.test_cases
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy approvals_own_select_insert on public.approvals
  for select using (auth.uid() = user_id);
create policy approvals_own_insert on public.approvals
  for insert with check (auth.uid() = user_id);
-- no UPDATE/DELETE policies on approvals/exports/audit_events: insert-only.
create policy exports_own_select on public.exports
  for select using (auth.uid() = user_id);
create policy exports_own_insert on public.exports
  for insert with check (auth.uid() = user_id);
```

Notes and deliberate omissions:

- **No `coverage_reports` table**: coverage/quality are deterministic
  functions of (lines, cases), stored as `jsonb` on the generation for
  display, recomputable any time. One less table to keep consistent.
- **No RAG tables yet.** Phase 3 adds a synthetic-corpus chunks table with
  a pgvector embedding column; designing it now would be guessing at
  chunking/embedding choices that golden evals should decide.
- **Quota counters** are queries, not a table: generations today per user
  (`count(*) where created_at >= date_trunc('day', now())`) and globally.
  At beta scale that is exact and free; a counters table is a scaling
  trigger (§11), not a day-one need.
- **Migrations** live in the repo as numbered SQL files applied in order;
  never edit an applied migration, always add a new one (§8).

## 5. API contracts [RECOMMENDATION]

REST, JSON, versioned by path prefix `/v1`. Payload shapes are the
existing schemas — the API adds IDs, timestamps, and run metadata around
them, never a second dialect. Base URL is the Worker origin; the Pages UI
is the only intended client in v1 (CORS allowlist = the Pages origin).

### 5.1 Endpoints

| Method & path | Purpose | Auth | Success |
|---|---|---|---|
| `GET /v1/health` | Liveness for uptime ping + keep-alive; no data, no auth | none | `200 {status:"ok", version}` |
| `POST /v1/generations` | Submit requirement, generate cases (the MVP loop) | JWT | `201` generation |
| `GET /v1/generations` | List own generations (paginated, newest first) | JWT | `200 {items, next_cursor}` |
| `GET /v1/generations/{id}` | One generation + cases + coverage + quality | JWT | `200` generation |
| `PATCH /v1/generations/{id}/cases/{case_ref}` | Human edit / reject a draft case | JWT | `200` test-case |
| `POST /v1/generations/{id}/approvals` | Record human approval of selected cases | JWT | `201` approval |
| `POST /v1/generations/{id}/exports` | Export approved cases (`csv` or `yaml`) | JWT | `200` file download |
| `GET /v1/me` | Own profile + today's quota usage | JWT | `200` |
| `DELETE /v1/me` | Delete account + all data (Phase 4 gate) | JWT | `204` |

Deliberately absent in v1: public/unauthenticated generation (the
in-browser mock demo covers anonymous try-out), file uploads, branded
Jira/TestRail exports, billing, webhooks, API keys for third parties.
Each is a [DECISION PENDING DIVYA] if ever proposed.

### 5.2 Request/response examples (schema IDs are the contract)

`POST /v1/generations` — request body is `aiqa/v1/requirement` verbatim:

```json
{
  "id": "REQ-001",
  "title": "Fictional clinic reschedule cutoff",
  "text": "A patient can reschedule a fictional clinic appointment up to 2 hours before its start. After that cutoff, the app shows a message to call the clinic.",
  "domain": "healthcare-synthetic",
  "max_cases": 12,
  "synthetic_confirmed": true
}
```

`201` response — `aiqa/v1/generation` + `aiqa/v1/coverage-report` +
run metadata (trimmed; cases are full `aiqa/v1/test-case` objects):

```json
{
  "id": "9b1d…uuid",
  "schema": "aiqa/v1/generation",
  "requirement_id": "REQ-001",
  "status": "succeeded",
  "summary": "Reschedule cutoff behaviour, 2 requirement lines.",
  "assumptions": ["Requirement text is synthetic and complete enough to test."],
  "open_questions": ["Confirm the exact error copy after the cutoff."],
  "lines": [
    {"id": "REQ-001-L1", "text": "A patient can reschedule a fictional clinic appointment up to 2 hours before its start"},
    {"id": "REQ-001-L2", "text": "After that cutoff, the app shows a message to call the clinic"}
  ],
  "input_flags": {"pii_flags": [], "injection_flags": [], "synthetic_only_reminder": true},
  "cases": [
    {"id": "TC-001", "title": "Happy path: reschedule before cutoff",
     "type": "positive", "priority": "P0",
     "preconditions": ["Synthetic test account and synthetic data only"],
     "steps": ["Open the fictional appointment", "Reschedule to a later slot"],
     "expected": "The new time is saved and shown to the user.",
     "test_data": {"note": "synthetic placeholder"},
     "coverage_tags": ["REQ-001-L1"], "source_refs": [],
     "risk": "Human review required before any real use.", "status": "draft"}
  ],
  "coverage": {"schema": "aiqa/v1/coverage-report", "mapped_lines": 2,
               "total_lines": 2, "gaps": [], "gap_texts": []},
  "quality": {"score": 82, "breakdown": {"coverage_30": 30, "type_balance_20": 20,
              "traceability_15": 7.5, "duplicates_inverse_15": 15,
              "format_validity_10": 10, "specificity_10": 10},
              "note": "Deterministic review aid. Score is not a coverage guarantee."},
  "run": {"provider": "groq", "model": "<pinned-model-id>",
          "prompt_version": "generate-v1", "repair_attempts": 0,
          "input_tokens": 0, "output_tokens": 0, "cost_usd": 0,
          "latency_ms": 0, "cache_hit": false, "mock": false},
  "created_at": "2026-12-28T15:00:00Z"
}
```

(Token/latency values above are illustrative placeholders, not measured
numbers. `"mock": true` plus a UI banner is mandatory whenever the mock
lane served the response — mock output is never passed off as AI output.)

`POST /v1/generations/{id}/approvals` — request names case IDs; the
server stamps reviewer identity from the JWT and `approved_at` from its
own clock (the client can never forge either). Response is
`aiqa/v1/approval`:

```json
// request
{"approved_case_ids": ["TC-001", "TC-002"], "notes": "Reviewed against REQ-001."}
// 201 response
{"schema": "aiqa/v1/approval", "id": "c41a…uuid", "reviewer": "Divya",
 "approved_at": "2026-12-28T15:05:00Z",
 "approved_case_ids": ["TC-001", "TC-002"], "notes": "Reviewed against REQ-001."}
```

`POST /v1/generations/{id}/exports` — `{"format": "csv"}` or
`{"format": "yaml"}`; returns the file (`text/csv` /
`application/yaml`, `Content-Disposition: attachment`) containing
**approved cases only**, CSV formula-neutralised, YAML under schema
`aiqa.playwright-plan/v1` with TODO selectors — byte-for-byte the same
rules `exporters.py` enforces today.

### 5.3 Errors

One envelope for every failure; `code` is stable for clients, `message`
is human copy, `request_id` correlates with logs/audit:

```json
{"error": {"code": "approval_required",
           "message": "Export refused: no human approval covers these cases.",
           "request_id": "req_…", "details": {}}}
```

| HTTP | `code` | When |
|---|---|---|
| 400 | `validation_failed` | Body fails its `aiqa/v1/*` schema (`details` lists fields) |
| 400 | `synthetic_not_confirmed` | `synthetic_confirmed` is not `true` |
| 401 | `unauthenticated` | Missing/expired JWT |
| 403 | `approval_required` | Export without a covering approval (audited) |
| 404 | `not_found` | Unknown ID **or another user's ID** (RLS makes them indistinguishable — deliberate) |
| 409 | `idempotency_conflict` | Same `Idempotency-Key`, different request body |
| 413 | `requirement_too_large` | Text > 8,000 chars |
| 429 | `rate_limited` | Per-user/IP/global cap hit; `Retry-After` header set |
| 502 | `generation_invalid` | Provider output failed validation after 1 repair retry; quarantined, never shown as valid |
| 503 | `provider_unavailable` | All lanes down including mock (should be near-impossible) |

PII/injection flags are **warnings in a 201**, not errors: the human gate
decides, exactly as `scan_input()` behaves today. The one hard refusal is
export without approval.

### 5.4 Auth and rate limits

- **Auth [RECOMMENDATION]:** Supabase Auth, email magic link first
  (social login later only if users ask). UI holds the session; every API
  call sends `Authorization: Bearer <JWT>`; the Worker verifies the JWT
  on **every** endpoint except `GET /v1/health`, then queries Postgres
  under RLS as that user. Service-role key exists only as a Worker secret.
- **Rate limits [RECOMMENDATION], stricter than the provider's** so one
  abuser cannot burn the day's free quota: per-user **5 generations/day**
  in beta ([FACT] free-stack estimate: ~100 generations/day on a
  constrained Groq model ≈ 100 users × 1; 5/day/user is the beta cap it
  recommends), per-IP burst limit on auth + generation endpoints, and a
  **global daily generation budget** counter that flips the router to
  labelled mock instead of failing. Limits return `429` + `Retry-After`
  and are visible via `GET /v1/me` so the UI can show remaining quota.
- No anonymous LLM calls, ever. Anonymous visitors get the in-browser
  mock demo only.

### 5.5 Idempotency

`POST /v1/generations` accepts an `Idempotency-Key` header (client UUID
per submit attempt). The Worker stores it on the generation row
(`unique (user_id, idempotency_key)`); a retry with the same key + same
body returns the original `201` payload instead of generating (and
billing quota) twice; same key + different body → `409`. Approvals and
exports are naturally safe to repeat: a duplicate approval is a new
insert-only record (harmless, audited), and exports are read-only file
generation recorded in `exports`. Cache hits (§3.5) are separate from
idempotency: cache is keyed by input hash + prompt version across users'
identical synthetic inputs, and a cache hit still creates the requesting
user's own rows.


## 6. Generation router [RECOMMENDATION]

**Decision: Groq primary → Workers AI fallback → deterministic mock
final fallback, always labelled.** This merges doc 05 (Groq → Workers AI)
and the free-stack plan (Groq → mock): two real lanes for resilience, and
the mock guarantees the product never hard-fails at $0.

- Temperature 0–0.2; model ID pinned in config, never "latest" ([FACT]
  Groq free limits are per-model — e.g. some models ~10 requests/minute,
  ~100 requests/day — and change; exact limits for the chosen model are
  verified and recorded at signup).
- Workers AI free limits are **not** in the free-stack plan, so no number
  is claimed here: verify at Cloudflare signup; if its free terms don't
  fit, the chain degrades to Groq → mock with zero redesign (provider
  abstraction, §3.2).
- One repair retry (`prompts/repair-v1.md`) on schema-invalid output,
  then quarantine: status `quarantined`, `502 generation_invalid`, raw
  output kept out of the UI and out of exports, audit event written.
- Fallback triggers: provider 429, timeout, 5xx, or global budget
  exhausted. Fallback is recorded in `generations.provider` and shown in
  the UI whenever the mock lane served ("demo generator — AI quota
  reached, try again later").
- Prompt = versioned file (`prompts/generate-v1.md`): stable prefix
  first (cacheable), requirement as delimited data, JSON-only output
  matching `aiqa/v1/generation`, assumptions/open questions instead of
  invented behaviour. No tools, no browsing, no code execution.

## 7. ADR table — one decision per tool/service

Cost column: everything is **$0 on free tiers** until a §11 trigger
fires; limits are [FACT] from the free-stack plan only. "Verify" = the
free-stack plan flags it for re-check at signup because terms move.

### 7.1 Language: TypeScript product + Python evals [RECOMMENDATION]

- **Decision:** TypeScript for UI + Worker + Playwright-facing code;
  Python stays for evals/CLI (the existing `src/aiqa` lane).
- **Alternatives:** Python/FastAPI product (documented fallback in
  README; free hosting cold-starts ~1 min and doesn't run on Workers);
  TypeScript everywhere including evals (throws away the working,
  tested Python core for no gain).
- **Why:** Workers are TypeScript-native; one language across UI/API/
  Playwright YAML consumers; schemas are language-neutral so the ~400-line
  core ports against the same contracts, tests, and golden set.
- **Cost/limits:** $0; no vendor. **Reversibility:** high until the
  Worker/UI are built (Week 2); after that, medium — but schemas, prompts,
  golden set, and DB all survive a language reversal.
- **[DECISION PENDING DIVYA]:** final language confirmation is hers
  . TypeScript build follows approval.

### 7.2 Hosting/compute: Cloudflare Pages + Workers [RECOMMENDATION]

- **Decision:** Pages for landing/demo/app UI, Workers for the API.
- **Alternatives rejected:** **Vercel Hobby** — [FACT] free but
  **non-commercial use only** (100 GB bandwidth, 1M CDN requests); a real
  outside product outgrows the licence on day one. **GitHub Pages** —
  [FACT] free for public repos but **not for commercial SaaS / online
  business use** (1 GB site, 100 GB/month soft bandwidth); fine for docs,
  wrong for the product. **Netlify Free** — [FACT] 300 credits/month hard
  cap (pauses rather than bills; production deploy 15 credits, bandwidth
  20 credits/GB ≈ 20 deploys *or* 15 GB if spent on one thing alone);
  kept as the named fallback host, not the primary, because it is tighter
  than Cloudflare. **Hugging Face Spaces** — [FACT] static free, compute
  Spaces paid; no advantage over Pages.
- **Why Cloudflare:** [FACT] Pages Free: 500 builds/month, 20,000 files,
  25 MiB max file, unlimited static requests, Pages Functions 100,000
  requests/day. Workers Free: 100,000 requests/day, 10 ms CPU/request
  (the real constraint — hence the thin-Worker design, §3.4). No
  non-commercial trap on the free tier [verify terms at signup and
  screenshot the pricing page into the repo, per free-stack plan].
- **Cost:** $0. **Reversibility:** high — static UI + standard
  fetch-handler Worker + Postgres elsewhere; Netlify is the exit ramp.
- **[DECISION PENDING DIVYA]:** Cloudflare account creation (hers, 2FA,
  no card) at Phase 1.

### 7.3 Database/auth: Supabase Postgres over Cloudflare D1 [RECOMMENDATION]

- **Decision:** Supabase Postgres + Auth + RLS (+ pgvector in Phase 3).
- **Alternative:** Cloudflare D1 — [FACT] 10 databases, 500 MB per
  database, 5 GB total storage; one-vendor simplicity with Pages/Workers,
  but no bundled auth and no RLS-equivalent per-user policy engine, so
  auth + row scoping would be hand-built in the Worker (more code, more
  ways to leak user B's data to user A).
- **Why Supabase:** [FACT] free tier bundles 500 MB database, 1 GB file
  storage, 5 GB egress, 50,000 monthly active auth users, 2 projects.
  Auth + RLS + Postgres in one project is the least custom security code
  we can ship, and plain Postgres is maximally portable.
- **Known cost:** [FACT] free projects **pause after inactivity**
  (wake-up delay / manual restore; exact policy verify at signup).
  Mitigations are designed in, not hoped for: keep-alive ping (§7.8),
  weekly export + tested restore, and the mock demo keeps working even
  if the DB is asleep.
- **Cost:** $0. **Reversibility:** medium-high — schema is vanilla
  Postgres; moving to any Postgres host is dump/restore. Moving to D1
  later would mean rewriting RLS as Worker checks, which is exactly why
  we don't start there.
- **[DECISION PENDING DIVYA]:** Supabase account (hers, 2FA, no card) at
  Phase 2.

### 7.4 LLM: Groq primary, Workers AI + mock fallback [RECOMMENDATION]

Covered in §6. Alternatives: single provider with hard failure (rejected:
quota wall = dead product); four-lane router from early research
(rejected in doc 05: add lanes only on evidence); paid provider (rejected
until a §11 trigger + the owner's spend approval). [FACT] Groq free limits
are per-model and change; pin the model ID, verify limits at signup,
record them in doc 10. **Reversibility:** high — provider abstraction.
**[DECISION PENDING DIVYA]:** Groq account + key into vault (hers) in
Week 1.

### 7.5 Analytics: PostHog [RECOMMENDATION]

- **Decision:** adopt at Phase 1 for landing/demo funnel events only.
- [FACT] 1M events/month, 1 project, no card required. Hard rule:
  **no requirement text, case text, or emails in event properties, ever**
  — event names + counts only (`demo_started`, `generation_completed`,
  `export_downloaded`).
- **Alternative:** no analytics (rejected: beta decisions need funnel
  data) / self-hosted (rejected: ops burden at $0). **Reversibility:**
  high; events are fire-and-forget. **[DECISION PENDING DIVYA]:** account
  at Phase 1.

### 7.6 Errors: Sentry [RECOMMENDATION]

- **Decision:** adopt at Phase 4 (when real users exist), Worker + UI.
- [FACT] free: 5,000 errors/month, 1 user. Payloads scrubbed of
  requirement text/PII before send (§9); a Sentry event must never become
  a data leak with a stack trace attached.
- **Alternative:** logs only (rejected for beta: no alerting/dedup).
  **Reversibility:** high. **[DECISION PENDING DIVYA]:** account at
  Phase 4.

### 7.7 Email: Resend [RECOMMENDATION]

- **Decision:** adopt at Phase 4 for transactional mail (invites,
  auth-adjacent mail if Supabase's built-in mail proves insufficient).
- [FACT] free: 3,000 emails/month, 100/day — enough for beta; hitting
  100/day is an upgrade trigger, not a surprise (§11). No marketing mail
  in v1, so no list/consent machinery yet.
- **Reversibility:** high (one API call site). **[DECISION PENDING
  DIVYA]:** account at Phase 4; sending domain only if she already owns
  one (buying a domain is spend = approval).

### 7.8 LLM traces + uptime: Langfuse, UptimeRobot [RECOMMENDATION]

- **Decision:** Langfuse for generation traces (prompt version, model,
  tokens, latency, validation outcome) from Phase 3; UptimeRobot for
  `GET /v1/health` checks + the Supabase keep-alive ping from Phase 4
  (earlier if the pause bites in beta).
- **Honesty note:** neither service's free limits are verified in the
  free-stack plan, so **no limits are claimed here**. Both are
  verify-at-signup: if terms/limits don't fit $0/no-card, we fall back to
  what we already own — `generations` + `audit_events` rows are a
  complete trace record, and a GitHub Actions cron can ping health.
  Langfuse core is MIT (doc 07 license list; cloud terms separate).
- **Trace content rule:** metadata only by default (IDs, versions,
  tokens, latency, scores). Prompt/completion text stays out unless
  Divya explicitly enables it for synthetic debugging.
- **Reversibility:** high; both are observers, not dependencies.
  **[DECISION PENDING DIVYA]:** accounts at their phases.

### 7.9 CI/source: GitHub + GitHub Actions [RECOMMENDATION]

- **Decision:** keep the existing private repo; Actions runs tests +
  schema checks + eval gate on every PR, deploys Pages on merge to main
  behind the owner's merge gate (§8). [FACT/VERIFY] private-repo free
  minutes/terms must be verified at setup (free-stack plan); workflows
  stay small because the test suite is stdlib-fast.
- **Reversibility:** high. No new account needed.

## 8. Development framework standards [RECOMMENDATION]

- **Schema-first.** Any contract change starts in `schemas/` (new `$id`
  version for breaking changes: `aiqa/v2/…`), then code in both lanes,
  then DB check constraints, then tests. TypeScript types are generated
  from the JSON Schemas (one codegen step in CI; generated files are
  never hand-edited) so UI/Worker/Python cannot drift apart.
- **Prompt versioning.** Prompts are immutable versioned files
  (`generate-v1.md` → `generate-v2.md`, never edit in place). Every
  generation row records `prompt_version` + pinned `model`. A prompt or
  model change ships only with a before/after golden-eval report
  (doc 08) showing no regression; rollback = pin the previous version.
- **Testing pyramid.** (1) Unit: Python `unittest` today (13 tests),
  TypeScript unit tests for Worker validation/scoring/gate mirroring the
  same cases. (2) Contract: every schema has valid + invalid fixtures;
  API responses validated against `aiqa/v1/*` in tests. (3) Golden evals:
  8 items today → 24 by Week 4; CI gate blocks merge on format validity
  < 100%, coverage-recall drop > 5 points, or injection-case failure
  (doc 08). (4) Security tests: approval-gate refusals, RLS proof
  (user A cannot read user B), rate-limit and idempotency behaviour,
  CSV formula neutralisation — each as an automated test, not a manual
  promise. (5) One end-to-end smoke (demo loop) before any deploy.
- **CI gates (every PR):** unit + contract tests, golden eval subset
  (full set on prompt/schema/model change), secret scan, dependency
  license check for anything new. **Human merge gate always** — CI green
  is necessary, never sufficient; no auto-merge.
- **Branching:** trunk-based. Short-lived feature branches off `main`,
  small reviewable PRs (per `AGENTS.md`: one phase at a time, least new
  code, reuse helpers first, no new dependency without asking +
  license-check recorded in doc 07). `main` is always deployable;
  deploys happen from `main` only, API changes need the owner's approval.
- **Migrations:** numbered SQL files in repo, forward-only, reviewed
  like code; test restore from the weekly export before Phase 6.
- **Definition of done:** tests + proof attached (command output,
  screenshot/trace), docs updated in the same change, decisions logged
  in doc 10. No proof = not done (`AGENTS.md`).

## 9. Logging, observability, security

### 9.1 Logging & observability [RECOMMENDATION]

- **Structured logs** from the Worker: one JSON line per request with
  `request_id`, route, status, latency, user ID (UUID only), provider,
  model, prompt version, token counts, cache/fallback flags. **Never**
  requirement text, case text, prompts, emails, or keys — IDs, counts,
  and hashes only (`SECURITY.md` rule, carried into hosted code).
- **Audit trail** in `audit_events` (§4) for every generation, approval,
  export, export refusal, quota hit, sign-in, and account deletion.
- **Metrics that matter at beta scale:** generations/day vs global
  budget, fallback rate by lane, validation-failure/quarantine rate,
  p50/p95 latency, approval rate, export rate, quality-score
  distribution, quota headroom per vendor (monthly 15-minute review,
  free-stack guardrail 5). Sources: DB counters + PostHog funnel +
  Sentry errors + Langfuse traces (§7.5–7.8).
- **Alerts go to Divya only** in beta: health check down, Sentry spike,
  quota at 50%/80% of any free cap, Supabase pause detected. One real
  test alert received is a Week 5 gate item (doc 06).

### 9.2 Security design (hosted) [RECOMMENDATION]

- Auth on every endpoint except `GET /v1/health`; JWT verified in the
  Worker; RLS as the second, independent line of defence (a Worker bug
  must not become a cross-user leak).
- Secrets only as Worker secrets / vault entries; service-role key and
  provider keys never reach the browser, repo, logs, or chat. Rotate on
  any suspicion; if a secret is ever committed: rotate first, purge
  history second, tell Divya (`SECURITY.md`).
- Input: 8,000-char cap, schema validation, PII/injection flags surfaced
  to the human, requirement treated as data (delimited, no tools),
  `synthetic_confirmed` required. Output: schema re-validation, unknown
  coverage tags invalid, CSV formula neutralisation, YAML values quoted
  with TODO selectors, exports approved-only.
- Transport/browser: HTTPS everywhere (platform-provided), CORS
  allowlist = Pages origin only, no third-party scripts/trackers in the
  app UI beyond the chosen analytics, security headers on Pages.
- Abuse/cost: per-user + per-IP + global caps (§5.4), no card on file,
  spend alerts at the lowest vendor threshold, mock fallback instead of
  paid overflow. There is no "just upgrade" path in code.
- Privacy: synthetic-only terms + banner, privacy/terms pages and
  account/data deletion before public beta (doc 06 Week 5 gate),
  data export for the user on request, retention = until user deletes
  (beta; revisit before charging anyone).
- Supply chain: license-check every dependency before install (doc 07
  appendix), minimal dependency count, weekly dependency audit once
  hosted, lockfiles committed.

### 9.3 Zero-loose-ends security checklist

the owner's instruction: **absolutely no loose ends in security.** Every item
below is either **CLOSED NOW** (done in this repo, with evidence) or
**GATED** (cannot be done until a named trigger, with a named owner and
an exact verification method). Nothing is "TODO later" without a trigger.

| # | Item | Status | Owner | Trigger | Verification / evidence |
|---|---|---|---|---|---|
| S1 | No secrets in tracked files | CLOSED NOW | Owner | — | Secret-pattern scan: 54 tracked files, 0 hits (API-key/private-key patterns); re-run in CI once CI exists (S18) |
| S2 | `.gitignore` blocks secrets | CLOSED NOW | Owner | — | `.gitignore` covers `.env`, `.env.*` (except `.env.example`), `*.pem`, `*.key`, `credentials*`, `*secret*`, `backups/`, `*.local.json`; no `.env`/key file tracked (`git ls-files` check) |
| S3 | `.env.example` names only, no values | CLOSED NOW | Owner | — | File lists variable names with empty/placeholder values only |
| S4 | `SECURITY.md` policy + reporting path | CLOSED NOW | Owner | — | `SECURITY.md` in repo root; pointer to this checklist added |
| S5 | Approval gate enforced in code | CLOSED NOW | Owner | — | `exporters.require_approval()` + 4 gate tests (refused w/o approval, refused while draft, allowed after, reviewer/IDs required); 13 tests pass |
| S6 | CSV formula-injection neutralisation | CLOSED NOW | Owner | — | `_csv_safe()` prefixes `= + - @ tab CR`; unit test `test_csv_formula_neutralised` |
| S7 | PII-pattern flags (SSN-like/email/phone-like) | CLOSED NOW | Owner | — | `validation.scan_input()`; unit test `test_pii_and_injection_flags`. Flags warn the human; not proof of PII |
| S8 | Prompt-injection flags + requirement-as-data | CLOSED NOW | Owner | — | Injection markers in `scan_input()`; golden item GOLD-005 injection case asserted in tests; prompt template delimits requirement as data, no tools |
| S9 | Input caps (8,000 chars, ≤20 cases) | CLOSED NOW | Owner | — | Schema caps + `validation.py` caps; oversize/empty unit tests |
| S10 | Output re-validation, unknown coverage tags invalid | CLOSED NOW | Owner | — | `validate_generation()`; unit test `test_unknown_coverage_tag_invalid` |
| S11 | YAML export: quoted values, TODO selectors, no invented selectors/sleeps | CLOSED NOW | Owner | — | `export_playwright_yaml()` + test assertions |
| S12 | Demo page: no external assets, no backend, no data leaves browser | CLOSED NOW | Owner | — | `docs/overview.html` scan: 0 external `http(s)` refs, 0 external script/link/img sources; mock generator in-page, labelled demo |
| S13 | Synthetic-only + no-HIPAA-claim statements | CLOSED NOW | Owner | — | README, docs 04/07, `SECURITY.md`, demo copy; schema `synthetic_confirmed` field |
| S14 | Employer-IP separation (no employer code/data/names) | CLOSED NOW | Divya + tim | — | Repo contains original synthetic material only (doc 07); pre-launch history scan is S27 |
| S15 | Auth design for hosted API (JWT every endpoint, RLS, service-role server-only) | CLOSED NOW (design) | Owner | Implementation at Phase 2 | §5.4 + §4 RLS policies in this document; implementation proof = S20 |
| S16 | Rate-limit/quota design (per-user 5/day beta, per-IP, global budget, mock fallback) | CLOSED NOW (design) | Owner | Implementation at Phase 3 | §5.4 + §6 in this document; implementation proof = S21 |
| S17 | Error/log hygiene design (no requirement text in logs/analytics/errors/traces) | CLOSED NOW (design) | Owner | Implementation Phases 1–4 | §9.1–9.2 + §7.5–7.8; proof = S22 log inspection |
| S18 | CI: tests + schema + eval gate + secret scan on every PR | GATED | Owner | Phase 5 / first hosted deploy, whichever first; needs GitHub Actions terms verified | Workflow file in repo + a PR showing all checks green + a deliberately planted fake secret in a test branch proving the scan blocks |
| S19 | Vendor accounts: 2FA on, no card on file, personal email, keys to vault only | GATED | Account owner | Each phase's signup (§10), one vendor at a time | Written confirmation commit per vendor: 2FA on, no card, key in vault, free limits/terms screenshot in repo (free-stack setup steps) |
| S20 | RLS proof: user A cannot read/write user B's rows | GATED | Owner | Phase 2, before any second user exists | Automated test with two test users against every table; test output attached to doc 06 checklist |
| S21 | Rate limits + global budget enforced; mock fallback labelled | GATED | Owner | Phase 3, before real provider key is used | Test: exceed per-user cap → `429`; exhaust global budget in staging → labelled mock response, no provider call |
| S22 | Log/analytics/error payload inspection (no requirement text) | GATED | Owner | Phases 1/3/4 as each tool is added | Generate with a unique synthetic marker string; grep Worker logs, PostHog events, Sentry event, Langfuse trace — marker absent everywhere except DB row |
| S23 | CORS allowlist + security headers on Pages/Worker | GATED | Owner | Phase 1 (Pages) / Phase 2 (Worker) | `curl -i` evidence: disallowed origin rejected; headers present; recorded in doc 06 |
| S24 | Supabase pause mitigation (keep-alive) + weekly export + tested restore | GATED | tim (build) + Divya (approve schedule) | Phase 2 signup | Keep-alive ping running; restore drill into a scratch project with row counts matching export; dated evidence in doc 06 |
| S25 | Privacy/terms pages + synthetic-only banner + account/data deletion (`DELETE /v1/me`) | GATED | Divya (approve copy) + tim (build) | Before Phase 6 beta invite to any outside user | Pages live at stable URLs; deletion test: account + rows gone, audit event retained without personal data |
| S26 | Provider terms re-check (free-tier training/review, commercial use) | GATED | tim (research) + Divya (approve) | At each signup AND before charging anyone | Terms summary + screenshot committed per vendor; synthetic-only rule holds regardless of terms |
| S27 | Pre-launch IP/name checks (web, USPTO, GitHub, npm, domain, handles) + git-history employer-artifact scan | GATED | tim (search) + Divya (decide name/license) | Before any public launch or repo visibility change | Checklist in doc 07 appendix ticked with evidence links; LICENSE decision recorded in doc 10 |
| S28 | Dependency audit cadence + license record for every new dep | GATED | Owner | First TypeScript dependency added (Phase 1/2) | Doc 07 license table updated in same PR as the dependency; weekly audit job or calendar check with dated notes |
| S29 | Incident basics: key rotation runbook, rollback drill, provider-kill drill | GATED | Owner | Week 5 gate, before public link (doc 06) | Drill evidence: rotated a test key, rolled back a deploy, killed provider lane → mock served; each dated in doc 06 |
| S30 | Spend guardrails live: vendor alerts at lowest threshold, quota counters at 50%/80%, monthly quota review | GATED | Divya (vendor settings) + tim (counters/review) | First vendor signup; review monthly thereafter | Screenshot of each vendor's alert setting in repo; monthly review note with usage numbers |

Rule for this table: an item moves GATED → CLOSED only with its
verification evidence attached (test output, screenshot, or dated drill
note). New security items discovered later get a row here in the same
change that discovers them — that is what "no loose ends" means in
practice.

## 10. Deployment phases [RECOMMENDATION]

Phases mirror the free-stack plan; architecture work slots into them.
Each phase's signup/spend/publish step is [DECISION PENDING DIVYA].

| Phase | Ships | Architecture work | Exit proof |
|---|---|---|---|
| 0 | Landing + in-browser mock demo | Done in repo (`docs/overview.html`) | Divya approves copy/name direction |
| 1 | Public landing on Cloudflare Pages + PostHog | Static deploy; funnel events; CORS/headers (S23) | Live `*.pages.dev` URL; no requirement text in analytics (S22) |
| 2 | Worker API + Supabase (Auth, RLS, schema §4) | JWT verify, CRUD endpoints, Workers 10 ms CPU spike test, keep-alive + export/restore | RLS proof (S20); CPU spike result recorded |
| 3 | Real generation: Groq → Workers AI → mock | Router, repair retry, cache, rate limits, Langfuse traces | Quota/mock-fallback tests (S21); golden evals vs real provider |
| 4 | Accounts polish, Resend email, Sentry, UptimeRobot | Magic-link UX, deletion flow, alerts to Divya | Test alert received; deletion test (S25) |
| 5 | CI/CD hardening | Actions gates (S18), rollback + provider-kill drills (S29) | Doc 06 Week 5 gate fully ticked with evidence |
| 6 | Invite-only beta, still $0 | Waitlist/invites, usage dashboard from DB + PostHog | Beta users generating within free quotas; monthly quota review running |

Custom domain only if Divya already owns one; buying one is spend.
Public (non-invite) signup is a separate [DECISION PENDING DIVYA] after
beta evidence exists.

## 11. Scaling triggers [RECOMMENDATION]

Stay at $0 until a trigger fires; each trigger names the first paid (or
architectural) step and still needs the owner's spend approval with amount.

| Signal | First step |
|---|---|
| Groq daily quota hit ≥3 days/week with real users waiting | Compare paid LLM tier vs second provider per-generation cost; present to Divya |
| Worker 100k req/day or 10 ms CPU regularly exceeded | Workers Paid (flat, predictable) — or move scoring client-side first if CPU is the binding constraint |
| Supabase 500 MB DB / 5 GB egress near cap, or pause pain in beta | Supabase Pro; before that, prune old generations + tighten keep-alive |
| Resend 100/day cap blocking auth/invites | Resend paid or auth-mail alternative |
| Sentry 5k errors/mo exceeded | Fix the errors first; paid only if real user impact |
| PostHog 1M events/mo approached | Sample/trim events before paying |
| Quota-count queries measurably slow | Add a counters table (designed in §4 notes) |
| RAG corpus outgrows synthetic starter set | pgvector already in Postgres; revisit chunking with evals |
| Paying customers exist | Re-verify **every** vendor's commercial terms; move anything non-commercial immediately; privacy/tax/terms review before charging |

[FACT] Until a trigger fires, the stack runs at $0/month for a beta of
roughly dozens-to-hundreds of users, bounded mainly by Groq's per-model
daily request cap (free-stack estimate).

## 12. Failure modes

| Failure | Behaviour by design | User sees |
|---|---|---|
| Groq 429 / timeout / 5xx | Router falls to Workers AI, then mock; event audited; quota counters updated | Normal result, or labelled demo-generator banner |
| All provider lanes down | Mock lane is in-process deterministic code; near-impossible to lose | Labelled mock result |
| Invalid model JSON | 1 repair retry → quarantine, `502`, never exported/shown as valid | "Generation failed validation — try again" + open questions if available |
| Prompt injection in requirement | Flagged, treated as data, schema constrains output, no tools to abuse | Warning flags + normal draft cases for human review |
| PII-like text pasted | Flags warn before/at generation; synthetic-only reminder; human decides | Warning naming the pattern type (never echoing the value in logs) |
| Supabase paused (free tier) | Keep-alive ping prevents most pauses; health check alerts Divya; demo still works | Brief wake-up delay or maintenance message, never data loss |
| Supabase data loss | Weekly export + tested restore (S24) | Restored history; audit trail shows the gap |
| Worker CPU limit hit | Thin-Worker design; spike-tested Phase 2; scoring is arithmetic | — (prevented; if hit, 500 + Sentry alert, fix by moving work client-side) |
| Abuser burns quota | Per-user/IP/global caps; global budget flips to mock; auth required for LLM | `429` + `Retry-After` for the abuser; labelled mock for everyone else |
| Secret leaked | Rotate first, purge history, tell Divya; no card on file caps financial blast radius | Nothing (keys are server-side only) |
| Bad prompt/model deploy | Prompt version pinning; eval gate; rollback to previous Pages/Worker deploy | Previous behaviour restored; generations record which version served them |
| Export attempted without approval | `403 approval_required`, audited as `export.refused` | Clear refusal message; approval flow one click away |
| Vendor changes free terms | Monthly re-verify (S30); portable choices (static UI, vanilla Postgres, provider abstraction) | Migration, not a shutdown |

## 13. Decision summary for Divya 

Tim's recommended decisions, each pending her approval where marked.
Approving this document approves the *direction*; signups, spend, and
publishing still happen phase by phase with her explicit go-ahead.

| # | Decision | Recommendation | Pending Divya? |
|---|---|---|---|
| D1 | Language | TypeScript product + Python evals (§7.1) | **Yes — final call hers** |
| D2 | Hosting/API | Cloudflare Pages + Workers (§7.2) | Yes — account creation |
| D3 | Database/auth | Supabase Postgres + Auth + RLS over D1 (§7.3) | Yes — account creation |
| D4 | LLM router | Groq → Workers AI → labelled mock (§6) | Yes — Groq account/key |
| D5 | Analytics/errors/email | PostHog / Sentry / Resend, phased (§7.5–7.7) | Yes — accounts at phase start |
| D6 | Traces/uptime | Langfuse + UptimeRobot, verify free terms first (§7.8) | Yes — accounts at phase start |
| D7 | Rejected hosts | Vercel Hobby + GitHub Pages (non-commercial traps); Netlify = fallback only (§7.2) | No — unless she overrides |
| D8 | API shape | REST `/v1`, schema-ID payloads, JWT auth, idempotency keys (§5) | No — unless she overrides |
| D9 | Beta shape | Invite-only, synthetic-only, 5 generations/user/day cap | **Yes — public-vs-invite is hers** |
| D10 | Spend | $0, no card anywhere, triggers in §11 | **Yes — any spend is hers** |

See also: [05 Architecture](05-architecture.md) (summary) ·
[free-stack & deployment plan](free-stack-and-deployment-plan.md) (verified
free tiers) · [06 Production readiness](06-production-readiness.md) ·
[07 Security & compliance](07-security-and-compliance.md) ·
[08 Evaluation plan](08-evaluation-plan.md) ·
[10 Decisions](10-decisions.md)


## Current flow
Requirement -> test cases -> coverage/duplicate score -> approval -> Selenium .NET/Playwright YAML automated scripts -> script/repo zip download -> demo run results -> Jira/Azure export. Architecture: Cloudflare Pages/Functions, Groq, Supabase, PostHog, logs/evals/alerts/monitoring.

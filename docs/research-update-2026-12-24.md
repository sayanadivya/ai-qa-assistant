# Research update — 2026-12-24

> **Start here:** [README](../README.md) · [SKILLS.md](../SKILLS.md) ·
> [Overview page](overview.html) · [01 Business case](01-business-case.md) ·
> [02 Problems & solutions](02-user-problems-and-solutions.md) ·
> [03 Personas & interviews](03-user-personas-and-interview-guide.md) ·
> [04 Product requirements](04-product-requirements.md) ·
> [05 Architecture](05-architecture.md) ·
> [06 Production readiness](06-production-readiness.md) ·
> [07 Security & compliance](07-security-and-compliance.md) ·
> [08 Evaluation plan](08-evaluation-plan.md) ·
> [09 Demo script](09-demo-script.md) · [10 Decisions](10-decisions.md)

**Date:** 2026-12-24 · **Owner:** Divya Sayana ·
**Status:** Portfolio-first QA project, synthetic data only, human approval
gate, private repo `sayanadivya/ai-qa-assistant`. Nothing deployed,
published, or connected to a live provider yet.

**How to read:** **[Decision]** = Divya's recorded choice. **[Fact]** =
verified in this repo or in the Dec 23–24, 2026 research. **[Recommendation]**
= judgement for Divya to accept or reject. **[Unknown / Placeholder]** =
not decided or not measured — never quote it as a result.

**Hard rules, unchanged:** synthetic data only; zero employer code, flows,
selectors, data, names, or metrics (no HSTM / CloudCME access); original
code/content only; no export-as-approved without a named human reviewer +
timestamp; no deploy, spend, publish, or push without Divya's approval.
Never claim fully autonomous testing, self-healing, complete coverage, or
HIPAA compliance. See [07 Security & compliance](07-security-and-compliance.md).

---

## 1. What happened Dec 23–24, 2026

### Dec 23 — direction and pre-work
- **[Decision]** Portfolio-first, not for sale. This is Divya's QA-specific
  project (#1); a second, separate product project follows the same
  docs 01–10 pattern. FDE is explored privately — no public FDE wording on
  LinkedIn until Divya approves it.
- **[Decision]** Week of Dec 23 is pre-work only: research, lists, prompts,
  scripts, plans, and starter structure. No signups or spending. The build
  becomes real in the week of Dec 28, on Divya's laptop, together.
- **[Fact]** Research covered: free tools / coding harnesses, a minimal-token
  prompt library, AI-QA/FDE job-market gaps (deployed LLM proof, customer
  discovery language, timed coding/SQL, agents/MCP proof, tracing), a
  product blueprint ("auditable test design, not autonomous testing"), and
  a production-readiness checklist Divya flagged as very important.
- **[Fact]** Positioning from that research: AI QA is the nearest fit for a
  Senior SDET with Playwright/YAML framework experience; FDE is the stretch
  direction the same portfolio evidence supports.

### Dec 24 — starter built, docs organized, research verified
- **[Fact] Starter base built locally** (pre-Week-1): language-neutral JSON
  Schemas (requirement, test case, generation, coverage report, approval);
  Python standard-library core (validation with PII / prompt-injection
  flags, deterministic quality score, coverage gaps, mock LLM, pipeline,
  golden-set scoring); human approval gate enforced in code; CSV
  (formula-prefix neutralised) + Playwright YAML plan
  (`aiqa.playwright-plan/v1`, TODO selectors, no sleeps) exporters for
  approved cases only; versioned prompt templates; synthetic examples.
- **[Fact] 13 unit tests passing** (`python3 -m unittest discover -s tests`),
  plus a full-loop mock-LLM demo (`scripts/demo.py`) and a golden-set smoke
  score (`scripts/run_evals.py`). No installs, no API key, $0. The demo
  proves pipeline shape and the approval gate — it does **not** prove
  generation quality, and mock scores must never be quoted as product quality.
- **[Fact] 8 original synthetic golden items** in `evals/golden/`, including
  prompt-injection and ambiguous-requirement cases. Target: 24 by Week 4
  (see [08 Evaluation plan](08-evaluation-plan.md)).
- **[Fact] Docs 01–10 written and organized in this repo only:**
  [01 business case](01-business-case.md) ·
  [02 user problems & solutions](02-user-problems-and-solutions.md) ·
  [03 personas & interview guide](03-user-personas-and-interview-guide.md) ·
  [04 product requirements](04-product-requirements.md) ·
  [05 architecture](05-architecture.md) ·
  [06 production readiness](06-production-readiness.md) ·
  [07 security & compliance](07-security-and-compliance.md) (license/IP
  checklist merged in) · [08 evaluation plan](08-evaluation-plan.md) ·
  [09 demo script](09-demo-script.md) · [10 decisions](10-decisions.md).
  [README](../README.md) is the index; [SKILLS.md](../SKILLS.md) records
  skills/workflows/agents and the hard rules.
- **[Fact] Private GitHub repo created:** `sayanadivya/ai-qa-assistant`
  under Divya's personal `@sayanadivya` account (snapshot pushes so far;
  local git history was not transferred). Employer-linked accounts are not
  used for this project.
- **[Fact] Week 1 prep pack, free-certifications verification, portfolio
  MVP scope/demo plan, and an FDE targets refresh** were researched and
  saved with the 6-week plan (outside this repo). Key findings are
  summarized in §2–§4 below; this file is the in-repo record.

## 2. Free certifications — verified findings (Dec 24)

- **[Fact]** Microsoft + LinkedIn *Career Essentials in Generative AI* is
  still free (through 2027 via LinkedIn's free-learning page), ~4 hours.
  Enter via the free-learning page; do not start a paid trial to reach it.
  Quick public signal, nontechnical depth — it does not substitute for the build.
- **[Fact]** Hugging Face *AI Agents Course* certification is free
  (Fundamentals = Unit 1; ~3–4 h/week per chapter). Strongest free
  technical certificate found; fits around Week 3. The Hugging Face MCP
  course is a post-plan (February) option, not stacked into the 6 weeks.
- **[Fact]** OpenAI Academy badges (e.g. *Evaluate AI Applications*,
  *Build with RAG*, ~170 min together) map directly onto the evals/RAG
  differentiator. They are badges/certificates of completion, explicitly
  not "certifications."
- **[Fact — corrections]** DeepLearning.AI short courses give **no free
  certificate** (accomplishment is PRO-gated; learning may be free during
  beta). Google AI Essentials is **not free**. AWS Certified AI Practitioner
  prep is partly free but the exam is **$100** — a February decision for
  Divya, not a Week 1 purchase.
- **[Recommendation]** Cap credential time at roughly 8–11 hours across the
  6 weeks; the project build is the portfolio proof, badges are support.
  Week 1 reality check: a ~4 h cert + laptop setup + first API script likely
  exceeds 5–7 h — cert-first vs build-first is Divya's call (§6).

## 3. Harness and provider — recommendation, labelled

- **[Recommendation] Primary harness: OpenCode** (MIT; free models / bring
  your own provider; lowest setup effort and ToS risk of the options
  checked). Re-confirm its LICENSE at install time, check the per-model
  privacy note before selecting any free model, and use synthetic/public
  portfolio code only on free models.
- **[Fact — correction]** free-claude-code is **AGPL-3.0-only, not MIT**:
  experiment only at most, never the foundation, never subscription-OAuth
  routing, never employer data. OmniRoute (MIT gateway) is more moving
  parts than a 5–7 h/week plan needs. See
  [07](07-security-and-compliance.md) for the license record.
- **[Recommendation] Single Week 1 provider: Groq** for the first
  structured-JSON call; planned router is Groq primary → Workers AI
  fallback (Week 2). Do not create keys for every provider in Week 1.
  Free-tier lanes that may train/review get synthetic data only — which is
  already the rule for everything in this project.
- **[Decision pending]** Divya confirms harness + provider on Monday (§6);
  nothing is installed or signed up for until she does.

## 4. Portfolio MVP scope

**The MVP loop:** synthetic requirement → schema-valid typed test cases
(positive / negative / edge / boundary) mapped to numbered requirement
lines → coverage gaps + transparent deterministic quality score →
**human approve gate** → export approved cases only (CSV + Playwright YAML plan).

- **In scope:** the loop above; golden evals (8 → 24) with a CI regression
  gate; synthetic-corpus RAG with citations (Week 3); auth + rate limits
  before any public link; deployed synthetic demo; 2-minute demo + case
  study whose numbers come only from the Week 4 eval report.
- **Out of scope (v1):** autonomous test execution, self-healing,
  agents/tool-calling, real customer/employer data, branded Jira/TestRail
  exports, uploads, user RAG corpus, billing.
- **[Recommendation] Planned production shape (not built):** Cloudflare
  Pages UI + Workers API (TypeScript), Supabase Postgres/pgvector/Auth with
  RLS, Groq → Workers AI router, Langfuse traces, Sentry + UptimeRobot.
  Free tiers only; recheck limits/terms at signup. Fallback documented in
  [05 Architecture](05-architecture.md): Python/FastAPI on Render.
- **Never cut** if a week slips: schema validation, human gate, golden
  eval, auth/rate limits, deploy proof, case study. Cut order is in
  [10 Decisions](10-decisions.md).
- **Roadmap:** 6 weeks, Mon Dec 28, 2026 – Sun Feb 7, 2027, 5–7 h/week —
  foundations → core loop → RAG + gate + exports → evals → deploy →
  package. Week-by-week detail is in the [README](../README.md).

## 5. Next steps

1. **Monday Dec 28:** laptop setup (§6 checklist) + open decisions (§7)
   recorded in [10 Decisions](10-decisions.md) before product code.
2. **Week 1:** name/IP check, language ADR, repo hygiene, one real provider
   structured-JSON call (Groq recommended), cert only if it fits the hours.
3. **Weeks 2–6:** per the roadmap in §4 / [README](../README.md), one phase
   at a time, evals before/after any prompt/model change, proof attached
   before anything is called done.
4. **Before any public link:** the full Week 5 gate in
   [06 Production readiness](06-production-readiness.md) — auth/RLS proof,
   rate limits, backup + tested restore, rollback + provider-kill drills.

## 6. Monday Dec 28, 2026 — laptop setup checklist

Device: **Divya's Surface Pro 7 (model 1866), 128 GB**, being reset fresh.
128 GB is tight, so the rule for Monday is minimal: **Chrome, VS Code, and
Git only initially.** No Docker, no Ollama/local models, no Node, no
extension packs, no extra accounts until the week each is first needed.
Divya creates/signs into every account herself; personal accounts only —
no employer account, code, or data on this setup path.

### Before / during the reset
- [ ] Confirm anything needed from the old install is backed up elsewhere
  before wiping; keep the charger plugged in for reset + updates.
- [ ] Finish Windows setup with Divya's personal account; run Windows
  Update until no more updates are offered; restart if asked.
- [ ] Check free disk space after updates and note it here / in
  [10 Decisions](10-decisions.md): ______ GB free of 128 GB.
  **[Recommendation]** Keep OneDrive selective/off for project folders so
  sync does not quietly eat the disk; revisit only if space allows.

### Install only these three (official sources)
- [ ] **Chrome** — sign in with Divya's personal Google account only.
- [ ] **VS Code** — default install; skip extension packs for now
  (Python extension is a later, explicit choice).
- [ ] **Git for Windows** — default options are fine; keep Git Credential
  Manager enabled so GitHub sign-in happens in the browser.

### GitHub + clone (personal account)
- [ ] In Chrome, sign in to GitHub as **`@sayanadivya`** (personal).
  Do not use any employer-linked account for this repo.
- [ ] Confirm the private repo `sayanadivya/ai-qa-assistant` is visible
  while signed in as `@sayanadivya`, and confirm its latest commit.
  **[Unknown]** Local work after the last snapshot push (including this
  research update) reaches GitHub only after a push Divya approves — if
  this file is missing from the clone, that push has not happened yet;
  do not treat the clone as stale/broken.
- [ ] Clone it into a short path, e.g. `C:\dev\ai-qa-assistant`:
  `git clone https://github.com/sayanadivya/ai-qa-assistant.git`
- [ ] Set personal git identity (Divya's own name/email) and confirm:
  `git config --global user.name` / `git config --global user.email`.
- [ ] Open the cloned folder in VS Code; read [README](../README.md),
  [SKILLS.md](../SKILLS.md), and this file first.

### Python check, then tests + demo
- [ ] Check what Python already exists before installing anything:
  `py --version` and `python --version` in a terminal.
  (A fresh Windows install may only have the Microsoft Store stub —
  if `python` opens the Store, that is the stub, not a real install.)
- [ ] Only if no real Python 3.10+ is present: install Python from
  python.org (3.10+; current stable is fine), ticking the py launcher /
  "Add python.exe to PATH" options. This is the one allowed extra install,
  because the starter core needs it. No pip packages are needed — the
  core is standard-library only.
- [ ] From the repo folder, run the tests (expect **13 tests, OK**):
  `py -m unittest discover -s tests -v`
  (Use `python` instead of `py` if that is what the check above found.)
- [ ] Run the demo and eval smoke score (mock LLM, no key, $0):
  `py scripts\demo.py` and `py scripts\run_evals.py`.
  Note: the demo rewrites the synthetic files in `examples/` — a modified
  `examples/sample-run.json` timestamp afterwards is expected, not damage.
- [ ] If anything fails, stop and capture the exact error text before
  changing settings or installing more tools.

### Explicitly not Monday
- [ ] No provider accounts/keys yet (Groq etc. come after the §7 decisions;
  keys then go to a secure vault / local `.env`, never the repo or chat).
- [ ] No Cloudflare/Supabase/Langfuse/Sentry accounts — each in the week it
  is first used. No harness install until Divya confirms OpenCode (§7).
- [ ] No push, publish, deploy, or spend without Divya's explicit approval.

**Monday definition of done:** fresh laptop with Chrome/VS Code/Git,
private repo cloned under `@sayanadivya`, Python 3.10+ confirmed,
13 tests green, demo + eval smoke run, §7 decisions recorded (or
explicitly deferred with a reason) in [10 Decisions](10-decisions.md).

## 7. Open decisions for Divya

1. **Language:** TypeScript product (UI + Worker + Playwright) + Python
   evals **[Recommendation]** vs Python product (FastAPI). The starter
   core does not lock this in — schemas are language-neutral, so porting
   is a rewrite against the same schemas/tests/golden set, not a redesign.
2. **Provider + harness:** single Week 1 provider (Groq
   **[Recommendation]**) and harness (OpenCode **[Recommendation]**, §3).
   One of each; no key collection spree.
3. **Cert vs build:** if Week 1 is ~5 h, Career Essentials cert first,
   build first, or cert split across Weeks 1–2? Also Dec 31 / Jan 1
   availability. **[Unknown]**
4. **Repo name final:** "AI QA Assistant" is a descriptive working name.
   Final name needs web / USPTO / GitHub / npm / domain / handle checks
   before any public launch (checklist in [07](07-security-and-compliance.md)).
5. **Public vs gated demo:** public signup vs gated demo account
   (Week 5 decision — note the preference now). Related: repo stays
   private until Divya decides otherwise; LICENSE stays
   private/proprietary unless she explicitly switches (e.g. to MIT).
6. **Framework metrics placeholders:** **[Placeholder — none assumed]**
   Any numbers about Divya's existing framework (suite size, runtime,
   coverage, time saved) enter this repo/resume/demo only if Divya
   supplies and approves them as shareable. Until then every metric slot
   stays a labelled placeholder, and demo/resume numbers come only from
   this project's own Week 4 eval report.
7. **Employer side-project policy:** **[Unknown]** Confirm what Divya's
   employer policy allows (personal device/accounts/time, IP assignment,
   disclosure duties) before public launch. Until confirmed, the safe
   default already in force stays: personal device + personal accounts,
   synthetic data, zero employer code/data/names/metrics.

---

*Sources for §2–§3: official provider pages checked Dec 24, 2026 in the
free-certifications and Week 1 prep research saved with the 6-week plan;
market figures in [01](01-business-case.md)/[02](02-user-problems-and-solutions.md)
are vendor surveys, labelled as such. Recheck free-tier limits, terms, and
licenses at signup/install time — they change.*

# Free stack & deployment plan — a real outside product at $0

**Direction (2026-12-24):** Divya wants this to become a real product for
outside users, built and run **entirely on free tiers** until validation /
revenue justifies spend. This supersedes the earlier "portfolio-first, not
for sale" framing in the README — **record the change in
[10 Decisions](10-decisions.md) on Monday** so the repo has one source of
truth. Nothing in this plan is deployed, signed up for, or spent yet.

**Labels used below:** `[FACT]` = verified against the official source
linked, Dec 2026 · `[ESTIMATE]` = our arithmetic/assumption, not a vendor
promise · `[RECOMMENDATION]` = a choice Divya can reverse · `[VERIFY]` =
must be rechecked at signup, because free tiers change.

**Hard rules that survive going public:** synthetic data only until a
privacy/security review says otherwise; human approval before any export is
treated as approved; no card on file anywhere (see $0 guardrails); no
employer/customer/patient data, ever; never claim fully autonomous,
self-healing, complete coverage, or HIPAA compliance.

## Recommended stack at a glance

| Layer | Choice | Why |
|---|---|---|
| Landing + demo + app UI | **Cloudflare Pages** (static) | Generous free limits, commercial use not banned on free tier `[VERIFY at signup]` |
| API | **Cloudflare Workers** (TypeScript) | Same platform as Pages, 100k req/day free `[FACT]` |
| Database | **Supabase Postgres** (Auth + RLS included) *or* **Cloudflare D1** | Supabase if we want auth+Postgres in one; D1 if we want one-vendor simplicity. Decide Phase 2 |
| LLM | **Groq free tier**, deterministic **mock fallback** | Fast, free, per-model rate limits `[FACT]`; mock keeps demo alive at $0 |
| Auth | **Supabase Auth** (if Supabase DB) | Bundled with the 50k MAU free tier `[FACT]` |
| Analytics | **PostHog** free | 1M events/mo, no card `[FACT]` |
| Email | **Resend** free | 3,000/mo, 100/day `[FACT]` — enough for auth-adjacent mail |
| Errors | **Sentry** free | 5k errors/mo, 1 user `[FACT]` |
| CI | **GitHub Actions** | `[VERIFY]` private-repo free minutes/terms at signup |
| Source | GitHub private repo (existing) | Already set up; no change |

## Verified free-tier facts (Dec 2026, official sources)

### Hosting / compute

- **Cloudflare Pages Free** `[FACT]`: 500 builds/month, 20,000 files,
  25 MiB max file size, static requests unlimited; Pages Functions
  100,000 requests/day.
  <https://developers.cloudflare.com/pages/platform/limits> ·
  <https://developers.cloudflare.com/pages/functions/pricing>
- **Cloudflare Workers Free** `[FACT]`: 100,000 requests/day, 10 ms CPU
  time per request. The 10 ms CPU cap is the real constraint — keep the
  Worker thin (validate, call Groq, persist); heavy scoring stays
  deterministic and cheap, or moves client-side.
  <https://developers.cloudflare.com/workers/platform/limits/>
- **Cloudflare D1 Free** `[FACT]`: 10 databases, 500 MB per database,
  5 GB total storage.
  <https://developers.cloudflare.com/d1/platform/limits/?cf_page=d1-control-plane%2F>
- **GitHub Pages** `[FACT]`: free for public repos; **not for commercial
  SaaS / online business use**; 1 GB site, 100 GB/month bandwidth soft
  limit. Fine for docs, wrong for the product.
  <https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits>
- **Vercel Hobby** `[FACT]`: free but **non-commercial use only**;
  100 GB bandwidth, 1M CDN requests. Great DX, but a real outside product
  outgrows the licence on day one.
  <https://vercel.com/pricing>
- **Netlify Free** `[FACT]`: 300 credits/month as a **hard cap** (site
  pauses rather than billing); production deploy 15 credits, bandwidth
  20 credits/GB. `[ESTIMATE]` 300 credits ≈ 20 deploys *or* 15 GB bandwidth
  if spent on one thing alone — workable, but tighter than Cloudflare.
  <https://docs.netlify.com/manage/billing/billing-for-credit-based-plans/how-credits-work/>
- **Hugging Face Spaces** `[FACT]`: static Spaces free; compute Spaces
  (Gradio/Docker on CPU/GPU) are paid. Static-only = no advantage over
  Cloudflare Pages for us.
  <https://huggingface.co/docs/hub/spaces-overview>

### Data / auth

- **Supabase Free** `[FACT]`: 500 MB database, 1 GB file storage, 5 GB
  egress, 50,000 monthly active auth users, 2 projects; free projects
  **pause after inactivity** (wake-up delay / manual restore — plan a
  keep-alive ping or accept cold starts). `[VERIFY]` exact pause policy
  at signup.
  <https://supabase.com/kb/faqs/platform/database-only-cost>

### AI

- **Groq free tier** `[FACT]`: rate limits are per model; e.g. some models
  allow ~10 requests/minute and ~100 requests/day. Exact limits vary by
  model and change — `[VERIFY]` the chosen model's limits at signup and
  pin the model ID in config, never "latest".
  <https://console.groq.com/docs/rate-limits>
  `[ESTIMATE]` At ~100 generations/day on a constrained model, that is
  ~100 outside users doing one generation each per day — plenty for a
  waitlist/beta, not for open public launch. Hence the mock fallback and
  per-user rate limits below.

### Product plumbing

- **Sentry Free** `[FACT]`: 5,000 errors/month, 1 user.
  <https://sentry.io/pricing/>
- **PostHog** `[FACT]`: 1M analytics events/month, 1 project, no card
  required. <https://posthog.com/pricing>
- **Resend Free** `[FACT]`: 3,000 emails/month, 100/day.
  <https://resend.com/pricing>

## The commercial-use trap (read before choosing "free")

`[FACT]` Two of the most popular free hosts **ban the exact thing Divya now
wants**: Vercel Hobby is non-commercial only, and GitHub Pages is not for
commercial SaaS. Building the product there means a forced migration (or a
terms violation) the moment a real outside user or a dollar shows up.
`[RECOMMENDATION]` Cloudflare Pages/Workers free tier is the default
precisely because it does not carry that trap `[VERIFY terms at signup and
screenshot the pricing page into the repo]`. Netlify Free is the fallback
(hard credit cap = no surprise bill, but tighter). Re-check every vendor's
commercial-use terms at signup and again before charging anyone — free
tiers are marketing, and terms move.

## Phased plan

### Phase 0 — Landing + synthetic demo (no accounts, $0) ← done in repo
- `docs/overview.html` is now a standalone product landing page with an
  **interactive synthetic demo in the browser**: requirement → typed test
  cases → coverage map/gaps → human approval → CSV/YAML export. No
  backend, no external assets, clearly labelled demo/mock.
- Exit criteria: Divya approves copy/name direction; demo runs by opening
  the file.

### Phase 1 — Public landing on Cloudflare Pages
- Divya creates the Cloudflare account herself (Monday steps below), no
  card. Deploy only the dedicated `site/` folder (landing + demo as `site/index.html`, security headers in `site/_headers`) — never `docs/`, so internal docs stay private. Pages settings: framework preset None, build command empty, output directory `site`. Done 2026-12-24 with Divya approval: Cloudflare account sayanadivya@gmail.com (email verified, no card), GitHub app access only to sayanadivya/ai-qa-assistant, Pages project ai-qa-assistant, branch main, output `site`, live at https://ai-qa-assistant.pages.dev/ and verified loading. PostHog not added yet.
- Custom domain only if Divya already owns one — **buying a domain is
  spend, needs explicit approval**; the free `*.pages.dev` subdomain is
  fine for beta.
- Add PostHog (1 project, no card) for page/demo-funnel events only;
  no requirement text in analytics events, ever.

### Phase 2 — API + database (Workers + D1 *or* Supabase)
- `[RECOMMENDATION]` Start with **Supabase** (Postgres + Auth + row-level
  security in one free project) and a thin **Cloudflare Worker** API in
  front of it; choose **D1** instead only if one-vendor simplicity beats
  bundled auth. Either way: auth on every endpoint, input validation,
  per-user rate limits, synthetic-data-only banner + terms.
- Schema mirrors `schemas/*.json` in this repo — the JSON Schemas stay the
  contract; the DB stores requirement, generation, cases, coverage,
  approval (reviewer + timestamp), export events.
- Mind the 10 ms Worker CPU cap `[FACT]`: no heavy parsing/scoring in the
  Worker; deterministic scoring is small arithmetic, LLM calls are I/O
  wait, not CPU. Spike-test this first (already in the roadmap).
- Supabase pause risk `[FACT]`: add a scheduled keep-alive read
  (GitHub Actions cron `[VERIFY]`) or accept wake-up latency in beta.

### Phase 3 — Real generation: Groq + mock fallback
- Groq free tier as primary; **deterministic mock generator as automatic
  fallback** on 429/timeout, clearly labelled in the UI ("demo generator —
  AI quota reached, try again later") so the product never hard-fails.
- Server-side rate limits stricter than Groq's (per user + per IP + global
  daily budget counter in DB) so one abuser cannot burn the day's quota.
  `[ESTIMATE]` Cap beta users at ~5 generations/day until real usage data
  exists.
- Schema-validate every model response; one repair retry; invalid output
  is rejected, never shown as valid. Golden-set evals gate every prompt /
  model change (see [08 Evaluation plan](08-evaluation-plan.md)).
- Prompt-injection + PII flags from the starter core carry over;
  requirement text is data, never instructions.

### Phase 4 — Accounts, email, monitoring
- Supabase Auth (email magic link first; social login later). Resend for
  transactional mail within 100/day `[FACT]`; if auth mail volume nears
  the cap, that is an upgrade trigger, not a surprise.
- Sentry free for errors (5k/mo `[FACT]`); scrub requirement text and
  PII from error payloads before send.
- Uptime check on the landing + API health endpoint (free tier of any
  pinger `[VERIFY]`); alert goes to Divya only.

### Phase 5 — CI/CD
- GitHub Actions: unit tests + golden evals on every PR; deploy Pages on
  merge to main only, behind Divya's merge gate. `[VERIFY]` Actions free
  minutes for a private repo and current terms at setup; keep workflows
  small (tests are stdlib-fast) to stay inside any cap.
- No auto-merge, no auto-deploy of API changes without Divya approval.

### Phase 6 — Beta with outside users (still $0)
- Invite-only waitlist (Resend for invites), synthetic-data-only terms,
  feedback loop, usage dashboard from PostHog + DB counters.
- Publish pricing *intent* only when an upgrade trigger fires — charging
  money changes tax/terms/privacy obligations; that is a deliberate
  decision, not a config flip.

## $0 guardrails (non-negotiable)

1. **No card on file** at any vendor while on free tiers. If a vendor
   demands a card for the free tier, we do not use that vendor.
2. Prefer **hard caps that pause** (Netlify-style) over soft caps that
   bill; where only soft caps exist, set vendor spend alerts at the
   lowest threshold and our own usage counters at 50% / 80% of quota.
3. Global daily generation budget in code; mock fallback instead of paid
   overflow. There is no "just upgrade" path in code.
4. Rate-limit per user/IP from day one; auth required before any LLM call.
5. Monthly 15-minute quota review: check each dashboard, screenshot usage
   into the repo, re-verify free-tier terms `[VERIFY]`.
6. Keys in env/vault only, never in repo, logs, or chat. Rotate on any
   suspicion.
7. Any spend — domain, paid tier, model credits — needs Divya's explicit
   approval first, with the amount and the trigger that fired.

## Upgrade triggers (spend only when one fires)

| Signal | Likely first paid step |
|---|---|
| Groq daily quota hit on ≥3 days/week with real users waiting | Paid LLM tier or second provider — compare per-generation cost first |
| Worker 100k req/day or 10 ms CPU regularly exceeded | Workers Paid (flat, predictable) |
| Supabase 500 MB DB / 5 GB egress near cap, or pause pain in beta | Supabase Pro |
| Resend 100/day email cap blocking auth/invites | Resend paid or auth-mail alternative |
| Sentry 5k errors/mo exceeded (after fixing the errors!) | Sentry paid — only if errors are real user impact |
| Paying customers exist | Re-verify **every** vendor's commercial terms; move anything non-commercial immediately |

`[ESTIMATE]` Until one of these fires, the whole stack runs at **$0/month**
for a beta of roughly dozens-to-hundreds of users, bounded mainly by
Groq's per-model daily request cap.

## Monday signup steps (Divya does these herself, in order)

1. Decide/record: product direction change, name check, Supabase-vs-D1,
   public-vs-invite beta ([10 Decisions](10-decisions.md)).
2. **Cloudflare** account (personal email, 2FA on, **no card**). Create a
   Pages project from this repo; deploy `docs/overview.html` as the
   landing page. Screenshot the free-plan limits page into the repo.
3. **Groq** account (2FA, no card). Create one API key → straight into the
   secure vault / local `.env` (gitignored), never chat or repo. Note the
   chosen model's exact RPM/RPD limits in `docs/10-decisions.md`.
4. **Supabase** account (2FA, no card) *or* enable D1 in Cloudflare —
   per the Phase 2 decision. If Supabase: one project, RLS on from the
   first table, note the pause policy.
5. **PostHog** (no card) + **Sentry** + **Resend** accounts — only when
   their phase starts; don't collect accounts early.
6. Verify GitHub Actions free minutes/terms for the private repo before
   writing workflows `[VERIFY]`.
7. Confirm in writing (repo commit): every account is personal, 2FA on,
   no card anywhere, keys in vault only.

## Risks / unknowns

- `[UNKNOWN]` Free-tier limits and commercial terms change without much
  notice — the monthly re-verify in the guardrails is the mitigation.
- `[UNKNOWN]` Groq free model availability/quality for structured JSON —
  golden evals decide; mock fallback covers outages, not quality.
- `[ESTIMATE]` Workers 10 ms CPU may bite on validation/scoring of large
  requirements — spike-test in Phase 2 before committing.
- Supabase free-project pausing could embarrass a live demo — keep-alive
  or D1 decision must be explicit.
- Going public raises privacy/terms obligations (data retention, abuse,
  takedown). Synthetic-only + invite-only beta keeps this small until
  Divya chooses to charge.

See also: [05 Architecture](05-architecture.md) ·
[06 Production readiness](06-production-readiness.md) ·
[07 Security and compliance](07-security-and-compliance.md) ·
[overview / landing + demo](overview.html)

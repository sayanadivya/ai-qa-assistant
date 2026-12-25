# Internal / admin access plan

Decision (Divya, 2026-12-24): public sees only the demo app.
Everything else — product docs, stack plans, metrics, admin — is
Divya-only / internal.

## Best structure
- Public: `/` demo app only, synthetic data, noindex until beta launch
  decision. No links to docs, repo, stack, or admin from the page.
- Private repo: GitHub repo stays private; docs 01-10, research,
  security checklists live there only. Cloudflare publishes `site/`
  only, never `docs/`.
- Admin (Phase 2+, not built yet): `/admin` behind Cloudflare Access
  with email one-time code / Google sign-in, allowlist only
  sayanadivya@gmail.com. No admin link on public page. Access policy
  checked before any admin code ships.
- API: auth on every endpoint, per-user rate limits; admin endpoints
  additionally require admin role claim, checked server-side.
- Database: Supabase RLS on from day one; users see only own rows;
  admin reads via service role only from server, never browser.
- Dashboards: PostHog, Sentry, Langfuse, Cloudflare, GitHub accounts
  are Divya-only, 2FA on, no public share links. Analytics events
  never contain requirement text.
- Secrets: vault/env only, never repo/chat/logs. Rotate after first
  real use.
- Audit: approval + admin actions logged with who/when/what.

## Verification before beta
- [ ] Public URL shows demo only; /docs, /admin, repo links absent
- [ ] robots noindex present until launch decision
- [ ] Cloudflare Access blocks /admin for non-allowlisted email
- [ ] RLS tests: user A cannot read user B rows
- [ ] Security headers present on live URL

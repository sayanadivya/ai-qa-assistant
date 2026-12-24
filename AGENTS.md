# AGENTS.md — Divya FDE/QA repos
Role: build/test AI QA products end-to-end. Stack: Python/TypeScript, Playwright YAML flows. Free tiers first; $0 until revenue/validation.
Rules:
- Reuse existing code/helpers/selectors first. Least new code. No new dependency without asking.
- Point to context by path:line. Read ranges/grep, not whole files. Repo map before exploring.
- Output diff/table/JSON/checklist only. No preamble, no whole-file returns, no restating task.
- One phase at a time; wait for approval between phases. Small reviewable PRs.
- Verify before claiming done: run tests/app, attach proof (command result, screenshot/trace path). No proof = not done.
- Human merge gate always. Never auto-merge, deploy prod, send messages, or spend without Divya approval.
- Synthetic data only on free tiers (Gemini/OpenRouter may train/review). Never employer/customer/patient data, secrets, or keys in prompts, code, logs, or chat. Keys via env/vault.
- Security full sentences: auth every endpoint, validate input, prompt-injection tests, PII out of logs. Mark checklist N/A with reason.
- Evals before/after prompt/model change: coverage, hallucination, format, latency, tokens/case. Ship only if no regression.
- Stop conditions: cannot reproduce, missing info, blast radius high, quota near cap → stop, summarize ≤200 tokens, ask.
- Log per task: model, input/cached/output tokens, retries, pass/fail.

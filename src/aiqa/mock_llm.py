"""Deterministic fake LLM for the starter demo and tests.

No API key, no network, no cost. It proves the pipeline shape only;
real generation quality is measured later with the golden eval set.
Replace with a provider router (Groq primary, Workers AI fallback per
research) behind this same interface in Week 2.
"""
from __future__ import annotations

PROMPT_VERSION = "generate-v1"
MODEL_NAME = "mock-deterministic-v1"

_TEMPLATES = [
    ("positive", "P0", "Happy path: {line}",
     ["Open the feature with synthetic test data",
      "Perform the action described in the requirement line"],
     "The described behaviour completes successfully and the result is visible to the user."),
    ("negative", "P1", "Invalid input rejected: {line}",
     ["Open the feature with synthetic test data",
      "Submit invalid or missing input for the described action"],
     "A clear validation error is shown and no state change is saved."),
    ("edge", "P1", "Edge case: {line}",
     ["Prepare synthetic data at the edge of the described rule",
      "Perform the action once at the edge value"],
     "Behaviour at the edge value matches the requirement exactly, with no crash or silent failure."),
    ("boundary", "P0", "Boundary values: {line}",
     ["Try one step inside the stated limit",
      "Try exactly at the stated limit, then one step beyond it"],
     "Inside and at the limit succeed as specified; beyond the limit is rejected with a clear message."),
]


def generate(requirement_id: str, lines: list[dict],
             max_cases: int = 12) -> dict:
    cases = []
    n = 0
    for line in lines:
        for case_type, priority, title_t, steps, expected in _TEMPLATES:
            if n >= max_cases:
                break
            n += 1
            short = line["text"][:80]
            cases.append({
                "id": f"TC-{n:03d}",
                "title": title_t.format(line=short),
                "type": case_type,
                "priority": priority,
                "preconditions": ["Synthetic test account and synthetic data only"],
                "steps": list(steps),
                "expected": expected,
                "test_data": {"note": "synthetic placeholder"},
                "coverage_tags": [line["id"]],
                "source_refs": [],
                "risk": "Mock output: human review required before any real use.",
                "status": "draft",
            })
    return {
        "requirement_id": requirement_id,
        "summary": f"Mock generation for {requirement_id} ({len(lines)} lines).",
        "assumptions": ["Requirement text is synthetic and complete enough to test."],
        "open_questions": ["PLACEHOLDER: confirm limits, roles, and error copy."],
        "cases": cases,
        "run": {"model": MODEL_NAME, "prompt_version": PROMPT_VERSION,
                "provider": "mock", "tokens": 0, "cost_usd": 0},
    }

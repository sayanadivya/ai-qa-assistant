"""The MVP loop, end to end, with the approval gate enforced."""
from __future__ import annotations

import time

from . import exporters, mock_llm, scoring, validation


def run_generation(requirement_id: str, requirement_text: str,
                   max_cases: int = 12) -> dict:
    """Requirement -> typed cases -> coverage gaps + quality score.

    Cases come back as drafts. Export is a separate, gated step.
    """
    started = time.monotonic()
    flags = validation.scan_input(requirement_text)
    lines = validation.split_requirement_lines(requirement_id, requirement_text)
    payload = mock_llm.generate(requirement_id, lines, max_cases=max_cases)
    errors = validation.validate_generation(payload, lines)
    payload["lines"] = lines
    payload["input_flags"] = flags
    payload["validation_errors"] = errors
    payload["coverage"] = scoring.coverage_report(lines, payload["cases"])
    payload["quality"] = scoring.quality_score(
        lines, payload["cases"], format_valid=not errors)
    payload["run"]["latency_ms"] = round((time.monotonic() - started) * 1000, 1)
    return payload


def approve_cases(payload: dict, reviewer: str, approved_at: str,
                  case_ids: list[str]) -> dict:
    """Record a human approval. The caller supplies reviewer + timestamp;
    this code never invents either."""
    if not reviewer.strip() or not approved_at.strip():
        raise exporters.ApprovalGateError(
            "approval requires a named reviewer and a timestamp")
    known = {c["id"] for c in payload["cases"]}
    unknown = [cid for cid in case_ids if cid not in known]
    if unknown:
        raise exporters.ApprovalGateError(f"unknown case ids: {unknown}")
    for case in payload["cases"]:
        if case["id"] in case_ids:
            case["status"] = "approved"
    return {"reviewer": reviewer, "approved_at": approved_at,
            "approved_case_ids": list(case_ids)}


def export_approved(payload: dict, approval: dict | None) -> dict:
    """CSV + Playwright YAML. Refuses without a valid approval record."""
    return {
        "csv": exporters.export_csv(payload["cases"], approval),
        "yaml": exporters.export_playwright_yaml(
            payload["cases"], approval, payload["requirement_id"]),
    }

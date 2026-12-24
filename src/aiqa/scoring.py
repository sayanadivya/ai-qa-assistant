"""Deterministic quality score (blueprint rubric, ADR-6).

Rubric /100: coverage 30, type balance 20, traceability 15,
duplicates-inverse 15, format validity 10, specificity 10.
Score is a review aid, never a coverage guarantee.
"""
from __future__ import annotations

CORE_TYPES = ("positive", "negative", "edge", "boundary")


def _norm_title(title: str) -> str:
    return " ".join(title.lower().split())


def coverage_report(lines: list[dict], cases: list[dict]) -> dict:
    mapped = {tag for case in cases for tag in case.get("coverage_tags", [])}
    all_ids = [line["id"] for line in lines]
    gaps = [lid for lid in all_ids if lid not in mapped]
    return {
        "mapped_lines": len([lid for lid in all_ids if lid in mapped]),
        "total_lines": len(all_ids),
        "gaps": gaps,
        "gap_texts": [line["text"] for line in lines if line["id"] in gaps],
    }


def quality_score(lines: list[dict], cases: list[dict],
                  format_valid: bool) -> dict:
    if not cases:
        return {"score": 0, "breakdown": {}, "note": "no cases"}
    cov = coverage_report(lines, cases)
    coverage_pts = 30 * (cov["mapped_lines"] / cov["total_lines"]) if cov["total_lines"] else 0
    present = {c["type"] for c in cases}
    type_pts = 20 * (len([t for t in CORE_TYPES if t in present]) / len(CORE_TYPES))
    traceable = sum(1 for c in cases if c.get("coverage_tags"))
    cited = sum(1 for c in cases if c.get("source_refs"))
    # Traceability: half for line tags, half for citations. Starter core has
    # no RAG yet, so uncited cases honestly lose the citation half.
    trace_pts = 15 * (0.5 * traceable / len(cases) + 0.5 * cited / len(cases))
    titles = [_norm_title(c["title"]) for c in cases]
    dup_rate = 1 - (len(set(titles)) / len(titles))
    dup_pts = 15 * (1 - dup_rate)
    format_pts = 10 if format_valid else 0
    specific = sum(
        1 for c in cases
        if len(c.get("steps", [])) >= 2 and len(str(c.get("expected", ""))) >= 20
    )
    spec_pts = 10 * (specific / len(cases))
    breakdown = {
        "coverage_30": round(coverage_pts, 1),
        "type_balance_20": round(type_pts, 1),
        "traceability_15": round(trace_pts, 1),
        "duplicates_inverse_15": round(dup_pts, 1),
        "format_validity_10": round(format_pts, 1),
        "specificity_10": round(spec_pts, 1),
    }
    return {
        "score": round(sum(breakdown.values())),
        "breakdown": breakdown,
        "note": "Deterministic review aid. Score is not a coverage guarantee.",
    }

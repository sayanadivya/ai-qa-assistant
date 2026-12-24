"""Golden-set scoring for the starter core (deterministic checks only).

Coverage recall here is keyword-based against each item's must-cover
points: a smoke signal, not a quality verdict. Human/LLM-judge scoring
is sampled later and never the sole gate (blueprint ADR-6).
"""
from __future__ import annotations

import json
from pathlib import Path

from . import pipeline


def load_golden(path: str | Path) -> list[dict]:
    items = []
    for file in sorted(Path(path).glob("*.json")):
        items.append(json.loads(file.read_text(encoding="utf-8")))
    return items


def score_item(item: dict) -> dict:
    payload = pipeline.run_generation(item["id"], item["requirement"])
    haystack = " ".join(
        (c["title"] + " " + " ".join(c["steps"]) + " " + c["expected"]).lower()
        for c in payload["cases"]
    )
    points = item.get("must_cover", [])
    hit = [p for p in points
           if any(kw.lower() in haystack for kw in p.get("keywords", []))]
    titles = [c["title"].lower() for c in payload["cases"]]
    return {
        "id": item["id"],
        "category": item.get("category", "uncategorised"),
        "format_valid": not payload["validation_errors"],
        "coverage_recall": round(len(hit) / len(points), 2) if points else None,
        "must_cover_hit": len(hit),
        "must_cover_total": len(points),
        "duplicate_rate": round(1 - len(set(titles)) / len(titles), 2) if titles else 0,
        "quality_score": payload["quality"]["score"],
        "injection_flagged": bool(payload["input_flags"]["injection_flags"]),
        "latency_ms": payload["run"]["latency_ms"],
    }


def run_golden(path: str | Path) -> dict:
    rows = [score_item(item) for item in load_golden(path)]
    recalls = [r["coverage_recall"] for r in rows if r["coverage_recall"] is not None]
    return {
        "items": len(rows),
        "format_valid_pct": round(
            100 * sum(r["format_valid"] for r in rows) / len(rows), 1) if rows else 0,
        "mean_coverage_recall": round(sum(recalls) / len(recalls), 2) if recalls else None,
        "rows": rows,
        "note": "Mock-LLM smoke scores. Real numbers come from Week 4 evals "
                "against a real provider; never quote these as product quality.",
    }

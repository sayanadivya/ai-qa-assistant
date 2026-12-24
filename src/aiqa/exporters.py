"""Exports with a hard human approval gate (blueprint ADR-4).

Nothing exports as approved without: case status == approved AND an
approval record naming the reviewer, timestamp, and approved case ids.
"""
from __future__ import annotations

import csv
import io
import json

from . import YAML_SCHEMA_VERSION


class ApprovalGateError(PermissionError):
    pass


def require_approval(cases: list[dict], approval: dict | None) -> list[dict]:
    if not approval:
        raise ApprovalGateError(
            "export refused: no approval record. A human must review and "
            "approve cases first (reviewer, approved_at, approved_case_ids)."
        )
    for field in ("reviewer", "approved_at", "approved_case_ids"):
        if not approval.get(field):
            raise ApprovalGateError(f"export refused: approval missing {field}")
    approved_ids = set(approval["approved_case_ids"])
    selected = [c for c in cases if c["id"] in approved_ids]
    if not selected:
        raise ApprovalGateError("export refused: approval names no known cases")
    not_approved = [c["id"] for c in selected if c.get("status") != "approved"]
    if not_approved:
        raise ApprovalGateError(
            f"export refused: cases not in approved status: {not_approved}"
        )
    return selected


def _csv_safe(value: str) -> str:
    """Neutralise spreadsheet formula prefixes (=, +, -, @, tab, CR)."""
    text = str(value)
    if text[:1] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + text
    return text


def export_csv(cases: list[dict], approval: dict | None) -> str:
    selected = require_approval(cases, approval)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["id", "title", "type", "priority", "preconditions",
                     "steps", "expected", "coverage_tags", "status",
                     "approved_by", "approved_at"])
    for case in selected:
        writer.writerow([
            _csv_safe(case["id"]), _csv_safe(case["title"]), _csv_safe(case["type"]),
            _csv_safe(case["priority"]),
            _csv_safe(" | ".join(case.get("preconditions", []))),
            _csv_safe(" | ".join(
                f"{i + 1}. {s}" for i, s in enumerate(case["steps"]))),
            _csv_safe(case["expected"]),
            _csv_safe(", ".join(case["coverage_tags"])),
            _csv_safe(case["status"]), _csv_safe(approval["reviewer"]),
            _csv_safe(approval["approved_at"]),
        ])
    return buf.getvalue()


def _yaml_str(value: str) -> str:
    # JSON string escaping is valid YAML double-quoted scalar style.
    return json.dumps(str(value), ensure_ascii=False)


def export_playwright_yaml(cases: list[dict], approval: dict | None,
                           requirement_id: str) -> str:
    """Own versioned YAML plan schema. There is no official Playwright
    YAML test standard; selectors are TODO placeholders, never invented.
    Guidance: prefer role/label/test-id selectors, no sleeps."""
    selected = require_approval(cases, approval)
    lines = [
        f"schema: {YAML_SCHEMA_VERSION}",
        f"requirement_ref: {_yaml_str(requirement_id)}",
        f"approved_by: {_yaml_str(approval['reviewer'])}",
        f"approved_at: {_yaml_str(approval['approved_at'])}",
        "selector_guidance: prefer role/label/test-id; no sleeps; "
        "verify selectors live before use",
        "tests:",
    ]
    for case in selected:
        lines += [
            f"  - id: {_yaml_str(case['id'])}",
            f"    name: {_yaml_str(case['title'])}",
            f"    type: {case['type']}",
            f"    priority: {case['priority']}",
            "    coverage_tags: [" + ", ".join(
                _yaml_str(t) for t in case["coverage_tags"]) + "]",
            "    steps:",
        ]
        for step in case["steps"]:
            lines += [
                f"      - action: {_yaml_str(step)}",
                "        target: \"TODO: role/label/test-id selector\"",
            ]
        lines += [
            "    assertions:",
            f"      - {_yaml_str(case['expected'])}",
        ]
    return "\n".join(lines) + "\n"

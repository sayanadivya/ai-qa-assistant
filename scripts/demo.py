#!/usr/bin/env python3
"""Run the full MVP loop on synthetic data with the mock LLM.

No API key, no network, no cost. Writes examples/sample-cases.csv,
examples/sample-plan.yaml, examples/sample-run.json.
The approval below is a clearly-labelled demo reviewer, not Divya:
real exports require Divya's (or a named reviewer's) actual approval.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from aiqa import pipeline  # noqa: E402
from aiqa.exporters import ApprovalGateError  # noqa: E402

REQUIREMENT = (
    "A patient can reschedule a fictional clinic appointment up to 2 hours "
    "before its start time. After that cutoff, the app shows a message to "
    "call the clinic. Each appointment allows at most 3 reschedules."
)


def main() -> int:
    payload = pipeline.run_generation("REQ-001", REQUIREMENT)
    print(f"Cases generated (draft): {len(payload['cases'])}")
    print(f"Coverage: {payload['coverage']['mapped_lines']}/"
          f"{payload['coverage']['total_lines']} lines, "
          f"gaps={payload['coverage']['gaps']}")
    print(f"Quality score: {payload['quality']['score']}/100 "
          f"{payload['quality']['breakdown']}")
    print(f"Validation errors: {payload['validation_errors']}")

    try:
        pipeline.export_approved(payload, None)
        print("ERROR: export without approval should have been refused")
        return 1
    except ApprovalGateError as exc:
        print(f"Approval gate correctly refused unapproved export: {exc}")

    approval = pipeline.approve_cases(
        payload,
        reviewer="demo-reviewer (synthetic, not Divya)",
        approved_at=datetime.now(timezone.utc).isoformat(),
        case_ids=[c["id"] for c in payload["cases"][:4]],
    )
    outputs = pipeline.export_approved(payload, approval)
    examples = Path(__file__).resolve().parents[1] / "examples"
    examples.mkdir(exist_ok=True)
    (examples / "sample-cases.csv").write_text(outputs["csv"], encoding="utf-8")
    (examples / "sample-plan.yaml").write_text(outputs["yaml"], encoding="utf-8")
    (examples / "sample-run.json").write_text(
        json.dumps(payload, indent=2), encoding="utf-8")
    print("Wrote examples/sample-cases.csv, sample-plan.yaml, sample-run.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

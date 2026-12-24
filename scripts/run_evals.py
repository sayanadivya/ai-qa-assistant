#!/usr/bin/env python3
"""Score the starter golden set with the mock LLM (smoke signal only)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from aiqa import evals  # noqa: E402


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    report = evals.run_golden(root / "evals" / "golden")
    print(json.dumps(report, indent=2))
    return 0 if report["format_valid_pct"] == 100 else 1


if __name__ == "__main__":
    raise SystemExit(main())

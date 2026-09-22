#!/usr/bin/env python3
"""Aggregate the manuscript-reported Experiment 1 recovery classifications."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def parse_bool(value: str) -> bool:
    if value.lower() == "true":
        return True
    if value.lower() == "false":
        return False
    raise ValueError(f"Expected true/false, got {value!r}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input",
        type=Path,
        default=ROOT / "data/experiment1/recovery_classifications.csv",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "results/experiment1/recovery_summary.csv",
    )
    args = parser.parse_args()

    counts: dict[str, list[bool]] = defaultdict(list)
    with args.input.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            counts[row["target"]].append(parse_bool(row["recovered"]))

    rows = []
    for target in ("kamaboko", "wristwatch"):
        values = counts[target]
        recovered = sum(values)
        rows.append(
            {
                "target": target,
                "reference_criteria": len(values),
                "recovered": recovered,
                "recovery_rate_percent": 100.0 * recovered / len(values),
            }
        )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    assert [(r["reference_criteria"], r["recovered"]) for r in rows] == [(12, 6), (20, 12)]
    print(args.output)


if __name__ == "__main__":
    main()


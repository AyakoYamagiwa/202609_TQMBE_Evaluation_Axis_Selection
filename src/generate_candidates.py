#!/usr/bin/env python3
"""Regenerate candidate criteria using the archived Japanese prompts."""

from __future__ import annotations

import argparse
import csv
import os
import re
from pathlib import Path

from openai import OpenAI


SYSTEM_PROMPTS = {
    "experiment1": "あなたは食品開発の専門家です。特に水産加工食品の官能評価に精通しています。",
    # The braces were literal in the original Experiment 2 notebook.
    "experiment2": (
        "あなたは{project}および官能評価の専門家です。"
        "評価対象に対する消費者の主観評価を整理するため、"
        "評価軸候補を指定された形式で正確に出力してください。"
    ),
}


def parse_candidates(text: str) -> list[dict[str, object]]:
    rows = []
    for line in text.splitlines():
        match = re.match(r"^\s*(\d+)\.\s*(.+?)\s*$", line)
        if match:
            rows.append({"no": int(match.group(1)), "axis": match.group(2)})
    return sorted(rows, key=lambda row: int(row["no"]))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--prompt", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--experiment", choices=SYSTEM_PROMPTS, required=True)
    parser.add_argument("--target", default="かまぼこ")
    parser.add_argument("--model", default="gpt-4o-mini")
    parser.add_argument("--temperature", type=float, default=0.4)
    parser.add_argument("--max-tokens", type=int, required=True)
    args = parser.parse_args()

    prompt = args.prompt.read_text(encoding="utf-8").replace("{target}", args.target)
    client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
    response = client.chat.completions.create(
        model=args.model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPTS[args.experiment]},
            {"role": "user", "content": prompt},
        ],
        temperature=args.temperature,
        max_tokens=args.max_tokens,
    )
    raw = response.choices[0].message.content or ""
    rows = parse_candidates(raw)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "generated_candidates_raw.txt").write_text(raw, encoding="utf-8")
    with (args.output_dir / "candidates.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["no", "axis"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"parsed candidates: {len(rows)}")


if __name__ == "__main__":
    main()


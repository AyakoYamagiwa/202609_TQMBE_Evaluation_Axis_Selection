#!/usr/bin/env python3
"""Regenerate contextual descriptions for an archived candidate list."""

from __future__ import annotations

import argparse
import csv
import os
import re
from pathlib import Path

from openai import OpenAI


SYSTEM_PROMPTS = {
    "experiment1": "あなたは食品開発の専門家です。特に水産加工食品の官能評価に精通しています。",
    "experiment2": (
        "あなたは食品開発および官能評価の専門家です。"
        "与えられた評価軸候補それぞれについて、"
        "一般消費者にも分かる説明文を指定形式で正確に出力してください。"
    ),
}


def load_candidates(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def parse_descriptions(text: str) -> list[dict[str, object]]:
    rows = []
    pattern = re.compile(r"^\s*(\d+)\.\s*(.+?)[：:]\s*(.+?)\s*$")
    for line in text.splitlines():
        match = pattern.match(line)
        if match:
            description = match.group(3)
            rows.append(
                {
                    "no": int(match.group(1)),
                    "axis": match.group(2),
                    "description": description,
                    "desc_len": len(description),
                }
            )
    return sorted(rows, key=lambda row: int(row["no"]))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--prompt", type=Path, required=True)
    parser.add_argument("--candidates", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--experiment", choices=SYSTEM_PROMPTS, required=True)
    parser.add_argument("--target", default="かまぼこ")
    parser.add_argument("--project", default="PC")
    parser.add_argument("--model", default="gpt-4o-mini")
    parser.add_argument("--temperature", type=float, default=0.4)
    parser.add_argument("--max-tokens", type=int, required=True)
    args = parser.parse_args()

    candidates = load_candidates(args.candidates)
    axes = "\n".join(f"{row['no']}. {row['axis']}" for row in candidates)
    template = args.prompt.read_text(encoding="utf-8")
    prompt = template.replace("{target}", args.target).replace("{project}", args.project)
    if "{AXES}" in prompt:
        prompt = prompt.replace("{AXES}", axes)
    else:
        prompt = prompt.rstrip() + "\n\n【評価軸一覧】\n" + axes + "\n"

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
    rows = parse_descriptions(raw)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "generated_descriptions_raw.txt").write_text(raw, encoding="utf-8")
    with (args.output_dir / "candidate_descriptions.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["no", "axis", "description", "desc_len"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"parsed descriptions: {len(rows)}")


if __name__ == "__main__":
    main()


#!/usr/bin/env python3
"""Generate the manuscript figures from Experiment 2 analysis outputs."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def save(fig: plt.Figure, directory: Path, stem: str) -> None:
    fig.tight_layout()
    fig.savefig(directory / f"{stem}.png", dpi=300, bbox_inches="tight")
    fig.savefig(directory / f"{stem}.pdf", bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results-dir", type=Path, default=ROOT / "results/experiment2")
    args = parser.parse_args()
    figure_dir = args.results_dir / "figures"
    figure_dir.mkdir(parents=True, exist_ok=True)
    paired = read_csv(args.results_dir / "07_paired_H_to_H_to_A.csv")
    sets = read_csv(args.results_dir / "04_set_summary.csv")

    fig, ax = plt.subplots(figsize=(7.2, 5.2))
    for row in paired:
        ax.plot(
            [0, 1],
            [float(row["H_composite"]), float(row["H_to_A_composite"])],
            marker="o",
            linewidth=1.5,
            label=f"{row['participant_id']}–{row['target']}",
        )
    ax.axhline(0, linewidth=0.8)
    ax.set_xticks([0, 1], ["Human only (H)", "After AI revision (H→A)"])
    ax.set_ylabel("Composite latent quality score")
    ax.set_title("Within-participant change after viewing AI-generated candidates")
    ax.legend(fontsize=7, ncol=3, frameon=False, loc="best")
    save(fig, figure_dir, "fig1_H_to_HA_paired_change")

    human_time = {
        (row["participant_id"], row["target"]): float(row["time_minutes"])
        for row in sets
        if row["condition"] == "H"
    }
    fig, ax = plt.subplots(figsize=(7.2, 5.2))
    for condition, marker, label in [
        ("H", "o", "Human only (H)"),
        ("A", "s", "AI-assisted from start (A)"),
        ("H_to_A", "^", "Human then AI revision (H→A)"),
    ]:
        xs, ys = [], []
        for row in sets:
            if row["condition"] != condition:
                continue
            minutes = float(row["time_minutes"])
            if condition == "H_to_A":
                minutes += human_time[(row["participant_id"], row["target"])]
            xs.append(minutes)
            ys.append(float(row["composite"]))
        ax.scatter(xs, ys, marker=marker, label=label, s=45)
    ax.axhline(0, linewidth=0.8)
    ax.set_xlabel("Total task time (minutes)")
    ax.set_ylabel("Composite latent quality score")
    ax.set_title("Quality–time trade-off across evaluation-criteria selection workflows")
    ax.legend(frameon=False)
    save(fig, figure_dir, "fig2_quality_time_tradeoff")

    fig, ax = plt.subplots(figsize=(6.8, 5.0))
    for condition, marker, label in [("H", "o", "Human only (H)"), ("A", "s", "AI-assisted from start (A)")]:
        subset = [row for row in sets if row["condition"] == condition]
        ax.scatter(
            [float(row["familiarity_score"]) for row in subset],
            [float(row["composite"]) for row in subset],
            marker=marker,
            label=label,
            s=45,
        )
    ax.axhline(0, linewidth=0.8)
    ax.set_xlabel("Target familiarity / experience score")
    ax.set_ylabel("Composite latent quality score")
    ax.set_title("Exploratory relationship between familiarity and initial output quality")
    ax.legend(frameon=False)
    save(fig, figure_dir, "figS1_familiarity_vs_initial_quality")
    print(figure_dir)


if __name__ == "__main__":
    main()


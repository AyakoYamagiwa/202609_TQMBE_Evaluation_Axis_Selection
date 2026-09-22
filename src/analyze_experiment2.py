#!/usr/bin/env python3
"""Reproduce the published Experiment 2 analysis from public CSV inputs."""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import kendalltau, spearmanr
from sklearn.metrics import cohen_kappa_score


ROOT = Path(__file__).resolve().parents[1]
DIMS = ["Comprehensiveness", "Non-redundancy", "Clarity", "Usefulness"]
SETS = ["S01", "S02", "S03", "S04", "S05", "S07", "S08", "S09"]
TARGETS = ["laptop_computer", "restaurant", "suit"]
CONDITIONS = ["H", "A", "H_to_A"]


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def mean(values: list[float]) -> float:
    return float(np.mean(np.asarray(values, dtype=float)))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data/experiment2")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results/experiment2")
    args = parser.parse_args()

    raw = read_csv(args.data_dir / "evaluator_judgments_anonymized/pairwise_judgments.csv")
    criteria = read_csv(args.data_dir / "criterion_sets_anonymized/criterion_sets.csv")
    times = read_csv(args.data_dir / "task_time_anonymized/task_times.csv")
    familiarity = read_csv(args.data_dir / "familiarity_anonymized/familiarity_scores.csv")
    if len(raw) != 672:
        raise ValueError(f"Expected 672 pairwise judgments, found {len(raw)}")

    ratio_map = {"1:9": 1 / 9, "3:7": 3 / 7, "5:5": 1.0, "7:3": 7 / 3, "9:1": 9.0}
    ordinal_map = {"1:9": 0, "3:7": 1, "5:5": 2, "7:3": 3, "9:1": 4}
    for row in raw:
        expected = ratio_map[row["raw_response"]]
        if not np.isclose(float(row["ratio"]), expected):
            raise ValueError(f"Bad ratio in row: {row}")

    criterion_counts: dict[tuple[str, str], int] = defaultdict(int)
    for row in criteria:
        criterion_counts[(row["target"], row["criterion_set_id"])] += 1
    time_meta = {
        (row["target"], row["criterion_set_id"]): {
            "participant_id": row["participant_id"],
            "condition": row["condition"],
            "minutes": float(row["minutes"]),
        }
        for row in times
    }
    familiarity_scores = {
        (row["participant_id"], row["target"]): float(row["familiarity_score"])
        for row in familiarity
    }

    evaluators = ["E01", "E02"]
    evaluator_scores: list[dict[str, object]] = []
    for evaluator in evaluators:
        for target in TARGETS:
            for dimension in DIMS:
                matrix = np.ones((len(SETS), len(SETS)), dtype=float)
                index = {set_id: i for i, set_id in enumerate(SETS)}
                subset = [
                    row
                    for row in raw
                    if row["evaluator_id"] == evaluator
                    and row["target"] == target
                    and row["evaluation_dimension"] == dimension
                ]
                if len(subset) != 28:
                    raise ValueError(f"Expected 28 rows for {evaluator}/{target}/{dimension}")
                for row in subset:
                    i = index[row["criterion_set_i"]]
                    j = index[row["criterion_set_j"]]
                    ratio = float(row["ratio"])
                    matrix[i, j] = ratio
                    matrix[j, i] = 1 / ratio
                latent = np.log(matrix).mean(axis=1)
                latent -= latent.mean()
                weights = np.exp(latent)
                weights /= weights.sum()
                for set_id, score, weight in zip(SETS, latent, weights):
                    evaluator_scores.append(
                        {
                            "evaluator_id": evaluator,
                            "target": target,
                            "evaluation_dimension": dimension,
                            "criterion_set_id": set_id,
                            "latent_score": float(score),
                            "weight": float(weight),
                        }
                    )

    combined_scores: list[dict[str, object]] = []
    for target in TARGETS:
        for dimension in DIMS:
            for set_id in SETS:
                subset = [
                    row
                    for row in evaluator_scores
                    if row["target"] == target
                    and row["evaluation_dimension"] == dimension
                    and row["criterion_set_id"] == set_id
                ]
                combined_scores.append(
                    {
                        "target": target,
                        "evaluation_dimension": dimension,
                        "criterion_set_id": set_id,
                        "latent_score": mean([float(row["latent_score"]) for row in subset]),
                        "mean_individual_weight": mean([float(row["weight"]) for row in subset]),
                    }
                )

    set_summary: list[dict[str, object]] = []
    for target in TARGETS:
        for set_id in SETS:
            scores = {
                dimension: next(
                    float(row["latent_score"])
                    for row in combined_scores
                    if row["target"] == target
                    and row["evaluation_dimension"] == dimension
                    and row["criterion_set_id"] == set_id
                )
                for dimension in DIMS
            }
            meta = time_meta[(target, set_id)]
            participant = str(meta["participant_id"])
            result: dict[str, object] = {
                "target": target,
                "criterion_set_id": set_id,
                "participant_id": participant,
                "condition": meta["condition"],
                "time_minutes": float(meta["minutes"]),
                "familiarity_score": familiarity_scores[(participant, target)],
            }
            result.update(scores)
            result["composite"] = mean(list(scores.values()))
            result["n_criteria"] = criterion_counts[(target, set_id)]
            set_summary.append(result)

    condition_summary: list[dict[str, object]] = []
    for condition in CONDITIONS:
        subset = [row for row in set_summary if row["condition"] == condition]
        for metric in ["composite"] + DIMS:
            values = np.asarray([float(row[metric]) for row in subset])
            condition_summary.append(
                {
                    "condition": condition,
                    "metric": metric,
                    "n_sets": len(values),
                    "mean": float(values.mean()),
                    "median": float(np.median(values)),
                    "sd": float(values.std(ddof=1)),
                }
            )

    target_condition_summary: list[dict[str, object]] = []
    for target in TARGETS:
        for condition in CONDITIONS:
            values = [
                float(row["composite"])
                for row in set_summary
                if row["target"] == target and row["condition"] == condition
            ]
            target_condition_summary.append(
                {
                    "target": target,
                    "condition": condition,
                    "n": len(values),
                    "mean_composite": mean(values),
                    "median_composite": float(np.median(values)),
                }
            )

    paired: list[dict[str, object]] = []
    for participant in ["P01", "P03", "P04"]:
        for target in TARGETS:
            human = next(
                row
                for row in set_summary
                if row["participant_id"] == participant
                and row["target"] == target
                and row["condition"] == "H"
            )
            revised = next(
                row
                for row in set_summary
                if row["participant_id"] == participant
                and row["target"] == target
                and row["condition"] == "H_to_A"
            )
            result = {
                "participant_id": participant,
                "target": target,
                "H_set_id": human["criterion_set_id"],
                "H_to_A_set_id": revised["criterion_set_id"],
                "H_time_minutes": human["time_minutes"],
                "revision_time_minutes": revised["time_minutes"],
                "total_H_to_A_time_minutes": float(human["time_minutes"]) + float(revised["time_minutes"]),
                "familiarity_score": human["familiarity_score"],
            }
            for metric in ["composite"] + DIMS:
                result[f"H_{metric}"] = human[metric]
                result[f"H_to_A_{metric}"] = revised[metric]
                result[f"delta_{metric}"] = float(revised[metric]) - float(human[metric])
            paired.append(result)

    keyed = {
        (
            row["evaluator_id"],
            row["target"],
            row["evaluation_dimension"],
            row["criterion_set_i"],
            row["criterion_set_j"],
        ): ordinal_map[row["raw_response"]]
        for row in raw
    }
    comparison_keys = sorted({key[1:] for key in keyed})
    y1 = np.asarray([keyed[("E01",) + key] for key in comparison_keys])
    y2 = np.asarray([keyed[("E02",) + key] for key in comparison_keys])
    agreement_all = {
        "quadratic_weighted_kappa": float(cohen_kappa_score(y1, y2, weights="quadratic")),
        "linear_weighted_kappa": float(cohen_kappa_score(y1, y2, weights="linear")),
        "exact_agreement": float(np.mean(y1 == y2)),
        "within_one_category": float(np.mean(np.abs(y1 - y2) <= 1)),
        "n": len(y1),
    }

    agreement_by_target_dimension: list[dict[str, object]] = []
    for target in TARGETS:
        for dimension in DIMS:
            a = [
                next(
                    float(row["latent_score"])
                    for row in evaluator_scores
                    if row["evaluator_id"] == "E01"
                    and row["target"] == target
                    and row["evaluation_dimension"] == dimension
                    and row["criterion_set_id"] == set_id
                )
                for set_id in SETS
            ]
            b = [
                next(
                    float(row["latent_score"])
                    for row in evaluator_scores
                    if row["evaluator_id"] == "E02"
                    and row["target"] == target
                    and row["evaluation_dimension"] == dimension
                    and row["criterion_set_id"] == set_id
                )
                for set_id in SETS
            ]
            selected = [key for key in comparison_keys if key[0] == target and key[1] == dimension]
            yy1 = np.asarray([keyed[("E01",) + key] for key in selected])
            yy2 = np.asarray([keyed[("E02",) + key] for key in selected])
            rho, _ = spearmanr(a, b)
            tau, _ = kendalltau(a, b)
            agreement_by_target_dimension.append(
                {
                    "target": target,
                    "evaluation_dimension": dimension,
                    "spearman_rho": float(rho),
                    "kendall_tau": float(tau),
                    "quadratic_kappa": float(cohen_kappa_score(yy1, yy2, weights="quadratic")),
                    "exact_agreement": float(np.mean(yy1 == yy2)),
                }
            )

    time_summary: list[dict[str, object]] = []
    time_groups = [
        ("H", [float(row["time_minutes"]) for row in set_summary if row["condition"] == "H"]),
        ("A", [float(row["time_minutes"]) for row in set_summary if row["condition"] == "A"]),
        ("H_to_A_revision", [float(row["revision_time_minutes"]) for row in paired]),
        ("H_to_A_total", [float(row["total_H_to_A_time_minutes"]) for row in paired]),
    ]
    for workflow, values in time_groups:
        array = np.asarray(values)
        time_summary.append(
            {
                "workflow": workflow,
                "n": len(array),
                "mean": float(array.mean()),
                "median": float(np.median(array)),
                "sd": float(array.std(ddof=1)),
            }
        )

    revision_rho, revision_p = spearmanr(
        [float(row["revision_time_minutes"]) for row in paired],
        [float(row["delta_composite"]) for row in paired],
    )
    initial = [row for row in set_summary if row["condition"] in ("H", "A")]
    fam_initial_rho, fam_initial_p = spearmanr(
        [float(row["familiarity_score"]) for row in initial],
        [float(row["composite"]) for row in initial],
    )
    fam_all_rho, fam_all_p = spearmanr(
        [float(row["familiarity_score"]) for row in set_summary],
        [float(row["composite"]) for row in set_summary],
    )
    fam_delta_rho, fam_delta_p = spearmanr(
        [float(row["familiarity_score"]) for row in paired],
        [float(row["delta_composite"]) for row in paired],
    )
    n_comp_rho, n_comp_p = spearmanr(
        [int(row["n_criteria"]) for row in set_summary],
        [float(row["composite"]) for row in set_summary],
    )
    n_cov_rho, n_cov_p = spearmanr(
        [int(row["n_criteria"]) for row in set_summary],
        [float(row["Comprehensiveness"]) for row in set_summary],
    )

    rankings: list[dict[str, object]] = []
    for target in TARGETS:
        subset = sorted(
            [row for row in set_summary if row["target"] == target],
            key=lambda row: float(row["composite"]),
            reverse=True,
        )
        for rank, row in enumerate(subset, 1):
            rankings.append(
                {
                    "target": target,
                    "rank": rank,
                    "criterion_set_id": row["criterion_set_id"],
                    "participant_id": row["participant_id"],
                    "condition": row["condition"],
                    "composite": row["composite"],
                }
            )

    summary = {
        "agreement_all": agreement_all,
        "mean_spearman_by_target_dimension": mean(
            [float(row["spearman_rho"]) for row in agreement_by_target_dimension]
        ),
        "revision_time_vs_delta_spearman": {"rho": float(revision_rho), "p": float(revision_p), "n": len(paired)},
        "familiarity_vs_initial_quality_spearman": {"rho": float(fam_initial_rho), "p": float(fam_initial_p), "n": len(initial)},
        "familiarity_vs_all_quality_spearman": {"rho": float(fam_all_rho), "p": float(fam_all_p), "n": len(set_summary)},
        "familiarity_vs_H_to_A_delta_spearman": {"rho": float(fam_delta_rho), "p": float(fam_delta_p), "n": len(paired)},
        "n_criteria_vs_composite_spearman": {"rho": float(n_comp_rho), "p": float(n_comp_p), "n": len(set_summary)},
        "n_criteria_vs_comprehensiveness_spearman": {"rho": float(n_cov_rho), "p": float(n_cov_p), "n": len(set_summary)},
    }

    outputs = [
        ("01_pairwise_judgments.csv", raw),
        ("02_evaluator_latent_scores.csv", evaluator_scores),
        ("03_combined_scores.csv", combined_scores),
        ("04_set_summary.csv", set_summary),
        ("05_condition_summary.csv", condition_summary),
        ("06_target_condition_summary.csv", target_condition_summary),
        ("07_paired_H_to_H_to_A.csv", paired),
        ("08_interrater_by_target_dimension.csv", agreement_by_target_dimension),
        ("09_time_summary.csv", time_summary),
        ("10_rankings.csv", rankings),
    ]
    for name, rows in outputs:
        write_csv(args.output_dir / name, rows)
    (args.output_dir / "summary_metrics.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"wrote {len(outputs)} CSV files and summary_metrics.json to {args.output_dir}")


if __name__ == "__main__":
    main()


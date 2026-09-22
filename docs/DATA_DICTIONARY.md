# Data dictionary

All text CSV files are UTF-8. Some archived AI CSVs retain a UTF-8 BOM from the
original export. Empty strings are used for unavailable text; numeric data do
not use sentinel missing values.

## Common identifiers and coded values

| Field | Type | Meaning / possible values | Anonymization or missing handling |
|---|---|---|---|
| `participant_id` | string | `P01`–`P05` | Replaced source pseudonyms; no identity key is released. |
| `evaluator_id` | string | `E01`, `E02` | Replaced source evaluator labels; no identity key is released. |
| `criterion_set_id` | string | `S01`–`S05`, `S07`–`S09` | Set `S06` was excluded from the final analysis. |
| `target` | string | `kamaboko`, `wristwatch`, `laptop_computer`, `restaurant`, `suit` | Standardized English code. |
| `condition` | string | `H`, `A`, `H_to_A` | Human-only, AI-assisted from start, or human revised after AI exposure. |

## Experiment 1

### `data/experiment1/kamaboko/candidates.csv`

| Column | Type | Meaning |
|---|---|---|
| `no` | integer | Candidate number in the archived model output. |
| `axis` | string | Generated Japanese criterion label. |

### `data/experiment1/kamaboko/candidate_descriptions.csv`

| Column | Type | Meaning |
|---|---|---|
| `no` | integer | Candidate number. |
| `axis` | string | Generated criterion label. |
| `description` | string | Generated Japanese contextual description. |
| `desc_len` | integer | Character-count field stored by the original script. |

`metadata.json` records the identifiable generation settings and manuscript-
reported embedding settings. Raw `.txt` files preserve the original API text.

### `data/experiment1/recovery_classifications.csv`

| Column | Type | Meaning / missing handling |
|---|---|---|
| `target` | string | Experiment 1 target. |
| `normalized_reference_dimension` | string | English normalized dimension stated in the manuscript. |
| `recovered` | boolean text | `true` or `false`. |
| `matched_generated_criterion` | string | Manuscript-stated match; blank when the manuscript did not state one. |
| `source_basis` | string | Manuscript narrative or Table 3. |

This file is a manuscript transcription, not the absent original adjudication
sheet. `results/experiment1/recovery_summary.csv` contains integer counts and a
floating-point percentage.

## Experiment 2 AI outputs

The same schemas occur under each target in `data/experiment2/ai_outputs/`.

| Filename | Columns / types | Meaning |
|---|---|---|
| `candidates.csv` | `no` integer; `axis` string | All 100 generated candidates. |
| `candidate_descriptions.csv` | `axis`, `description`, `embed_text` strings | Retained pairs and exact concatenated embedding text. |
| `clustered.csv` | prior fields plus `cluster` integer | Final k-means assignment. |
| `representatives.csv` | `cluster`, `rank_in_cluster` integers; `axis`, `description` strings; `distance_to_centroid` float | Up to three representatives per cluster. |
| `embeddings.npy` | float32 NumPy array | 1,536-dimensional archived vectors; shapes 89×1536, 80×1536, and 91×1536. |
| `metadata.json` | mixed JSON scalars | Sanitized run settings, counts, and silhouette score. |
| `generated_candidates_raw.txt`, `generated_descriptions_raw.txt` | text | Original model response text. |

### `data/experiment2/participant_materials/ai_support_presented.csv`

| Column | Type | Meaning |
|---|---|---|
| `target` | string | Evaluation target. |
| `cluster` | integer | Final cluster ID. |
| `cluster_label` | string | Human-readable category label shown in the workbooks. |
| `rank_in_cluster` | integer | Centroid-nearness rank. |
| `criterion` | string | Presented criterion. |
| `description` | string | Presented contextual description. |

The 89 rows were identical across all six AI-exposed participant workbooks.

## Experiment 2 human data

### `criterion_sets_anonymized/criterion_sets.csv`

| Column | Type | Meaning / missing handling |
|---|---|---|
| `criterion_set_id` | string | Compared set ID. |
| `participant_id` | string | Anonymous creator ID. |
| `target` | string | Evaluation target. |
| `condition` | string | Experimental condition. |
| `criterion_order` | integer | Display order within the set. |
| `criterion_label` | string | Final criterion label. |
| `criterion_description` | string | Blank: descriptions were not present in the final source forms and were not inferred. |

### `task_time_anonymized/task_times.csv`

| Column | Type | Meaning |
|---|---|---|
| `participant_id`, `target`, `criterion_set_id`, `condition` | string | Join keys/codes. |
| `time_type` | string | `initial_task` for H/A or `revision` for H-to-A. |
| `minutes` | float | Self-reported completion/revision time. |

### `familiarity_anonymized/familiarity_responses.csv`

| Column | Type | Meaning |
|---|---|---|
| `participant_id`, `target`, `item_id` | string | Anonymous respondent, target, and `Q1`–`Q5`. |
| `item_text` | string | Japanese target-specific item. |
| `response` | integer | Five-point response. |
| `scale_min`, `scale_max` | integer | 1 and 5. |

`familiarity_scores.csv` contains `participant_id`, `target`, and the float
`familiarity_score` used in analysis. Laptop and Restaurant use one item; Suit
uses the mean of Q3–Q5.

## Evaluator data

### `evaluator_judgments_anonymized/pairwise_judgments.csv`

| Column | Type | Meaning |
|---|---|---|
| `evaluator_id`, `target` | string | Anonymous evaluator and target. |
| `evaluation_dimension` | string | `Comprehensiveness`, `Non-redundancy`, `Clarity`, or `Usefulness`. |
| `criterion_set_i`, `criterion_set_j` | string | Ordered compared set IDs. |
| `raw_response` | string | `1:9`, `3:7`, `5:5`, `7:3`, or `9:1`. |
| `ratio` | float | Analysis ratio: 1/9, 3/7, 1, 7/3, or 9. |
| `ordinal_category` | integer | Response category coded 0–4 for agreement analysis. |

There are 672 rows and no missing values.

## Analysis results

`results/experiment2/01_pairwise_judgments.csv` is the validated analysis input.
Files `02`–`10` contain evaluator latent scores, averaged scores, set summaries,
condition summaries, target-condition summaries, paired changes, inter-rater
statistics, time summaries, and rankings. Column names are self-describing and
units are minutes for time fields. `latent_score` and `composite` are zero-
centered relative log-scale scores, not absolute quality values.

`summary_metrics.json` contains overall agreement and exploratory Spearman
statistics (`rho`, two-sided `p`, and `n`). Missing values are not used in these
result files.


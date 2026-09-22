# Extraction report

## Decision rules

Only files whose content, counts, metadata, and manuscript references identify
them as final were included. Source files were read but not edited, moved, or
deleted. The destination was already an empty Git repository; no source Git
history was copied. Original workbooks and notebooks were not copied when a
sanitized, auditable CSV or Python equivalent could be produced.

## Included or transformed material

| Source file | Destination file | Decision | Experiment | Reason | Anonymization / modification |
|---|---|---|---|---|---|
| `outputs/00_EA_make_words/20251217_180836_exp003_*` (five generation files) | `data/experiment1/kamaboko/` | Included | Experiment 1, Kamaboko | 100 requested and exactly 78 retained pairs, matching the manuscript; model, temperature, and token limits match. | Renamed to descriptive filenames; metadata paths removed; candidates also parsed to UTF-8 CSV. |
| `00_EA_make_words_script_change.ipynb` | `prompts/*/experiment1_kamaboko.txt`, `src/generate_*.py` | Included as sanitized derivation | Experiment 1 | Notebook identifies `exp003` and contains the matching prompts/settings. | Notebook outputs/local-path handling removed; environment-variable key access used. |
| `scripts/PC/*.txt` | `prompts/*/experiment2_laptop_computer.txt` | Included | Experiment 2 | Prompt names are referenced by final Laptop metadata. | CP932 converted to UTF-8; line endings normalized. |
| `scripts/restaurant/*.txt` | `prompts/*/experiment2_restaurant.txt` | Included | Experiment 2 | Prompt names are referenced by final Restaurant metadata. | CP932 converted to UTF-8; line endings normalized. Original wording retained, including the literal `PC` line. |
| `scripts/suit/*.txt` | `prompts/*/experiment2_suit.txt` | Included | Experiment 2 | Prompt names are referenced by final Suit metadata. | CP932 converted to UTF-8; line endings normalized. Original wording retained, including the literal `PC` line. |
| `outputs/PC/20260624_154314_*_kmeans_k10/*` | `data/experiment2/ai_outputs/laptop_computer/` | Included | Experiment 2 | Counts 100/89/30 and all final settings match the manuscript. | Files renamed; absolute paths removed from metadata. |
| `outputs/restaurant/20260624_154700_*_kmeans_k10/*` | `data/experiment2/ai_outputs/restaurant/` | Included | Experiment 2 | Counts 100/80/29 and all final settings match the manuscript. | Files renamed; absolute paths removed from metadata. |
| `outputs/suit/20260624_154954_*_kmeans_k10/*` | `data/experiment2/ai_outputs/suit/` | Included | Experiment 2 | Counts 100/91/30 and all final settings match the manuscript. | Files renamed; absolute paths removed from metadata. |
| `evaluation_axis_pipeline_2step_reuse.ipynb` | `src/generate_candidates.py`, `src/generate_descriptions.py`, `src/embed_and_cluster.py` | Included as sanitized derivation | Experiment 2 | Contains generation, embedding, k-means, and representative-selection logic used by dated outputs. | UI/debug/output cells and local paths removed; archived prompt quirks documented; key read from environment. |
| Six `Questionnaire/Answer/*withAIoutput*.xlsx` files | `data/experiment2/participant_materials/ai_support_presented.csv` | Included as extracted data | Experiment 2 | AI-facing blocks are identical across all six workbooks and contain 30/29/30 rows. | Participant responses, filenames, instructions containing contact information, and workbook metadata excluded. |
| `Questionnaire/Answer/評価者/比較対象対応表.xlsx` | task time, familiarity, and criterion-set linkage CSVs | Included as extracted data | Experiment 2 | This mapping is used by the final analysis code. | IDs normalized to `P01`–`P05`; set 6 excluded; only variables used in analysis retained. |
| Two evaluator response workbooks | `data/experiment2/evaluator_judgments_anonymized/pairwise_judgments.csv` and `criterion_sets.csv` | Included as extracted data | Experiment 2 | Final analysis uses two evaluators, eight sets, three targets, four dimensions, and 672 judgments. | IDs normalized to `E01`–`E02`; names/workbook metadata omitted; final labels extracted; unavailable descriptions left blank. |
| `analysis_result/01_raw_pairwise_excluding_set6.csv` | `pairwise_judgments.csv` and result `01` | Included as transformed data | Experiment 2 | Exactly 672 final judgments and valid ratio mapping. | IDs and target codes standardized. |
| `analysis_result/analyze_eval_axes.py` | `src/analyze_experiment2.py` | Included as sanitized derivation | Experiment 2 | Reproduces all manuscript analysis branches. | Excel/absolute-path dependency replaced by public CSV inputs; identifiers standardized. |
| `analysis_result/make_figures.py` | `src/make_figures.py` | Included as sanitized derivation | Experiment 2 | Generates the final paired-change, time-quality, and familiarity figures. | Repository-relative paths and anonymized IDs used. |
| `analysis_result/02_*` through `10_*`, `summary_metrics.json`, and final figures | `results/experiment2/` | Included as regenerated results | Experiment 2 | Public analysis reproduces the reported results within numerical precision. | Regenerated from anonymized inputs; identifiers/targets standardized. |
| Manuscript results narrative and Table 3 | `data/experiment1/recovery_classifications.csv`, `results/experiment1/recovery_summary.csv` | Included as transcription | Experiment 1 | No original correspondence sheet or recovery script was present; the manuscript itself reports the classifications/counts. | English dimensions normalized; only manuscript-stated matches filled; no third-party PDF/data copied. |

## Major exclusions

| Source file / group | Destination | Decision | Experiment | Reason | Anonymization / modification |
|---|---|---|---|---|---|
| `.git/` | — | Excluded | — | Source history must not be copied. | None. |
| `.env` | — | Excluded | — | Secret-bearing local environment file. | None; not opened or copied into the destination. |
| `.DS_Store`, caches, checkpoints, temporary/backup files | — | Excluded | — | Local-machine or transient files. | None. |
| `00_EA_make_words.py` | — | Excluded | Experiment 1 | Older 50-candidate/default-2800-token implementation; does not match the final 100/78 run. | None. |
| `00_EA_make_words.ipynb` and `exp001`/`exp002` output groups | — | Excluded | Experiment 1 | Earlier trials retain 50 or 95 pairs, not the manuscript's 78. | None. |
| `01_EA_select_words_GMM.ipynb` | — | Excluded | Experiment 1 | Exploratory GMM code; paper reports k-means, and no final GMM run can be established. | None. |
| `01_EA_select_words_template.ipynb` | — | Excluded as notebook | Experiment 1 | Notebook currently sets `k=15`, while dated outputs include k=20 and k=25; it does not identify the final manuscript run. Relevant generic logic is represented in sanitized code. | None. |
| `outputs/*/cache/` | — | Excluded | Experiment 2 | Duplicates the archived dated output and is not a distinct final run. | None. |
| `outputs/suit/20260624_155208_*_kmeans_k20/` | — | Excluded | Experiment 2 | k=20 and 54 representatives conflict with final k=10 and 30. | None. |
| All individual participant response workbooks | — | Excluded as workbooks | Experiment 2 | Filenames and workbook instructions contain names/contact information; full sheets include response-level source material not safe to publish directly. | Analysis variables and final set labels extracted to anonymous CSVs. |
| Set 6 data | — | Excluded | Experiment 2 | Explicitly excluded by the final analysis; mapping duplicates the P04 H-to-A entry and represents an earlier/replaced set. | None. |
| Evaluator workbooks and `202608_all_answers_rev2.xlsx` | — | Excluded as workbooks | Experiment 2 | Contain evaluator identity/contact material and redundant formatted content. | Final judgments/labels extracted and evaluator IDs replaced. |
| Questionnaire templates, trial workbooks/documents | — | Excluded | — | Recruitment/experimental administration material, older versions, or unrelated trial content. | None. |
| `Others/Ethics/*`, experimental plan documents | — | Excluded | — | Ethics/internal planning material must not be published. | None. |
| `Others/202609_TQMBE_yamagiwa.pdf` | — | Excluded | Both | Manuscript used only for scope/result verification; not needed as a repository data file. | None. |
| `analysis_result/replacement_experimental_methods_results_discussion.tex` | — | Excluded | Both | Manuscript draft content, not a reproduction artifact. | None. |
| Third-party papers/source data | — | Excluded | Experiment 1 | Not present as necessary final artifacts and must not be redistributed. | Citations remain the responsibility of the manuscript. |

## Ambiguous files

The following run groups use the 78-pair Kamaboko `exp003` input, but the
manuscript does not state Experiment 1's final cluster count and no analysis
file references one run uniquely. Every listed prefix represents four files:
`*_embeddings.npy`, `*_labeled.csv`, `*_representatives.csv`, and `*_meta.json`.
None was copied.

| Source run prefix | Destination | Decision | Experiment | Why final status cannot be established | Modification |
|---|---|---|---|---|---|
| `outputs/00_EA_select_words/20251217_181133_clustered_..._k20_text-embedding-3-small` | — | Uncertain | Experiment 1, Kamaboko | Valid exp003 input but k=20; no manuscript/run reference selects it. | None. |
| `outputs/00_EA_select_words/20251217_181242_clustered_..._k25_text-embedding-3-small` | — | Uncertain | Experiment 1, Kamaboko | Valid exp003 input but one of two differing k=25 k-means runs. | None. |
| `outputs/00_EA_select_words/20251221_232620_clustered_..._k25_text-embedding-3-small` | — | Uncertain | Experiment 1, Kamaboko | Valid exp003 input but differs from the earlier k=25 run; no final reference. | None. |
| `outputs/00_EA_select_words/20251221_233356_clustered_GMM_..._k25_text-embedding-3-small` | — | Uncertain | Experiment 1, Kamaboko | GMM conflicts with manuscript's k-means statement and is not referenced as final. | None. |
| `outputs/00_EA_select_words/20251221_233506_clustered_GMM_..._k15_text-embedding-3-small` | — | Uncertain | Experiment 1, Kamaboko | GMM/k=15 exploratory alternative; no final reference. | None. |
| `outputs/00_EA_select_words/20251221_233556_clustered_GMM_..._k25_text-embedding-3-small` | — | Uncertain | Experiment 1, Kamaboko | Second GMM/k=25 representative selection; no final reference. | None. |
| `outputs/00_EA_select_words/20251221_233640_clustered_..._k15_text-embedding-3-small` | — | Uncertain | Experiment 1, Kamaboko | k-means/k=15 alternative; no final reference. | None. |

No Wristwatch run was found, so there are no Wristwatch candidate run files to
list as ambiguous. The missing Wristwatch artifacts are a reproducibility gap,
not a basis for selecting a substitute run.

## Validation summary

- Final Experiment 2 counts: 100 generated each; 89/80/91 clustered;
  30/29/30 presented.
- Pairwise judgments: 672 total, 336 per evaluator, with 28 per
  evaluator-target-dimension cell.
- Archived-embedding reruns yielded the same Experiment 2 cluster assignments
  and representative candidates as the archived outputs. Numerical centroid
  distances and silhouette scores agreed within floating-point precision in
  the extraction environment.
- Recomputed Experiment 2 metrics matched the source final analysis (differences
  only at floating-point display precision for a few p-values).
- Criterion descriptions for final human-selected sets were absent in the
  source final forms and were intentionally not inferred.

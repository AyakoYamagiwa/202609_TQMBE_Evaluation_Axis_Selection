# Reproducibility

Run commands from the repository root after installing `requirements.txt`.

## A. Reproduce analysis from archived outputs

This route does not call the OpenAI API.

### Experiment 1 recovery table

```bash
python src/analyze_experiment1.py
```

This aggregates `data/experiment1/recovery_classifications.csv` into
`results/experiment1/recovery_summary.csv` and validates the manuscript counts
(Kamaboko 6/12; Wristwatch 12/20). The classification file was transcribed from
the manuscript narrative and Table 3 because no complete source adjudication
file was present. Archived Kamaboko candidate-generation materials are
included, but the final Kamaboko clustering run could not be uniquely
identified. No Wristwatch generation or clustering archive was found. This
command therefore reproduces the reported recovery aggregation, not the full
original Experiment 1 workflow.

### Experiment 2 clustering and representative selection

Use the archived embedding matrices:

```bash
python src/embed_and_cluster.py --input data/experiment2/ai_outputs/laptop_computer/candidate_descriptions.csv --embeddings data/experiment2/ai_outputs/laptop_computer/embeddings.npy --output-dir reproduced/laptop_computer --clusters 10
python src/embed_and_cluster.py --input data/experiment2/ai_outputs/restaurant/candidate_descriptions.csv --embeddings data/experiment2/ai_outputs/restaurant/embeddings.npy --output-dir reproduced/restaurant --clusters 10
python src/embed_and_cluster.py --input data/experiment2/ai_outputs/suit/candidate_descriptions.csv --embeddings data/experiment2/ai_outputs/suit/embeddings.npy --output-dir reproduced/suit --clusters 10
```

The script uses `random_state=42`, `n_init="auto"`, no vector normalization,
and up to three centroid-nearest representatives per cluster. In the extraction
environment, the reproduced clustering yielded the same cluster assignments
and representative candidates as the archived outputs for all three targets.
Numerical centroid distances and silhouette scores agreed within
floating-point precision.

### Experiment 2 analysis, tables, and figures

```bash
python src/analyze_experiment2.py
python src/make_figures.py
```

The analysis validates the 672 judgments and reproduces ratio conversion,
per-evaluator geometric-mean/logarithmic-least-squares latent scores, evaluator
averaging, four-dimension composite scores, H/A/H-to-A summaries, paired
changes, task time, quadratic weighted kappa, exact and within-one-category
agreement, Spearman correlations, familiarity analyses, revision-time analysis,
and number-of-criteria analyses.

The main reported statistics were reproduced, with only negligible
floating-point differences in some numerical values.

Expected checks include:

- 336 retained judgments per evaluator and 672 total.
- Overall quadratic weighted kappa: approximately 0.618.
- Exact-category agreement: approximately 0.461.
- Within-one-category agreement: approximately 0.768.
- Mean composite scores: H 0.678, A -0.988, H-to-A -0.020.
- Mean times: H 23.00, A 17.17, H-to-A revision 9.24, H-to-A total 32.24 minutes.

## B. Regenerate AI outputs

Set the API key only in the environment:

```bash
read -s OPENAI_API_KEY && export OPENAI_API_KEY
```

### Experiment 1 example

```bash
python src/generate_candidates.py \
  --experiment experiment1 \
  --prompt prompts/candidate_generation/experiment1_kamaboko.txt \
  --target かまぼこ \
  --max-tokens 900 \
  --output-dir regenerated/experiment1/kamaboko

python src/generate_descriptions.py \
  --experiment experiment1 \
  --prompt prompts/description_generation/experiment1_kamaboko.txt \
  --candidates regenerated/experiment1/kamaboko/candidates.csv \
  --target かまぼこ \
  --max-tokens 3000 \
  --output-dir regenerated/experiment1/kamaboko
```

### Experiment 2 example (Laptop computer)

```bash
python src/generate_candidates.py \
  --experiment experiment2 \
  --prompt prompts/candidate_generation/experiment2_laptop_computer.txt \
  --max-tokens 1200 \
  --output-dir regenerated/experiment2/laptop_computer

python src/generate_descriptions.py \
  --experiment experiment2 \
  --prompt prompts/description_generation/experiment2_laptop_computer.txt \
  --candidates regenerated/experiment2/laptop_computer/candidates.csv \
  --project PC \
  --max-tokens 3500 \
  --output-dir regenerated/experiment2/laptop_computer

python src/embed_and_cluster.py \
  --input regenerated/experiment2/laptop_computer/candidate_descriptions.csv \
  --output-dir regenerated/experiment2/laptop_computer/clustered \
  --clusters 10
```

Use `--project restaurant` and `--project suit` with their corresponding prompt
files for the other targets.

The original Experiment 2 notebook's candidate-generation system message
contained the literal text `{project}` because it was not an f-string; the
public generator preserves that behavior. The Restaurant and Suit candidate
prompts also literally mention `PC` in one hierarchy-description line. These
archived prompts are preserved as used in the experiment; apparent wording
quirks are intentionally retained for reproducibility.

The `gpt-4o-mini` alias was not tied to a date-specific snapshot. API output can
differ even with the same prompt, temperature, and token limit, so regenerated
results should be treated as conceptual replications rather than reruns of the
archived outputs.

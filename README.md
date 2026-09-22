# TQMBE Evaluation-Axis Selection: Reproduction Materials

This repository contains the public, de-identified materials that could be
unambiguously linked to the TQMBE manuscript on human-in-the-loop selection of
subjective-quality evaluation criteria.

## Study overview

The proposed workflow uses generative AI to create candidate criteria and
contextual descriptions, concatenates each label and description, embeds the
text, clusters semantically related candidates, extracts centroid-nearest
representatives, and leaves the final review and selection to a human.

The archived runs used OpenAI GPT-4o mini (`gpt-4o-mini`) at temperature 0.4
and `text-embedding-3-small` embeddings. The implementation used the
`gpt-4o-mini` alias, not a date-specific snapshot. Re-running the API can
therefore produce outputs different from those used in the manuscript. The
actual archived outputs are included so that the reported analysis can be
reproduced without calling the API.

## Repository scope

- Experiment 1: the identifiable Kamaboko generation run (100 requested; 78
  retained pairs), manuscript-reported recovery classifications, and recovery
  aggregation. The final Kamaboko clustering run could not be uniquely
  identified. No Wristwatch generation or clustering files were present.
- Experiment 2: final AI outputs for Laptop computer, Restaurant, and Suit;
  k-means with `k=10`, `random_state=42`, and `n_init="auto"`; participant-facing
  AI material; de-identified criterion sets, timing and familiarity data; 672
  de-identified evaluator judgments; analysis outputs and figures.
- Source research workbooks, names, email addresses, consent/ethics material,
  correspondence, and earlier exploratory runs are not included.

See [EXTRACTION_REPORT.md](docs/EXTRACTION_REPORT.md) for file-level decisions
and unresolved gaps.

## Data availability and limitations

This repository contains the anonymized data, evaluator judgments, prompts,
archived AI outputs, and analysis code available for reproducing the analyses
reported in the study.

For Experiment 2, the repository includes the prompts, archived AI-generated
outputs, anonymized evaluation-criterion sets, evaluator judgments, task-time
and familiarity data, analysis code, and derived results used in the reported
analyses.

For Experiment 1, the repository includes the archived materials that could be
reliably identified from the original experimental records and the data
underlying the reported recovery results. Some intermediate artifacts used in
the original workflow could not be uniquely identified: in particular, the
final clustering run for the Kamaboko analysis and the generation and
clustering archives for the Wristwatch analysis. These materials are therefore
not presented as fully reproducible experimental artifacts. See the proposed
manuscript statement in
[DATA_AVAILABILITY.md](docs/DATA_AVAILABILITY.md).

## Experiments

Experiment 1 compared generated criteria with criteria reported by earlier
studies for Kamaboko and Wristwatch. The manuscript reports recovery of 6/12
(50%) and 12/20 (60%), respectively.

Experiment 2 compared Human-only (`H`), AI-assisted-from-start (`A`), and
Human-then-AI-revision (`H_to_A`) workflows for Laptop computer, Restaurant,
and Suit. The archived AI runs contain 89, 80, and 91 clustered candidates and
30, 29, and 30 presented representatives, respectively.

## Directory structure

```text
prompts/                         Japanese generation prompts
src/                             generation, clustering, analysis, and figure code
data/experiment1/                Kamaboko archive and recovery classifications
data/experiment2/ai_outputs/     final saved AI/embedding/clustering outputs
data/experiment2/criterion_sets_anonymized/
data/experiment2/evaluator_judgments_anonymized/
data/experiment2/task_time_anonymized/
data/experiment2/familiarity_anonymized/
data/experiment2/participant_materials/
results/experiment1/             recovery table
results/experiment2/             analysis tables, metrics, and figures
docs/                            data dictionary and reproduction/extraction notes
```

## Environment setup

Python 3.10 or later is required by the public scripts.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Package versions are not pinned because the source research folder did not
record a complete, authoritative environment lock file. The requirements list
contains only packages imported by the public scripts.

## Reproduce the archived analysis

No OpenAI API key is needed for the following commands:

```bash
python src/analyze_experiment1.py
python src/analyze_experiment2.py
python src/make_figures.py
```

To verify representative extraction from a saved embedding matrix, for example:

```bash
python src/embed_and_cluster.py \
  --input data/experiment2/ai_outputs/laptop_computer/candidate_descriptions.csv \
  --embeddings data/experiment2/ai_outputs/laptop_computer/embeddings.npy \
  --output-dir reproduced/laptop_computer \
  --clusters 10
```

Detailed commands for all targets are in
[REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md).

## Regenerate AI outputs

Set the key in the environment; do not store it in this repository:

For an interactive shell, one option that avoids saving the value in shell
history is:

```bash
read -s OPENAI_API_KEY && export OPENAI_API_KEY
```

Then run the generation scripts with the relevant prompt, target/project name,
and manuscript token limit. Examples are provided in
[REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md). API regeneration is a conceptual
replication, not a byte-for-byte reproduction, because no date-specific model
snapshot was fixed.

## Data and anonymization

Participant IDs were normalized to `P01`–`P05`; evaluator IDs were normalized
to `E01`–`E02`. No mapping to real identities is included. Set `S06`, an older
duplicate/revision excluded by the final analysis, is not included. Names,
email addresses, detailed affiliation/contact information, raw participant and
evaluator workbooks, and ethics/recruitment material were excluded.

The final criterion-selection forms recorded criterion labels but did not
contain criterion descriptions; `criterion_description` is therefore blank
rather than inferred. See [DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md).

## Third-party materials

PDFs and underlying data from previous studies are not redistributed. The
normalized Experiment 1 classifications are transcribed from the manuscript's
own results narrative/table solely to reproduce the reported recovery counts.
Consult the manuscript reference list for the original studies.

## Citation

`CITATION.cff` contains a manuscript citation placeholder. Replace the title
and add the final DOI after publication.

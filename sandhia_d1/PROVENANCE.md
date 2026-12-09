# Provenance: `sandhia_d1/`

| | |
|---|---|
| Author | Sandhia Maheshwari (GitHub `Sandhia21`; her commits are linked to `sandhia2024`) |
| Source | https://github.com/Sandhia21/d1, branch `main` |
| Commit | `23903327f47aa40d8e6b6675a156b26ca34cdee0` ("Remove D2 folder", 2026-12-09) |
| Method | `git archive` of the listed paths at that commit. Files are byte-identical to the source; nothing was edited. `README.md` and this file were added for the submission. |
| Licence | None declared upstream. Sandhia keeps all rights; included for course assessment. |
| Imported | 2026-12-09 |

## Included (40 files)
- `.gitignore`
- `baseline/evaluate_baseline.py`
- `baseline/manifests/mbppplus-v020-candidate20/manifest.jsonl`
- `distillation/`:
  - all 15 top-level `*.py` scripts;
  - 4 `*.sbatch` and 2 `*.sh` job files;
  - `config.json` and `smoke-peft-wheels.txt`;
  - `manifests/full-200-40/provenance.json`;
  - `tests/` (10 files);
  - `finish/review_batches.py` and `finish/revise_review.py`.
- `model/config.json`

## Not included, and why
| Excluded | Reason | Where it is |
|---|---|---|
| `evaluation/s_vs_d1/` (`metrics.json`, `report.md`, `comparison.csv`) | Contains personal cluster paths and job identifiers. Its figures are quoted in this directory's README. | Her repository |
| `distillation/README.md`, `baseline/stage3/`, `baseline/stage3-generation-report.md`, `distillation/finish/*.md`, `full-dataset-handoff.md`, `smoke-*.md`, the signoff documents | Run reports and runbooks with cluster host, path or job details | Her repository |
| `distillation/manifests/full-200-40/{train,validation}.jsonl` | Training data built from third-party CodeSearchNet repositories under mixed licences, so it is not redistributed here | Her repository |
| `distillation/license-candidates.json` (18 MB), review packets, approval evidence, CSVs, `full-200-40-v3.zip`, `finish/full-200-40-v3-cs541-20261127/` | Bulk dataset-review records and duplicates. The frozen bundle's scripts are byte-identical to the included top-level ones (checked). | Her repository |

## Checks
- **Secret scan:** gitleaks over her full history found 8 matches, all in `license-candidates.json`. They are 40-hex git commit SHAs flagged by a generic rule, so they are false positives, and that file is excluded.
- **History:** her history was not merged. The removed `d2/` folder in an earlier commit stays out of this repository.

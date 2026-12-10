# Provenance: `sandhia_d1/`

| | |
|---|---|
| Author | Sandhia Maheshwari (GitHub `Sandhia21`; her commits are linked to `sandhia2024`) |
| Source | https://github.com/Sandhia21/d1, branch `main`, commit `23903327f47aa40d8e6b6675a156b26ca34cdee0` ("Remove D2 folder", 2026-12-09) |
| Permission | **Publication permission.** The author gave the team lead permission to publish this project code in this repository (reported by the team lead, 2026-12-09). No licence has been chosen, so the author keeps copyright. The repository's Apache-2.0 licence does **not** apply to this directory. |
| Imported | 2026-12-09 (code and tests first, then results and run documentation) |

## Included: 79 of her 132 files
- **Byte-identical (70 files):**
  - all code: every `*.py`, `*.sh` and `*.sbatch`, including the frozen `finish/full-200-40-v3-cs541-20261127/` bundle scripts;
  - the 10 test modules;
  - the configuration files (`distillation/config.json`, `model/config.json`, `smoke-peft-wheels.txt`);
  - the MBPP+ task manifest and dataset provenance records;
  - the repository licence review (`distillation/repository-license-review.csv`);
  - the paired comparison table `evaluation/s_vs_d1/comparison.csv`;
  - her run documentation without personal identifiers.
- **With her cluster username masked (9 documents).** `smaheshwari@turing.wpi.edu` became `<user>@<cluster>`, and `/scratch/smaheshwari` became `/scratch/<user>`. Nothing else changed: every number, job id and command is as in her file. The sha256 of each original:

| File | Original sha256 |
|---|---|
| `distillation/finish/COMMANDS.md` | `f866ae2199267797…` |
| `distillation/finish/FINAL_REPORT.md` | `962f1d4904ce164f…` |
| `distillation/full-dataset-handoff.md` | `86f4818a04d29d7c…` |
| `distillation/smoke-v3-signoff-and-runbook.md` | `958f2ec8515a0f97…` |
| `distillation/smoke-v4-execution.md` | `b9e161dad751b8c0…` |
| `distillation/smoke-v4-scoring.md` | `6803446d940b9dba…` |
| `distillation/smoke-v4-signoff-and-runbook.md` | `0c3ece167bff1683…` |
| `evaluation/s_vs_d1/metrics.json` | `9f54c8665da96e71…` |
| `evaluation/s_vs_d1/report.md` | `7cf73b334aa99899…` |

- **Not included:** her root `README.md`, which is 5 bytes. The team's description is `README.md` here.

## Left in her repository (53 files), and why
| Files | Reason |
|---|---|
| `distillation/manifests/full-200-40/{train,validation}.jsonl` and the same files in the frozen bundle | Training data built from CodeSearchNet functions in third-party repositories under mixed licences |
| `distillation/full-dataset-review/` (30 files), `distillation/smoke-subset-review*.md`, review packets, `finish/*.json` approval and attestation records, `license-candidates.json` (18 MB), `prompt-review.csv`, `final-prompt-recommendations.csv`, `full-200-40-v3.zip` | Row-level dataset-review records. They quote the third-party source docstrings and prompts |

Two of her 42 tests read two of these review files (`smoke-subset-review-v4.md` and `full-dataset-review/final-approval-v3/review-packet.json`). They therefore pass only in her repository, where all 42 pass.

## Checks
- **Secrets:** gitleaks over her full history found 8 matches, all in `license-candidates.json`. They are 40-hex commit SHAs, so false positives, and that file is not included. A scan of the included files finds nothing.
- **History:** her history was not merged. The removed `d2/` folder stays out.

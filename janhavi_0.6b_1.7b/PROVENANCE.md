# Provenance: `janhavi_0.6b_1.7b/`

| | |
|---|---|
| Author | Janhavi Gajanan Belnekar (GitHub `Janhavi30052002`; username awaiting her confirmation) |
| Source | Her code package `ultron_janhavi_code.zip` (10 files, dated 2026-11-27), given by the author to the team lead |
| Method | Unzipped verbatim. All 10 files, including her `README.md`, are byte-identical to the package. The team's summary is in `TRACK_OVERVIEW.md`; it and this file were added for the submission. |
| Permission | **Publication permission.** The author gave the team lead permission to publish this project code in this repository (reported by the team lead, 2026-12-09). No licence has been chosen, so the author keeps copyright. The repository's Apache-2.0 licence does **not** apply to this directory. |
| Imported | 2026-12-09 |

## Contents
| Path | What it is |
|---|---|
| `README.md` | Her own description: protocol, arms, Slurm commands, results and limitations |
| `part2_termination/turing_term.py` (+ `run_term.sbatch`) | T0 baseline → verified rows → teacher scoring → S and D1 training → evaluation → paired bootstrap (10,000 resamples, seed 0) |
| `part2_termination/turing_d2.py` (+ `run_d2.sbatch`) | Exploratory verification-only D2 |
| `part1_qwen25_coder/` | Part 1: the Qwen2.5-Coder-1.5B/7B KD baseline, as a Slurm script and a Colab notebook (no saved outputs) |
| `tools/regrade_saved_answers.py` | Re-grades a teammate's saved answers with her shared grader. She used it on Mina's 4B T0/S/D1 package. |
| `data/final_tasks.json` | The 50 shared MBPP test tasks (public benchmark, CC BY 4.0). sha256 `63eff33f…`, identical to `mina_4b/results/final_tasks.json`. |

## Not available
- **Run outputs:** the package has no results folders, generations, adapters or teacher scores. The 0.6B/1.7B counts in the report are therefore **as reported by the author**.
- **To re-grade them:** her `shared_0.6B` and `shared_1.7B` results folders, the evaluation JSON of each arm, would be needed.

## Checks
- No credentials or tokens.
- The job files use `$USER`, plus the course's Slurm account and partition names.
- The notebook has no stored outputs.
- All Python files compile.

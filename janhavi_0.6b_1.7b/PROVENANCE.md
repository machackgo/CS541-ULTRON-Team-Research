# Provenance: `janhavi_0.6b_1.7b/`

| | |
|---|---|
| Author | Janhavi Gajanan Belnekar (GitHub `Janhavi30052002`; username awaiting her confirmation) |
| Source | Code package `ultron_janhavi` (`ultron_janhavi_code.zip`; 10 files, dated 2026-11-27), provided by the author to the team lead |
| Method | Unzipped verbatim. Every file, including `README.md`, is hers and unchanged. Only this `PROVENANCE.md` was added. |
| Licence | None declared. Janhavi keeps all rights; included for course assessment. |
| Imported | 2026-12-09 |

## Contents
`README.md` is her own description: protocol, arms, Slurm commands, results and limitations.

| Path | What it is |
|---|---|
| `part2_termination/turing_term.py` (+ `run_term.sbatch`) | T0 baseline → verified rows → teacher scoring → S and D1 training → evaluation → paired bootstrap (10,000 resamples, seed 0) |
| `part2_termination/turing_d2.py` (+ `run_d2.sbatch`) | Exploratory verification-only D2 |
| `part1_qwen25_coder/` | Part 1: the Qwen2.5-Coder-1.5B/7B KD baseline, as a Slurm script and a Colab notebook (no saved outputs) |
| `tools/regrade_saved_answers.py` | Re-grades a teammate's saved answers with her shared grader. She used it on Mina's 4B T0/S/D1 package. |
| `data/final_tasks.json` | The 50 shared MBPP test tasks (public benchmark). sha256 `63eff33f…`, identical to `mina_4b/results/final_tasks.json`. |

## What is not available
- **Run outputs:** no results folders, generations, adapters or teacher scores are in the package.
- **Consequence:** the 0.6B/1.7B counts in the report are **as reported by the author** and cannot be re-graded from this repository.
- **To re-grade them:** her `shared_0.6B` and `shared_1.7B` results folders are needed (the evaluation JSON of each arm).

## Checks
- **Secrets:** no credentials, tokens or personal paths. The job files use `$USER` and the course's Slurm account and partition names.
- **Notebook:** the notebook has no stored outputs.
- **Syntax:** all Python files parse.

# Janhavi Gajanan Belnekar: 0.6B and 1.7B tracks (summary by the team lead; her own README is [`README.md`](README.md))

> **Code location.** Janhavi's code is **in this directory**, unchanged from her code package: her own [`README.md`](README.md), `part1_qwen25_coder/`, `part2_termination/`, `tools/` and `data/`. **Publication permission.** The author gave the team lead permission to publish this project code in this repository (reported by the team lead, 2026-12-09). No licence has been chosen, so the author keeps copyright. The repository's Apache-2.0 licence does **not** apply to this directory. **Model weights:** none are available. Her 0.6B and 1.7B adapters were never provided to the team and were not found in any team source or on Hugging Face, so nothing is published. Her raw outputs and adapters were not provided, so the counts below are **as reported by the author** and cannot be re-graded from this repository.

## Setup
| | |
|---|---|
| Students | `Qwen/Qwen3-0.6B` (rev `c1899de289a0`), `Qwen/Qwen3-1.7B` (rev `70d244cc86cc`) |
| Teacher | `Qwen/Qwen3-8B` (rev `b968826d9c46`), top-16 scores stored |
| Test set | The 50 shared MBPP sanitized tasks (identical file to the 4B track, sha256 `63eff33f…`) |
| Decoding | 512 thinking + 512 answer tokens, greedy, one attempt; forced close if `</think>` has not appeared |
| Training rollouts | 4 samples per problem (temperature 0.6, top-p 0.95, top-k 20); verified rows: 257 (0.6B) and 385 (1.7B) |
| Training | LoRA r 16, α 32, dropout 0, all linear layers; AdamW lr 1e-4, clip 1.0; one epoch; seed 0; one 24 GB A30 per run |
| Statistics | Paired bootstrap, 10,000 resamples, seed 0 |

## Pipeline (her `part2_termination/turing_term.py`)
1. T0 baseline.
2. Verified rows.
3. Teacher scoring.
4. Train S (CE) and D1 (0.75 CE + 0.25 bucketed KL, with `</think>` as its own bucket).
5. Evaluate.
6. Paired bootstrap.

**Verification-only D2** (`turing_d2.py`) cuts each trace at the earliest line end where the frozen student's forced answer passes the training tests (≥ 64 tokens apart, ≥ 64 in, ≥ 32 before the stop). It is **not** the registered D2.

**Part 1** (`part1_qwen25_coder/`): a Qwen2.5-Coder-1.5B student with a 7B teacher. The non-thinking model never exhausted its budget (200/200 natural stops, pass@1 0.58), which motivated the switch to Qwen3 thinking models.

**Independent check:** `tools/regrade_saved_answers.py` re-graded Mina's saved 4B T0/S/D1 answers, and they matched.

## Results (50 tasks; counts; as reported)
| Student | Arm | Natural | U | F | Premature | Gap |
|---|---|---:|---:|---:|---:|---:|
| 1.7B | T0 | 3 | 3 | 28 | 0 | 25 |
| 1.7B | S | 6 | 5 | 31 | 1 | 26 |
| 1.7B | D1 | 7 | 6 | 32 | 1 | 26 |
| 1.7B | Verification-only D2 | 46 | 24 | 24 | 22 | 0 |
| 0.6B | T0 | 7 | 4 | 25 | 3 | 21 |
| 0.6B | S | 19 | 11 | 24 | 8 | 13 |
| 0.6B | D1 | 9 | 7 | 30 | 2 | 23 |
| 0.6B | Verification-only D2 | 48 | 19 | 20 | 29 | 1 |

- **Teacher `p(</think>)`:** ≈ 1 at natural closes and ≈ 1e-15 at forced closes.
- **D1 − T0 in F:** +8 points (1.7B) and +10 points (0.6B). These are observed differences; significance was not established.

## Limitations (as she states them)
- **No qualified sandbox.** Generated code runs in a separate process with a timeout, with no network or filesystem isolation.
- **Not bit-reproducible.** Attention kernels are non-deterministic, and there is one training run per arm.
- **Teacher scores not numerically qualified.** Only the top-16 were stored (the 4B track used top-64).
- **Small evaluation.** 50 problems, one greedy attempt each.

## Reproduce
- Her code needs one 24 GB GPU per run and the Hugging Face models above.
- Commands are in her package README (private submission).
- In outline: `run_term.sbatch` with `STUDENT=Qwen/Qwen3-0.6B` or `Qwen/Qwen3-1.7B`, `TEACHER=Qwen/Qwen3-8B` and the shared task file; then `run_d2.sbatch` for D2.

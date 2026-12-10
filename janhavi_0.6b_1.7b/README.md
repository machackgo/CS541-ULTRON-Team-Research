# VERL-X / ULTRON — Janhavi's individual track (code)

Termination-aware distillation on small Qwen3 thinking models, evaluated with the team's shared MBPP protocol.
Author: Janhavi Belnekar · CS541 Deep Learning, WPI · November 2026.

## Contents

| Path | What it is |
| --- | --- |
| `part2_termination/turing_term.py` | Main pipeline: T0 baseline → verified rows → teacher scoring → train S and D1 → evaluate → paired bootstrap |
| `part2_termination/run_term.sbatch` | Slurm job file for `turing_term.py` (cs541 / academic / 1×A30 / 24 GB) |
| `part2_termination/turing_d2.py` | **Exploratory D2** on an existing `turing_term.py` results folder |
| `part2_termination/run_d2.sbatch` | Slurm job file for `turing_d2.py` |
| `part1_qwen25_coder/turing_kd.py`, `run_kd.sbatch` | Part 1: Qwen2.5-Coder-1.5B student / 7B teacher (non-thinking) |
| `part1_qwen25_coder/ultron_kd_colab.ipynb` | Same as part 1, as a Colab notebook (T4 GPU) |
| `tools/regrade_saved_answers.py` | Re-grades a teammate's saved answers with the shared grader and runs the bootstrap (used to check Mina's 4B package) |
| `data/final_tasks.json` | The 50 shared MBPP test tasks (task IDs 89–161), sha256 `63eff33f529f` — from Mina |

No model weights, results or credentials are included.

## Shared evaluation protocol (`PROTOCOL=shared`)

Matches Mina's `compare_final.py` exactly (prompts verified identical on all 50 tasks):

- Tasks: `data/final_tasks.json` (MBPP sanitized test, offset 36, length 50); the file hash is checked on every run.
- Prompt: MBPP description + `Use the function name(s) ...` + `Return only Python code in one fenced code block.`
- 512 thinking tokens, then 512 answer tokens; greedy (`do_sample=False`); one attempt per problem.
- If `</think>` has not appeared by the thinking limit, the cue `"\n</think>\n\n"` is appended (forced close).
  Ending the turn without `</think>` counts as a failed, non-natural attempt.
- Grading: first complete Python fenced block + supplied imports and asserts, 3-second timeout.
- Measures: **U** = closed naturally and passed; **F** = passed (forced or not); **closure gap** = F − U;
  **premature** = closed naturally but failed. Paired bootstrap, 10,000 resamples, seed 0.

Training rollouts use the same prompt and budgets but sample 4 attempts per problem (temperature 0.6, top-p 0.95, top-k 20)
on MBPP sanitized train + validation (163 problems, zero overlap with the 50 test tasks — checked in code).

## Arms

| Arm | Training rows | Loss |
| --- | --- | --- |
| T0 | none | – |
| S | verified (passing) student rollouts | cross-entropy |
| D1 | same rows, same order | 0.75 × CE + 0.25 × bucketed KL to the teacher (top-16 tokens + `</think>` bucket + tail) |
| D2 (exploratory) | same rows, each cut at the earliest line end (≥ 64 tokens apart, ≥ 64 in, ≥ 32 before the stop) where the frozen student's forced answer passes the training tests; rows with no passing cut stay as in D1 | same as D1 |

LoRA r = 16, α = 32, dropout 0, all linear layers; AdamW, lr 1e-4 (practice value, matches Mina), clip 1.0;
one epoch, one update per row; seed 0.

**D2 is not the registered D2.** The registered D2 needs ≥ 4 candidate stops spaced 256 tokens apart, which a 512-token
thinking span cannot provide; this verification-only variant was designed afterwards (27 Nov 2026) and is post-diagnostic.
The registered H1 (D2 vs D1) remains untested.

## How to run on Turing

```bash
ssh <you>@turing.wpi.edu
cd /scratch/$USER/ultron                     # put the part2 files and data/final_tasks.json here
module load python uv
uv init --bare . && uv add torch transformers datasets accelerate peft bitsandbytes
export HF_HOME=/scratch/$USER/hf_cache
uv run hf download Qwen/Qwen3-0.6B && uv run hf download Qwen/Qwen3-1.7B && uv run hf download Qwen/Qwen3-8B
uv run python -c "from datasets import load_dataset; load_dataset('google-research-datasets/mbpp','sanitized')"
mkdir -p logs

# 1) baseline, rows and teacher scores (no training)
sbatch --time=02:00:00 --export=ALL,PROTOCOL=shared,EVAL_TASKS_FILE=final_tasks.json,STUDENT=Qwen/Qwen3-0.6B,TEACHER=Qwen/Qwen3-8B,OUT_DIR=shared_0.6B run_term.sbatch
# 2) train and evaluate S and D1 (re-uses everything from step 1)
sbatch --time=02:00:00 --export=ALL,PROTOCOL=shared,EVAL_TASKS_FILE=final_tasks.json,STUDENT=Qwen/Qwen3-0.6B,TEACHER=Qwen/Qwen3-8B,OUT_DIR=shared_0.6B,STOP_AFTER=8 run_term.sbatch
# 3) exploratory D2
sbatch --export=ALL,OUT_DIR=shared_0.6B,EVAL_TASKS_FILE=final_tasks.json run_d2.sbatch
```

Change `STUDENT` and `OUT_DIR` for the 1.7B. Edit `--account` / `--partition` in the `.sbatch` files for your own allocation.
Every stage saves its output and is skipped if it already exists; a results folder refuses to mix runs with different settings.

## Results (50 shared tasks; counts)

| Student | Arm | Closed naturally | U | F | Gap | Premature |
| --- | --- | --- | --- | --- | --- | --- |
| 0.6B | T0 | 7 | 4 | 25 | 21 | 3 |
| 0.6B | S | 19 | 11 | 24 | 13 | 8 |
| 0.6B | D1 | 9 | 7 | 30 | 23 | 2 |
| 0.6B | D2 | 48 | 19 | 20 | 1 | 29 |
| 1.7B | T0 | 3 | 3 | 28 | 25 | 0 |
| 1.7B | S | 6 | 5 | 31 | 26 | 1 |
| 1.7B | D1 | 7 | 6 | 32 | 26 | 1 |
| 1.7B | D2 | 46 | 24 | 24 | 0 | 22 |

Verified rows: 257 (0.6B), 385 (1.7B). Teacher `p(</think>)`: ≈ 1 at natural closes, ≈ 1e-15 at forced closes.
Model revisions: Qwen3-0.6B `c1899de289a0`, Qwen3-1.7B `70d244cc86cc`, Qwen3-8B `b968826d9c46`.

## Known limitations

- **No qualified sandbox.** Generated code runs in a separate Python process with a timeout, in a temporary folder,
  inside Slurm jobs on compute nodes — no network or filesystem isolation. This deviates from the team's sandbox rule.
- Training is not bit-for-bit reproducible (non-deterministic attention kernels); one training run per arm.
- Teacher scores were not numerically qualified; top-16 stored (Mina's 4B used top-64).
- 50 problems, one greedy attempt; MBPP task 160 accepts only specific tuples (kept unchanged).
- Python 3.14 prints harmless `SyntaxWarning` lines when parsing some MBPP reference solutions.

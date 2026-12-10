> **Code location.** Mina Fahmy's code and results are **in this directory**, copied byte-for-byte from her repository https://github.com/minakfahmy/verl-x-termination-distillation (branch `4b-termination-distillation_Mina_Fahmy` @ `1921e0eb`). Extra result files from her shared packages are in `results/` (see [`PROVENANCE.md`](PROVENANCE.md)). **Her trained adapters are public on Hugging Face: [ULTRON-4B-Mina](https://huggingface.co/MOHDMUBASHIR/ULTRON-4B-Mina)** (`S/`, `D1/`, `D2-revised/`). **Publication permission.** The author gave the team lead permission to publish this project code in this repository (reported by the team lead, 2026-12-09). No licence has been chosen, so the author keeps copyright. The repository's Apache-2.0 licence does **not** apply to this directory.

# Mina Fahmy: 4B termination-aware distillation (Qwen3-4B-Thinking-2507)

> This README was written for the team submission. The code and results are Mina's, copied unchanged from her repository; see [`PROVENANCE.md`](PROVENANCE.md).

## Setup
| | |
|---|---|
| Student | `Qwen/Qwen3-4B-Thinking-2507`, revision `768f209d9ea81521153ed38c47d515654e938aea` |
| Teacher | `Qwen/Qwen3-8B`, revision `b968826d9c46dd6066d109eabc6255188de91218` |
| Test set | 50 MBPP sanitized test tasks (`results/final_tasks.json`, sha256 `63eff33f…`), shared with Janhavi's 0.6B/1.7B track |
| Decoding | 512 thinking tokens, then 512 answer tokens; greedy. If `</think>` has not appeared by the budget, it is appended (forced close). |
| Grading | First complete Python fenced block, run against MBPP's tests with a 3-second timeout |
| Training (S, D1, D2) | 66 verified student traces; LoRA r 16, α 32, dropout 0, all linear layers; AdamW lr 1e-4; one epoch; seed 0 |

## Arms and scripts
| Arm | Training | Scripts |
|---|---|---|
| T0 | none (untouched student) | Evaluated alongside each trained arm by `evaluate_*.py` (the `original` field in `results/*_evaluation*.jsonl`) |
| S | CE on the student's own verified traces | `generate_s_rollouts.py`, `train_s.py`, `evaluate_s.py` |
| D1 | 0.75 CE + 0.25 bucketed forward KL to the teacher (`</think>` bucket) | `score_d1_teacher.py`, `prepare_d1.py`, `train_d1.py`, `evaluate_d1.py` (`resume_d1.py` resumes an interrupted D1 evaluation) |
| Revised D2 (exploratory) | Traces cut at a stop chosen from the teacher's top-3 earlier-stop candidates, spaced ≥ 64 tokens apart, with no probability floor. The registered floor of 10⁻³ left zero eligible traces. | `inspect_d2_stops.py` (candidates), `probe_d2.py` (forced-answer probes), `score_d2_teacher.py`, `train_d2.py`, `evaluate_d2.py` |

`compare_final.py` wrote `results/final_tasks.json` (the 50 shared tasks) and fixed the shared evaluation protocol that Janhavi's track reuses. It was first used for an earlier development comparison. The other scripts (`first_run.py`, `compare_v1_development.py`, `compare_v2.py`, `compare_models.py`, `generate_teacher*.py`, `train_lora*.py`, `closure_metrics.py`) are her earlier development steps.

## Results (counts of 50; `results/T0_S_D1_metrics.json` and `results/d2_revised_evaluation.jsonl` and [`results/D2_revised_metrics.json`](results/D2_revised_metrics.json))
| Arm | Natural | U | F | Premature | Gap |
|---|---:|---:|---:|---:|---:|
| T0 | 5 | 2 | 36 | 3 | 34 |
| S | 5 | 3 | 35 | 2 | 32 |
| D1 | 8 | 4 | 35 | 4 | 31 |
| Revised D2 | 50 | 31 | 31 | 19 | 0 |

**Revised D2 trade-off.**
- U rose from 4 to 31 (p = 1.5 × 10⁻⁸ vs. D1).
- F fell from 35 to 31 (−8 points; 95% CI −20 to +4; p = 0.34). Every problem now closed naturally, and 19 of those closes were premature.
- T0/S/D1 differences in natural stops, U and F are not significant (exact McNemar p ≥ 0.375).

**Verification level.**
- **T0/S/D1:** re-graded independently from the saved outputs in `results/`.
- **Revised D2:** counts as reported by the author.
- **Natural stops:** these counts (5/5/8/50) can be recomputed from the saved files without executing any code. Checked on 2026-12-09.

## Running
Run from `mina_4b/`; the scripts read and write `results/`.
- **Requirements:** a CUDA GPU, plus `torch`, `transformers`, `peft` and `huggingface_hub`.
- **What is missing:** the trained adapters and teacher-score tensors are not included. Evaluating the trained arms therefore requires retraining.
- **Code safety:** grading runs generated code in a subprocess with a timeout. It is not a qualified sandbox.

> **Code location.** Sandhia Maheshwari's code, tests, configurations, evaluation results and run documentation are **in this directory**, copied from her repository https://github.com/Sandhia21/d1 (`main` @ `23903327`). Her distilled model is not published: it is in her own cluster account, and permission for weights has not been given. Code files are byte-identical; see [`PROVENANCE.md`](PROVENANCE.md) for the nine documents in which her cluster username was masked and for the dataset-review records left in her repository. **Publication permission.** The author gave the team lead permission to publish this project code in this repository (reported by the team lead, 2026-12-09). No licence has been chosen, so the author keeps copyright. The repository's Apache-2.0 licence does **not** apply to this directory.

# Sandhia Maheshwari: paired D1 coding-efficiency pilot

> This README was written for the team submission from Sandhia's repository and her evaluation report. The code below is hers, copied unchanged; see [`PROVENANCE.md`](PROVENANCE.md). Her own full repository, including her evaluation report, is at https://github.com/Sandhia21/d1 (commit `23903327f47aa40d8e6b6675a156b26ca34cdee0`).

## What was done
A paired comparison of a baseline coding model and a distilled student on the **same 20 MBPP+ v0.2.0 tasks**, in frozen order:
- greedy decoding, BF16;
- a 256-new-token cap;
- NVIDIA A30 GPUs.

| | Model |
|---|---|
| Baseline ("S" in her files) | `Qwen/Qwen2.5-Coder-1.5B-Instruct`, untouched |
| Distilled ("D1" in her files) | the same model after LoRA fine-tuning on outputs of the teacher `Qwen/Qwen2.5-Coder-7B-Instruct` |

**Distillation method (from `distillation/train.py` and `distillation/config.json`).**
- **Loss:** token-level cross-entropy on the teacher-generated responses. This is sequence-level distillation; there is no KL term, so it is *not* the team's 0.75 CE + 0.25 KL loss.
- **LoRA:** r 16, α 32, dropout 0.05, on `q/k/v/o_proj`.
- **Training:** AdamW at lr 1e-4, one epoch, gradient accumulation 8, seed 541.
- **Prompts:** CodeSearchNet Python v2, split by upstream partition and repository. After teacher-output filtering, 196 training and 40 validation examples remained. The prompts were screened against the 20 MBPP+ tasks.

## Result (efficiency only; from her `evaluation/s_vs_d1/metrics.json`)
| Metric | Baseline | Distilled | Difference |
|---|---:|---:|---:|
| Mean generation time | 4.256 s | 1.915 s | −2.341 s (**55.0% lower**) |
| Mean generated tokens | 195.7 | 81.85 | −113.85 |
| Token-cap hits | 8/20 | 0/20 | −8 |
| EOS finishes | 12/20 | 20/20 | +8 |
| **Functional correctness (pass@1)** | **not scored** | **not scored** | **unknown** |

> **This is not a correctness result.** Shorter, faster outputs may be correct or incorrect. EvalPlus scoring was prepared (`score_pilot_*`) and isolation-tested, but not run.
>
> These models have no `</think>` phase. The EOS counts are kept separate from the reasoning-closure metrics used in the other tracks.

## Files
| Path | Purpose |
|---|---|
| `baseline/evaluate_baseline.py` | Generation for an approved task manifest: greedy, 256-token cap. Records per-case time and tokens. |
| `baseline/manifests/mbppplus-v020-candidate20/manifest.jsonl` | The 20 frozen MBPP+ task prompts (public benchmark) |
| `distillation/audit_licenses.py`, `prepare_manifests.py`, `build_review_packet.py`, `refill_full_dataset.py`, `review_full_selection.py`, `amend_full_selection.py`, `check_refill_sources.py`, `prepare_full_signoff.py`, `smoke_manifest.py`, `finish/review_batches.py`, `finish/revise_review.py` | Licence screening, prompt selection, and the review and approval workflow for the distillation dataset |
| `distillation/teacher_generate.sbatch` | Teacher generation job |
| `distillation/prepare_data.py` | Joins the prompt manifests with the teacher generations into train and validation JSONL |
| `distillation/train.py`, `train.sbatch`, `config.json` | LoRA training of the student, and export of the merged checkpoint |
| `distillation/infer_distilled.sbatch`, `submit_distilled_eval.sh` | Distilled-model inference on the same 20 tasks |
| `distillation/check_smoke_run.py`, `compare_smoke.py` | Audit and pairing of the two runs, and the efficiency report. Solutions are not executed. |
| `distillation/score_pilot_apptainer.py`, `score_pilot_in_container.py`, `score_pilot_cpu.sbatch`, `score_pilot_isolated.sh` | EvalPlus v0.2.0 scoring in an isolated container (prepared, not run) |
| `distillation/manifests/full-200-40/provenance.json` | Hashes of the approved dataset |
| `distillation/tests/` | 42 unit tests |
| `model/config.json` | Student model configuration |

## Running
```bash
# from sandhia_d1/ ; standard library only
python -m unittest discover -s distillation/tests -t distillation/tests
```

**Test results.**
- **Here:** 40 of 42 tests pass. The other two read review-data files that are kept only in her repository:
  - `distillation/smoke-subset-review-v4.md`;
  - `distillation/full-dataset-review/final-approval-v3/review-packet.json`.
- **On her full repository at the pinned commit:** all 42 pass. Verified on 2026-12-09.

**Not here: GPU training and inference.** These need:
- the Slurm job files (set your own allocation);
- the CodeSearchNet archive;
- the dataset files (`distillation/manifests/full-200-40/train.jsonl`, `validation.jsonl`), which are in her repository.

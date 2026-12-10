# Mohammed Mubashir Uddin Faraz: 27B ULTRON track

> **Exploratory only.** The 27B comparison is a feasibility experiment and not a decisive test of H1. The registered confirmatory evaluation (K = 2) was **not completed**.

This directory is the public research release [ULTRON-VERLX](https://github.com/machackgo/ULTRON-VERLX) (Apache-2.0), **expanded on 2026-12-09** with 85 further files of the owner's research code, internal tests and job scripts (sanitized). Its full original README is [`ULTRON_VERLX_README.md`](ULTRON_VERLX_README.md); provenance is in [`PROVENANCE.md`](PROVENANCE.md); what was added and what stays private, and why, is in [`ARTIFACT_CLASSIFICATION.md`](ARTIFACT_CLASSIFICATION.md).

## What is here
| Path | What it is |
|---|---|
| `verlx/` | The 27B QLoRA distillation stack:<br>- trainer (`verlx_harness`);<br>- bucketed KL with an exact `</think>` bucket, and D1 at λ = 0.75;<br>- D2-pilot `</think>` CE reweighting (`TrainConfig.close_weight`);<br>- layer-streamed FP8 teacher scoring;<br>- sandbox;<br>- evaluation and trace drivers (`tools/kd_drive.py`, `kd_traces.py`), data-split and lineage tools, the P2/P3 benchmark analysis code and SWE-bench Pro / throughput tools;<br>- Slurm job files (site settings removed);<br>- 506 unit tests. |
| `ultron_eval/` | Stage 1 evaluation harness and grader (LiveCodeBench port; container with no network and a seccomp deny-list) |
| `tests/` | 289 harness tests |
| `examples/termination_kd_demo/` | A toy, CPU-sized re-implementation of the method, with 11 tests |
| `tools/`, `configs/`, `data/manifests/`, `slurm/`, `env/` | Analysis tools, run configurations, dataset manifests (no hidden items), job files and pinned environments |
| [`TRAINING_27B.md`](TRAINING_27B.md) | **The training and teacher-scoring workflow:** open launchers `verlx/tools/kd_train_open.py` and `kd_teacher_open.py`, the frozen hyperparameters, job templates, and the check that they reproduce the released adapters' run identities |
| `docs/` | `MODELS.md` (adapters, revisions, training configuration), `REPRODUCE.md`, `RESULTS_AND_STATUS.md`, `RELEASE_CHECK.md` |
| `reports/` | Public intermediate report and public exploratory 27B report |

**Arms trained** on the 4-bit `Qwen/Qwen3.8-27B` student:
- S (3 seed pairs);
- D1 (2 seed pairs);
- D2-pilot (D1 loss with the `</think>` CE weight ×4/3; 295 updates).

Adapters: [`../models/HUGGINGFACE_LINKS.md`](../models/HUGGINGFACE_LINKS.md).

## Run the CPU tests (verified 2026-12-09 in this layout)
```bash
cd mubashir_27b
pip install torch transformers peft safetensors numpy
python -m unittest discover -s tests -t .                    # 289 tests, OK (12 skipped)
python -m unittest discover -s examples/termination_kd_demo  # 11 tests, OK
(cd verlx && python -m unittest discover -s tests)           # 506 tests, OK (1 skipped)
```

Run on macOS with:
- the stage 1 suite under Python 3.13.5, torch 2.12.0 and transformers 4.57.6;
- the `verlx` suite under transformers 5.17.0.

**Training and evaluation** need:
- 24 GB A30-class GPUs;
- the 173 GB teacher;
- the Hugging Face base model;
- a Slurm cluster.

See [`TRAINING_27B.md`](TRAINING_27B.md) and `docs/REPRODUCE.md`. No GPU training or evaluation was rerun for this submission.

## Not included (by design)
- **The registered study's restricted materials:**
  - K = 2 records and grades;
  - hidden evaluation items;
  - confidential protocol modules and the original study launchers that import them (the open launchers replace them for the training computation);
  - the registered D2 (withheld in code by `verlx/verlx_harness/kd/withhold.py`, because its release rule was never signed).
- **Optimizer checkpoints.**
- **Private run records and cluster account details.**
- **The internal test suite:** 1,261 tests on the private branches, of which the 806 above are the public subset (640 before the 2026-12-09 expansions).

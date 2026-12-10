# 27B training and teacher scoring: what is public and how to run it

This page covers the training and teacher-scoring workflow behind the released 27B adapters (S, D1 and the D2-pilot). It also states which parts of the original research launchers remain private, and why.

## The workflow, end to end

| Step | Public code | What it does |
|---|---|---|
| 1. Student traces | `verlx/tools/kd_traces.py`, `verlx/slurm/kd_traces_gen.sbatch`, `verlx/verlx_harness/kd/student_traces.py` | The 27B student solves public training-split problems. Only sandbox-verified correct solutions become training rows. |
| 2. Rows and sequences | `verlx/tools/kd_make_seqs.py`, `verlx/verlx_harness/kd/dataset.py`, `termination.py`, `data_manifest.py` | Builds the training rows and the token sequences the teacher scores. |
| 3. Teacher scoring | **`verlx/tools/kd_teacher_open.py`**, `verlx/slurm/kd_teacher_open.sbatch`; library `verlx_harness/kd/teacher.py`, `fp8.py`, `scorestore.py` | Streams the 173 GB FP8 teacher layer by layer on one A30 and stores its top-64 next-token probabilities, with an exact `</think>` entry. |
| 4. Training | **`verlx/tools/kd_train_open.py`**, `verlx/slurm/kd_train_open.sbatch`; library `verlx_harness/kd/trainer.py`, `losses.py`, `p2p.py`, `ckpt.py` | Trains a 4-bit QLoRA adapter on two A30s, with deterministic, step-exact resume. |
| 5. Settings | **`verlx/configs/research/research_hparams.json`** | The frozen study hyperparameters, byte-identical to the original (sha256 `e344ef19…bb0a`). |
| 6. Evaluation | `verlx/tools/kd_drive.py`, `kd_grade.py`, `verlx_harness/graders/`, `verlx/sandbox/`, `verlx_harness/p3stats.py` | Generation with the adapters, sandboxed grading and paired statistics. |

Bold items were added on 2026-12-09.

## Reproduce the released adapters' training settings

```bash
cd mubashir_27b/verlx
python tools/kd_train_open.py run-hash --arm S  --seed 0 --hparams configs/research/research_hparams.json
python tools/kd_train_open.py run-hash --arm D1 --seed 0 --hparams configs/research/research_hparams.json
python tools/kd_train_open.py run-hash --arm D1 --seed 0 --close-weight 4/3 --hparams configs/research/research_hparams.json
```

These print the training-configuration identity that the trainer writes into every checkpoint. All three equal the `run_sha256` in the released adapters' `KD_IDENTITY.json`:

| Adapter (Hugging Face, report revision) | `run_sha256` |
|---|---|
| [ULTRON-27B-S](https://huggingface.co/MOHDMUBASHIR/ULTRON-27B-S/blob/d3243120642ef618445bff7becd5c3bffc3bac55/pair-0/adapter-step000295/KD_IDENTITY.json) pair 0 | `cd23e68e31d425ffbf4ae67510b9e6f52ff70214e140c1fd0ad6358dd57c3400` |
| [ULTRON-27B-D1](https://huggingface.co/MOHDMUBASHIR/ULTRON-27B-D1/blob/fad7f10558a8958bd65e6f53d98d6a0ba1e1cb1a/pair-0/adapter-step000295/KD_IDENTITY.json) pair 0 | `9704f5d960f7bc4c8add69f736e2bebad89547f042f9b4187dee46dfacd75a92` |
| [ULTRON-27B-D2](https://huggingface.co/MOHDMUBASHIR/ULTRON-27B-D2/blob/f5e4cd27fc8edcea07ecabee2594eb500f6388d7/d2pilot-run-p81/D2PILOT/export/d2pilot-p81-pair0/adapter-step000295/KD_IDENTITY.json) D2-pilot | `dbd722d976235b2be371649d33c87db73435562589f5c2d08b1406d477d20569` |

`verlx/tests/test_kd_open_launchers.py` checks all three values. It also runs teacher scoring, then S training and D1 training with schema-5 diagnostics, end to end on CPU with a tiny model.

```bash
python -m unittest tests.test_kd_open_launchers -v
```

**What the identity covers.** The identity covers the arm, the loss weights (λ 0.75, τ 1.0, close weight), the learning-rate schedule, the step count (295), the seed, the micro-batch, the gradient clip, the chunking, the activation offload, the k-bit preparation and the two-GPU placement. It does not cover the training rows or the teacher scores. Those are bound separately, by the manifest digest.

## Run it on a GPU cluster

1. **Download the base models at the exact revisions.**
   - Student: `Qwen/Qwen3.8-27B` @ `1d4bf0f2ff6012fd82039f2fa52739d0dd7c60c0`.
   - Teacher: `Qwen/Qwen3.8-Flash-Next-FP8` @ `236dfdf285828023ca3bcd3f37366c58a3469b13`.
2. **Verify the teacher once:**
   `python tools/kd_teacher_open.py verify --root $TEACHER --student-root $STUDENT --full-hash --write-attestation`.
3. **Score the teacher:** `sbatch slurm/kd_teacher_open.sbatch` with `SEQS` and `STORE` set. The original job used one A30, 16 CPUs and 200 GB of host memory.
4. **Train:** `sbatch slurm/kd_train_open.sbatch` with:
   - `ARM=S` or `ARM=D1`, and `SEED=0`, `1` or `2`;
   - for the D2-pilot, `ARM=D1 CLOSE_WEIGHT=4/3`;
   - `STORE` set for D1 and the D2-pilot.

   Each run needs two A30s. A run stops at the wall-time deadline after a checkpoint; resubmit the same command to resume.
5. **Evaluate:** see `docs/RESULTS_AND_STATUS.md` and `ULTRON_VERLX_README.md`.

## What the open launchers leave out, and why

The original launchers are `tools/kd_train.py`, `tools/kd_teacher.py`, `tools/kd_research.py` and `verlx_harness/kd/research*.py`. On top of the same training computation, they enforce the registered K = 2 study's protocol before the model loads:
- calibration-rule digests and the λ choice;
- the pilot cadence and sentinel probes;
- signed experiment and research records;
- the teacher qualification (J-T1 v3) and fidelity re-check reports;
- the arms check and the signal manifest;
- leakage clearances and held-out isolation bound to the sealed pool;
- the per-job GPU authorization.

These gates bind a run to the registered study. They do not change any training update, loss value or teacher score. The run-identity match above is the check that the training configuration is unchanged.

The originals stay private for two reasons:
- They import protocol modules that encode digests of the sealed decision rules for an evaluation that has not been run (K = 2).
- Making those imports optional would change what the original code does. It would then be wrong to publish it as the original.

The open launchers are new files. Their unchanged parts are marked in their source: the student loader, the teacher-store checks, and the teacher verify and attestation code.

**Consequence.** A run with the open launchers reproduces the training computation. It does not show that a run satisfied the registered protocol; the study's own records do that, and they are private.

## Schema-5 diagnostics restored (2026-12-09)

The released adapters were trained with gradient-diagnostic schema 5. Their `KD_IDENTITY.json` records `diag_schema: 5`. This is a fail-closed numerical self-check of the per-term gradient split. It never changes an update.

The first public export had disabled it. It now ships:
- `verlx/verlx_harness/kd/diag_schema5.py` is byte-identical to the graded deploy. It uses only the standard library and holds no digest or evaluation data.
- The schema-5 code paths in `trainer.py` are restored. The public trainer now differs from the graded deploy (`kd/p78-b8-integ`, `52b167e`) in comments and one status string only.

## What remains private, and who can see it

| Item | Status | Why | How to get access |
|---|---|---|---|
| Original launchers `kd_train.py`, `kd_teacher*.py`, `kd_research.py`, `kd_pilot.py`, `kd_calpilot.py`, `kd_eval.py`; protocol modules `calibration*.py`, `calpilot.py`, `trainpilot.py`, `probes.py`, `analysis.py`, `qualv2.py`, `qualv3.py`, `c4check.py`, `a4release.py`, `research*.py`, `repilot_s5.py` | PRIVATE-ACCESSIBLE | Sealed rule digests of the registered study | Instructor, on request (see the top-level README). Public release once the owner formally closes the study |
| The 295 training rows per arm, teacher score stores, training logs | PRIVATE-ACCESSIBLE | Run records of the registered study; the clearance and isolation records reference the sealed pool's digests | Instructor, on request |
| Dev task items and per-task grade files | PRIVATE-ACCESSIBLE | Hidden tests; verdict-bearing records under the signed authorization log | Instructor, on request |
| Held-out pool, K = 2 records, signing log | RESTRICTED | Sealed evaluation and custody material | Not shared |

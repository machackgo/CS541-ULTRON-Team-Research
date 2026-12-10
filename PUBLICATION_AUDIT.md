# Publication audit (2026-12-09, updated after the open-launcher release)

Status of every research artifact.
- **PUBLIC:** anyone can open or download it without logging in. Checked anonymously on 2026-12-09.
- **PRIVATE-ACCESSIBLE:** private; the team lead shares it with the instructor on request (private team repository, or the private 27B academic package sent directly).
- **RESTRICTED:** not shared, even privately.
- **MISSING:** not available to the team.

Experiment-by-experiment detail: [`REPORT_ARTIFACT_MAP.md`](REPORT_ARTIFACT_MAP.md). Models: [`MODEL_RELEASES.md`](MODEL_RELEASES.md).

## Code
| Artifact | Owner | Status | Location | Note |
|---|---|---|---|---|
| 27B library: teacher streaming, FP8, score store, bucketed KL, trainer (with schema-5 diagnostics), checkpointing, sandbox, graders, harness, statistics, pilot and benchmark tools, 37 job scripts, 57 test modules | Faraz | PUBLIC | `mubashir_27b/` (217 Python files; 806 CPU tests pass) | Apache-2.0 |
| 27B training and teacher-scoring workflow: open launchers `kd_train_open.py`, `kd_teacher_open.py`, frozen hyperparameters, job templates | Faraz | PUBLIC | [`mubashir_27b/TRAINING_27B.md`](mubashir_27b/TRAINING_27B.md) | Reproduces the run identity of the released S, D1 and D2-pilot adapters. Leaves out the registered study's protocol gates |
| 27B protocol modules, original study launchers (`kd_train`, `kd_teacher*`, `kd_research`, `kd_pilot`, `kd_eval`, …), D2-pilot arm wrapper, 83+ internal test modules | Faraz | PRIVATE-ACCESSIBLE | Private 27B academic package; private research repository | They hold registered-rule digests. Publication possible after the registered study is formally closed ([`mubashir_27b/ARTIFACT_CLASSIFICATION.md`](mubashir_27b/ARTIFACT_CLASSIFICATION.md)) |
| 4B code (23 Python scripts) | Fahmy | PUBLIC (no licence; linked) | [Mina's repository](https://github.com/minakfahmy/verl-x-termination-distillation) | Copy into this repository awaits her licence and consent |
| 0.6B/1.7B code (`turing_term.py`, `turing_d2.py`, Part 1 notebook, re-grade tool) | Belnekar | PRIVATE-ACCESSIBLE | Private team repository | Publication awaits her consent and licence |
| Efficiency-pilot code (data preparation, licence screening, teacher generation, training, inference, comparison; 10 test modules) | Maheshwari | PUBLIC (no licence; linked) | [Sandhia's repository](https://github.com/Sandhia21/d1) | Copy into this repository awaits her licence and consent |

## Results and records
| Artifact | Owner | Status | Location |
|---|---|---|---|
| Final report | team | Submitted to the course | Co-authored, so it is published only with all four authors' agreement |
| Public 27B exploratory report and intermediate report | Faraz / team | PUBLIC | `mubashir_27b/reports/` |
| 27B training rows, teacher score stores, per-task grade files, training logs, calibration traces, job records | Faraz | PRIVATE-ACCESSIBLE | Private 27B academic package and the training cluster. Grade files are verdict-bearing records under the signed authorization log |
| 4B per-problem outputs, training rows, D2 audit | Fahmy | PUBLIC (no licence; linked) | `results/` in her repository |
| 4B summary metrics for revised D2, probe candidates, teacher-score tensors, training logs | Fahmy | PRIVATE-ACCESSIBLE | Her shared package (with the team lead). Publication awaits her permission |
| 0.6B/1.7B raw outputs | Belnekar | **MISSING** | Not provided to the team. Counts are as reported |
| Efficiency-pilot metrics and paired comparison | Maheshwari | PUBLIC (no licence; linked) | `evaluation/s_vs_d1/` in her repository |
| Efficiency-pilot correctness scores | Maheshwari | **MISSING (never measured)** | A stated limitation |
| Registered K = 2 evaluation | Faraz | **RESTRICTED / not completed** | No result exists |

## Models
| Artifact | Owner | Status | Location |
|---|---|---|---|
| 27B S, D1 and D2-pilot adapters (the report's revisions) | Faraz | PUBLIC | Hugging Face ([`MODEL_RELEASES.md`](MODEL_RELEASES.md) §1) |
| 27B pilot adapters and checkpoints; 41 intermediate adapters | Faraz | PUBLIC | Hugging Face |
| 27B intermediate optimizer checkpoints (79 GB, pickles) | Faraz | PUBLIC, gated (manual approval) | Hugging Face |
| K = 2 run records and adapters | Faraz | RESTRICTED | Private Hugging Face archive |
| Research run-record archive | Faraz | PRIVATE (owner) | Private Hugging Face archive. Contains environment files, so it is not publishable as a whole |
| 4B S, D1 and revised-D2 adapters (about 130 MB each) | Fahmy | PRIVATE (awaiting the author's permission) | Her shared package |
| 0.6B/1.7B adapters | Belnekar | MISSING | Not provided |
| Distilled Qwen2.5-Coder-1.5B | Maheshwari | Not released | Course cluster |

## Checks run on 2026-12-09
- **Secrets:** gitleaks found none in this repository. Key-pattern, personal-identifier and cluster-identifier scans: no findings, apart from a secret-scrubbing regex and generic folder names.
- **Restricted material:** none present. No held-out pool, K = 2 record, signing log, seed commitment, credential, checkpoint or weight file is in this repository.
- **Tests:** 806 CPU tests pass (Stage 1 289, toy demo 11, distillation library 506; 13 skipped).
- **Links:** every relative link resolves. The GitHub and Hugging Face URLs used here, including the report's cited model revisions, return HTTP 200 anonymously, except the gated checkpoints repository (401, by design).
- **Teammates' rights:** no teammate code or weights are redistributed here.

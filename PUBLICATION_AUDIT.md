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
| 27B library: teacher streaming, FP8, score store, bucketed KL, trainer (with schema-5 diagnostics), checkpointing, sandbox, graders, harness, statistics, pilot and benchmark tools, job scripts, 57 test modules | Faraz | PUBLIC | `mubashir_27b/` (218 Python files; 806 CPU tests pass) | Apache-2.0 |
| 27B training and teacher-scoring workflow: open launchers `kd_train_open.py`, `kd_teacher_open.py`, frozen hyperparameters, job templates | Faraz | PUBLIC | [`mubashir_27b/TRAINING_27B.md`](mubashir_27b/TRAINING_27B.md) | Reproduces the run identity of the released S, D1 and D2-pilot adapters. Leaves out the registered study's protocol gates |
| 27B protocol modules, original study launchers (`kd_train`, `kd_teacher*`, `kd_research`, `kd_pilot`, `kd_eval`, …), D2-pilot arm wrapper, 83+ internal test modules | Faraz | PRIVATE-ACCESSIBLE | Private 27B academic package; private research repository | They hold registered-rule digests. Publication possible after the registered study is formally closed ([`mubashir_27b/ARTIFACT_CLASSIFICATION.md`](mubashir_27b/ARTIFACT_CLASSIFICATION.md)) |
| 4B code (23 Python scripts) | Fahmy | PUBLIC (with permission; no licence) | [`mina_4b/`](mina_4b/) | Byte-identical to her repository @ `1921e0e` |
| 0.6B/1.7B code (`turing_term.py`, `turing_d2.py`, Part 1 script and notebook, re-grade tool, her README) | Belnekar | PUBLIC (with permission; no licence) | [`janhavi_0.6b_1.7b/`](janhavi_0.6b_1.7b/) | Byte-identical to her code package |
| Efficiency-pilot code (data preparation, licence screening, teacher generation, training, inference, comparison; 10 test modules) and run documentation | Maheshwari | PUBLIC (with permission; no licence) | [`sandhia_d1/`](sandhia_d1/) | Code byte-identical to her repository @ `2390332`; cluster username masked in 9 documents |

## Results and records
| Artifact | Owner | Status | Location |
|---|---|---|---|
| Final report | team | Submitted to the course | Co-authored, so it is published only with all four authors' agreement |
| Public 27B exploratory report and intermediate report | Faraz / team | PUBLIC | `mubashir_27b/reports/` |
| 27B training rows, teacher score stores, per-task grade files, training logs, calibration traces, job records | Faraz | PRIVATE-ACCESSIBLE | Private 27B academic package and the training cluster. Grade files are verdict-bearing records under the signed authorization log |
| 4B per-problem outputs, training rows, D2 audit | Fahmy | PUBLIC | [`mina_4b/results/`](mina_4b/results/) |
| 4B revised-D2 summary metrics, D2 selection and probe candidates, training logs, adapter configs and run manifests | Fahmy | PUBLIC | [`mina_4b/results/`](mina_4b/results/), from her shared packages (home path masked in the logs) |
| 4B teacher-score tensors (`*.pt`) | Fahmy | Not published | Pickle files |
| 0.6B/1.7B raw outputs | Belnekar | **MISSING** | Not provided to the team. Counts are as reported |
| Efficiency-pilot metrics and paired comparison | Maheshwari | PUBLIC | [`sandhia_d1/evaluation/s_vs_d1/`](sandhia_d1/evaluation/s_vs_d1/) |
| Efficiency-pilot training data and dataset-review records | Maheshwari | PUBLIC in her repository only | Built from third-party CodeSearchNet code under mixed licences, so not redistributed here |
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
| 4B S, D1 and revised-D2 adapters (126 MiB each, safetensors) | Fahmy | PUBLIC (with her permission; no licence) | [ULTRON-4B-Mina](https://huggingface.co/MOHDMUBASHIR/ULTRON-4B-Mina); hashes verified after anonymous download |
| 0.6B/1.7B adapters | Belnekar | MISSING | Never provided; searched the team repositories, her package, the team lead's Mac and e-mail, and Hugging Face |
| Distilled Qwen2.5-Coder-1.5B | Maheshwari | Not released | In her own cluster account; no permission for weights yet |

## Checks run on 2026-12-09
- **Secrets:** gitleaks found none in this repository. Key-pattern, personal-identifier and cluster-identifier scans: no findings, apart from a secret-scrubbing regex and generic folder names.
- **Restricted material:** none present. No held-out pool, K = 2 record, signing log, seed commitment, credential, checkpoint or weight file is in this repository.
- **Tests:** 806 CPU tests pass (Stage 1 289, toy demo 11, distillation library 506; 13 skipped).
- **Links:** every relative link resolves. The GitHub and Hugging Face URLs used here, including the report's cited model revisions, return HTTP 200 anonymously, except the gated checkpoints repository (401, by design).
- **Teammates' rights:** teammates' code is published with their permission, as reported by the team lead. Mina's adapter weights are published with her permission. No other teammate weights are available or authorized.

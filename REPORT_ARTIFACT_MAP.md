# Final report ↔ artifact map

This map lists, for each experiment and result in the final report *When Should a Reasoning Model Stop?* (CS/DS 541, Fall 2026), the supporting code, data, results and models, and who can access them.

**Access levels**
- **PUBLIC:** open to anyone, in this repository, an author's public repository or Hugging Face.
- **PRIVATE-ACCESSIBLE:** in the instructor's private Canvas submission. The private team repository is available on request (see [Instructor access](#instructor-access)).
- **RESTRICTED:** sealed or custody material. Not shared, even privately.
- **MISSING:** not available to the team.

Paths starting with `mubashir_27b/` are in this repository. "Mina's repo" is [minakfahmy/verl-x-termination-distillation](https://github.com/minakfahmy/verl-x-termination-distillation), branch `4b-termination-distillation_Mina_Fahmy`. "Sandhia's repo" is [Sandhia21/d1](https://github.com/Sandhia21/d1). Both are public but have no licence, so they are linked, not copied. "Janhavi's package" is her course code package, in the private team repository and the Canvas ZIP.

## 27B track (Mohammed Mubashir Uddin Faraz)
| Report item | Code | Configuration and data | Result source | Model | Access |
|---|---|---|---|---|---|
| Inference-policy diagnostic: pass@1 0.19 / 0.41 / 0.72 / 0.78 on 20 dev problems (§1, App. B) | Harness `mubashir_27b/verlx/verlx_harness/` (`p1score.py`, `devcheck.py`); job `verlx/slurm/p1_pilot.sbatch` | Dev items with hidden tests: private | Intermediate report `mubashir_27b/reports/CS541_Intermediate_Report_Team_ULTRON_public.pdf` | untrained base | Code, report: PUBLIC. Dev items, job records: PRIVATE-ACCESSIBLE |
| Teacher scoring of the 173 GB FP8 teacher on one A30 (layer streaming; App. H) | `verlx_harness/kd/teacher.py`, `fp8.py`, `scorestore.py`, `signals.py`; tests in `verlx/tests/` | Teacher `Qwen/Qwen3.8-Flash-Next-FP8` @ `236dfdf2` (download from Qwen) | Engineering facts in App. D/H; `mubashir_27b/ULTRON_VERLX_README.md` | – | Library and tests: PUBLIC. GPU launcher (`kd_teacher*.py`) and the teacher-qualification gates: PRIVATE-ACCESSIBLE |
| Bucketed KL with an exact `</think>` bucket; D1 loss, Eq. (1) | `verlx_harness/kd/losses.py`; toy demo `mubashir_27b/examples/termination_kd_demo/` (11 tests) | – | – | – | PUBLIC |
| Deterministic two-GPU QLoRA training and resume (5,648/5,648 equal state entries; 18.80 GiB peak) | `verlx_harness/kd/trainer.py`, `ckpt.py`, `p2p.py`; tests | `mubashir_27b/configs/`, `verlx/slurm/kd_pins.json` | App. D | – | Library: PUBLIC. GPU entry point `tools/kd_train.py`: PRIVATE-ACCESSIBLE (see below) |
| Choice of λ = 0.75 (median R 2.33 / 0.78), gradient cosine −0.735, 24-update pilot (App. D) | Calibration and pilot modules | 24 calibration rows, 12 dev rows | App. D; exploratory report | pilot adapters: [ULTRON-Pilot-Models](https://huggingface.co/MOHDMUBASHIR/ULTRON-Pilot-Models) | Numbers: PUBLIC (report). Calibration code: PRIVATE-ACCESSIBLE (it holds registered rule digests) |
| Teacher stop probability on 44 calibration traces; registered D2 infeasible (§5, App. E) | Calibration and probe modules | 44 traces outside the D2 test pool | App. E; exploratory report | – | Numbers: PUBLIC. Code and traces: PRIVATE-ACCESSIBLE |
| S / D1 / D2-pilot training: 295 verified rows, 1 epoch | Trainer (public); D2-pilot arm wrapper (private) | Student `Qwen/Qwen3.8-27B` @ `1d4bf0f2`; 295 verified student rows (private) | `MANIFEST.tsv` on each model repository | [S](https://huggingface.co/MOHDMUBASHIR/ULTRON-27B-S) @`d3243120`, [D1](https://huggingface.co/MOHDMUBASHIR/ULTRON-27B-D1) @`fad7f105`, [D2-pilot](https://huggingface.co/MOHDMUBASHIR/ULTRON-27B-D2) @`f5e4cd27` | **Adapters: PUBLIC.** Training rows and launchers: PRIVATE-ACCESSIBLE |
| D2-pilot training curve (Figure 2) | – | – | Values in App. D; exploratory report | D2 repository (`ckpt-step000295.pt`) | Numbers: PUBLIC. Training logs: PRIVATE-ACCESSIBLE |
| S / D1 / D2-pilot comparison on 10 tasks (Table 3, Figure 1, App. C) | Grader `verlx_harness/graders/` (LiveCodeBench port, MIT), sandbox `mubashir_27b/verlx/sandbox/`, `tools/kd_grade.py`, statistics `p3stats.py` | 10 CodeContests training-split dev tasks outside the held-out pool (task items private) | `mubashir_27b/reports/ULTRON_Exploratory_Report_public.pdf`; `mubashir_27b/docs/RESULTS_AND_STATUS.md` | the three adapters above | Results: PUBLIC. Per-task grade files: PRIVATE-ACCESSIBLE (verdict-bearing records under the signed authorization log) |
| Required disclosures (App. A) | – | – | Exploratory report, section "Required disclosures" | – | PUBLIC. The signing log itself: RESTRICTED |
| Registered K = 2 confirmatory evaluation | – | Sealed held-out pool | **Not completed. No result exists** | K = 2 archive | RESTRICTED |

**Why the 27B GPU launchers are not public.** They call protocol modules (calibration, qualification and release rules) that hold digests of the registered study's sealed decision rules. Making those imports optional would change what the code does. They can be published once the owner formally closes the registered study. Details: [`mubashir_27b/ARTIFACT_CLASSIFICATION.md`](mubashir_27b/ARTIFACT_CLASSIFICATION.md).

## 4B track (Mina Fahmy)
| Report item | Code (Mina's repo) | Data | Result source | Model | Access |
|---|---|---|---|---|---|
| T0 / S / D1 counts (Table 3) and paired statistics (App. C) | `generate_s_rollouts.py`, `train_s.py`, `score_d1_teacher.py`, `prepare_d1.py`, `train_d1.py`, `evaluate_s.py`, `evaluate_d1.py`, `compare_final.py` | `results/final_tasks.json` (50 MBPP sanitized test tasks), `results/s_train_rows.jsonl` (66 verified rows) | `results/T0_S_D1_metrics.json`, `results/s_evaluation.jsonl`, `results/d1_evaluation_complete.jsonl` | S and D1 adapters: author's copy, not published | Code and results: PUBLIC (author's repo, no licence). Adapters: awaiting the author's permission |
| Revised D2 (Table 1, Table 3, App. F) | `inspect_d2_stops.py`, `probe_d2.py`, `score_d2_teacher.py`, `train_d2.py`, `evaluate_d2.py` | `results/d2_train_rows.jsonl`, `results/d2_revised_protocol.json`, `results/d2_stop_audit.json` | `results/d2_revised_evaluation.jsonl`; `D2_revised_metrics.json` in her shared package | Revised-D2 adapter: author's copy, not published | Code and results: PUBLIC. Metrics file, probe candidates, teacher scores and adapters: in the author's package; publication awaits her permission |
| 8B teacher's stop probability at 4B candidates (App. E) | `inspect_d2_stops.py` | as above | `results/d2_stop_audit.json` | – | PUBLIC |
| Independent re-grades (App. I) | Janhavi's `tools/regrade_saved_answers.py`; team re-grades | saved outputs | App. I | – | Re-grade tool: PRIVATE-ACCESSIBLE |

Documentation: [`mina_4b/`](mina_4b/).

## 0.6B and 1.7B tracks (Janhavi Gajanan Belnekar)
| Report item | Code (Janhavi's package) | Data | Result source | Model | Access |
|---|---|---|---|---|---|
| T0 / S / D1 / verification-only D2 counts (Table 3) and bootstrap intervals (App. C) | `part2_termination/turing_term.py`, `turing_d2.py`, `run_term.sbatch`, `run_d2.sbatch` | `data/final_tasks.json` (same 50 tasks; sha256 equal to Mina's file) | Author's README and report (**as reported**) | adapters not provided | Code: PRIVATE-ACCESSIBLE. Raw outputs and adapters: MISSING |
| 8B teacher's stop probability at 0.6B/1.7B (App. E) | `turing_term.py` | – | as reported | – | PRIVATE-ACCESSIBLE |
| Qwen2.5-Coder baseline (App. H: 200/200 natural stops, pass@1 0.58) | `part1_qwen25_coder/turing_kd.py`, `ultron_kd_colab.ipynb` | MBPP | as reported | – | PRIVATE-ACCESSIBLE |

Documentation: [`janhavi_0.6b_1.7b/`](janhavi_0.6b_1.7b/). Public release of her code awaits her permission and licence choice.

## Efficiency pilot (Sandhia Maheshwari)
| Report item | Code (Sandhia's repo) | Data | Result source | Model | Access |
|---|---|---|---|---|---|
| Generation time 4.256 → 1.915 s, tokens 195.70 → 81.85, cap hits 8/20 → 0/20, audit-valid Python 2/20 → 18/20 (§5, App. G) | `baseline/evaluate_baseline.py`, `distillation/prepare_data.py`, `teacher_generate.sbatch`, `train.py`, `infer_distilled.sbatch`, `compare_smoke.py`; 10 test modules in `distillation/tests/` | `distillation/manifests/full-200-40/` (200 train / 40 validation), licence screening `audit_licenses.py`, task manifest `baseline/manifests/` | `evaluation/s_vs_d1/metrics.json`, `comparison.csv`, `report.md` | distilled Qwen2.5-Coder-1.5B: on the course cluster, not released | Code and results: PUBLIC (author's repo, no licence). Model: not released |
| Correctness (MBPP/MBPP+ via EvalPlus) | `score_pilot_apptainer.py`, `score_pilot_isolated.sh` | – | **Not measured** | – | Scoring was prepared but never run. This is a stated limitation, not a missing file |

Documentation: [`sandhia_d1/`](sandhia_d1/).

## Instructor access
1. **Public:** this repository, the authors' public repositories, the Hugging Face adapters in [`MODEL_RELEASES.md`](MODEL_RELEASES.md), and the two public 27B reports in `mubashir_27b/reports/`.
2. **Private submission (Canvas ZIP):**
   - the final report;
   - the complete team implementation, with all four tracks' code including Janhavi's package;
   - the 27B private academic code: protocol modules, GPU launchers, internal tests, dev fixtures and run records, with restricted items removed.
3. **GitHub:** read access to the private team repository `machackgo/CS541-ULTRON-Final-Project-Private`, granted by the team lead on request (it needs the instructor's GitHub username).
4. **Restricted:** the held-out pool, K = 2 records and the signing log are not shared. The registered K = 2 evaluation produced no result.

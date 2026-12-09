# Experiment catalogue

Every experiment in the final report, with its status, so completed, withdrawn, unfinished and planned work cannot be confused. Code, data and result files for each are in [`REPORT_ARTIFACT_MAP.md`](../REPORT_ARTIFACT_MAP.md). Hyperparameters are in report Appendix B and [`METHODS.md`](METHODS.md).

| # | Experiment | Track (owner) | Setting | Status |
|---|---|---|---|---|
| E1 | Inference-policy diagnostic | 27B (Faraz) | Untrained Qwen3.8-27B; 20 dev problems × 5 samples; four reasoning/answer budget policies | Completed (development numbers) |
| E2 | Teacher-scoring feasibility and qualification | 27B (Faraz) | 173 GB FP8 teacher streamed one layer at a time on one A30; numerical qualification v1–v3 | Completed. Versions 1 and 2 failed their frozen criteria; version 3 passed |
| E3 | λ calibration and 24-update pilot | 27B (Faraz) | λ ∈ {0.5, 0.75, 0.9}, rule on the gradient-norm ratio R; 24 updates for S and D1 | Completed. λ = 0.75 is a disclosed deviation from the registered 0.5 |
| E4 | Teacher stop probability at candidate stops | 27B (Faraz); 4B (Fahmy); 0.6B/1.7B (Belnekar) | 44 calibration traces (27B); 66 traces (4B) | Completed. The registered D2 floor (10⁻³) was infeasible |
| E5 | Registered D2 (arm A4) | 27B | Teacher-floor stop rule | **Withdrawn before training.** No trace was eligible |
| E6 | S vs. D1 vs. D2-pilot | 27B (Faraz) | 295 verified rows, one epoch, two A30s, deterministic; 10 CodeContests dev tasks, B = 10,240, A = 4,096, temperature 0.6, one sample, seed pair 0 | Completed. **Exploratory**: no T0, n = 10, no significant difference |
| E7 | T0 / S / D1 / revised D2 | 4B (Fahmy) | Qwen3-4B-Thinking-2507, Qwen3-8B teacher, 66 rows, 50 MBPP tasks, B = A = 512, greedy | Completed. Revised D2 is exploratory |
| E8 | T0 / S / D1 / verification-only D2 | 1.7B and 0.6B (Belnekar) | Qwen3-1.7B / 0.6B, Qwen3-8B teacher, 385 / 257 rows, the same 50 MBPP tasks | Completed. Counts as reported by the author |
| E9 | Non-thinking coder baseline | Belnekar | Qwen2.5-Coder-1.5B student, 7B teacher | Completed. 200/200 natural stops, so this model does not have the stopping problem |
| E10 | Distillation efficiency pilot | Maheshwari | Qwen2.5-Coder-1.5B student, 7B teacher; 200/40 distillation data; 20 paired MBPP-family tasks, ≤ 256 new tokens | Completed for cost and usability. **Correctness was not measured** |
| E11 | Registered K = 2 confirmatory evaluation | 27B | Sealed held-out pool | **Not completed. No result** |
| – | RL (GRPO/RLVR, RLAIF), adaptive routing, agentic inference | – | – | **Planned future work only. Not run as experiments** |

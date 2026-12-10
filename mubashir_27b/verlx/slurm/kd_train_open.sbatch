#!/bin/bash
# Template: one training run of tools/kd_train_open.py on two A30 GPUs (the released adapters' placement, split2h).
# Fill in the #SBATCH account/partition for your cluster and the paths below. Nothing here is site-specific.
#   ARM=S|D1   SEED=0|1|2   CLOSE_WEIGHT=4/3 (D2-pilot only)   STORE=... (D1 and D2-pilot)
# Inputs: EXAMPLES (training rows, kd/dataset format), MANIFEST (arm manifest with examples_sha256).
# The study trained 295 updates per arm in multi-window runs; --deadline-unix makes a window checkpoint and stop,
# and re-running the same command resumes step-exactly from the last verified checkpoint.
#SBATCH --job-name=kd-train-open
#SBATCH --gres=gpu:2
#SBATCH --cpus-per-task=8
#SBATCH --mem=128G
#SBATCH --time=12:00:00
set -euo pipefail
: "${VERLX_CODE:?path to mubashir_27b/verlx}" "${STUDENT:?local Qwen/Qwen3.8-27B at revision 1d4bf0f2}"
: "${EXAMPLES:?}" "${MANIFEST:?}" "${OUT:?run directory}" "${ARM:?S or D1}"
export CUBLAS_WORKSPACE_CONFIG=:4096:8 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True HF_HUB_OFFLINE=1
export KD_COMMIT=$(git -C "$VERLX_CODE" rev-parse HEAD 2>/dev/null || echo unknown)
EXTRA=()
[ -n "${SEED:-}" ] && EXTRA+=(--seed "$SEED")
[ -n "${CLOSE_WEIGHT:-}" ] && EXTRA+=(--close-weight "$CLOSE_WEIGHT")
[ -n "${STORE:-}" ] && EXTRA+=(--store "$STORE")
DEADLINE=$(( $(date +%s) + 11*3600 + 30*60 ))
python -B "$VERLX_CODE/tools/kd_train_open.py" train --arm "$ARM" --student "$STUDENT" \
  --examples "$EXAMPLES" --manifest "$MANIFEST" --hparams "$VERLX_CODE/configs/research/research_hparams.json" \
  --grad-diagnostics full --diag-every 10 --diag-schema 5 --deadline-unix "$DEADLINE" --out "$OUT" "${EXTRA[@]}"

#!/bin/bash
# Template: teacher scoring with tools/kd_teacher_open.py on one A30 (layer-streamed FP8 teacher).
# Fill in the #SBATCH account/partition for your cluster and the paths below. Nothing here is site-specific.
# First, once after the download:  kd_teacher_open.py verify --root $TEACHER --student-root $STUDENT --full-hash --write-attestation
#SBATCH --job-name=kd-teacher-open
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=200G
#SBATCH --time=04:00:00
set -euo pipefail
: "${VERLX_CODE:?path to mubashir_27b/verlx}" "${TEACHER:?local Qwen/Qwen3.8-Flash-Next-FP8 at revision 236dfdf2}"
: "${STUDENT:?local Qwen/Qwen3.8-27B (tokenizer identity check)}" "${SEQS:?seqs JSONL}" "${STORE:?store directory}"
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True HF_HUB_OFFLINE=1
python -B "$VERLX_CODE/tools/kd_teacher_open.py" score --root "$TEACHER" --student-root "$STUDENT" \
  --seqs "$SEQS" --store "$STORE" --device cuda --k 64

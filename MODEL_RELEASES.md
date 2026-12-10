# Model releases

**Hugging Face collection:** https://huggingface.co/collections/MOHDMUBASHIR/ultron-verl-x-termination-aware-distillation

**Licence:** Apache-2.0 for the student-derived parts. Adapters trained with the teacher are also derivative works of `Qwen3.8-Flash-Next-FP8`, so they carry its Qwen community-licence notice (`NOTICE-teacher-LICENSE.txt` in each repository).

Every released model is a **LoRA adapter** for the 4-bit NF4 student [`Qwen/Qwen3.8-27B`](https://huggingface.co/Qwen/Qwen3.8-27B) at revision `1d4bf0f2ff6012fd82039f2fa52739d0dd7c60c0`. The base model and the teacher (`Qwen/Qwen3.8-Flash-Next-FP8` @ `236dfdf2`) are **not** re-uploaded. Load the base model from Qwen, then apply an adapter.

Status checked on 2026-12-09 from a session with no Hugging Face login. "Anonymous download" means an `adapter_model.safetensors` file returned HTTP 200 without a token.

## 1. Adapters used in the final report
The report (Section 5, Table 3; Appendix K) uses **seed pair 0, step 295** of each arm. The revisions below are the ones the report cites.

| Arm | Repository | Revision cited in the report | Files | Anonymous download |
|---|---|---|---|---|
| **S**: verified self-training | [ULTRON-27B-S](https://huggingface.co/MOHDMUBASHIR/ULTRON-27B-S) | `d3243120642ef618445bff7becd5c3bffc3bac55` (current) | `pair-0/`, `pair-1/`, `pair-2/` `adapter-step000295/`: 467 MB adapter each | yes |
| **D1**: teacher distillation, 0.75 CE + 0.25 bucketed KL | [ULTRON-27B-D1](https://huggingface.co/MOHDMUBASHIR/ULTRON-27B-D1) | `fad7f10558a8958bd65e6f53d98d6a0ba1e1cb1a` (current) | `pair-0/`, `pair-1/` `adapter-step000295/` (pair 2 did not finish and is not released) | yes |
| **D2-pilot**: D1 with `</think>` CE weight × 4/3 | [ULTRON-27B-D2](https://huggingface.co/MOHDMUBASHIR/ULTRON-27B-D2) | `f5e4cd27fc8edcea07ecabee2594eb500f6388d7` (later revisions change only the model card; current `892a56f3`) | `d2pilot-run-p81/D2PILOT/export/d2pilot-p81-pair0/adapter-step000295/` (adapter); `…/train-D1/ckpt-step000295.pt` (resumable checkpoint, pickle) | yes |

Direct file links (pair 0, as in the report):
- S: https://huggingface.co/MOHDMUBASHIR/ULTRON-27B-S/resolve/d3243120642ef618445bff7becd5c3bffc3bac55/pair-0/adapter-step000295/adapter_model.safetensors
- D1: https://huggingface.co/MOHDMUBASHIR/ULTRON-27B-D1/resolve/fad7f10558a8958bd65e6f53d98d6a0ba1e1cb1a/pair-0/adapter-step000295/adapter_model.safetensors
- D2-pilot: https://huggingface.co/MOHDMUBASHIR/ULTRON-27B-D2/resolve/f5e4cd27fc8edcea07ecabee2594eb500f6388d7/d2pilot-run-p81/D2PILOT/export/d2pilot-p81-pair0/adapter-step000295/adapter_model.safetensors

## 2. Further 27B artifacts
| Repository | Contents | Size | Access |
|---|---|---|---|
| [ULTRON-Pilot-Models](https://huggingface.co/MOHDMUBASHIR/ULTRON-Pilot-Models) | Final adapters and 11 resumable checkpoints (`.pt`) of the pilot and engineering runs (C1 training pilot, re-pilot, H4 arms), under their original folder names. The model card calls them engineering evidence, not study results | 18.7 GB | Public; anonymous download works |
| [ULTRON-27B-Intermediate-Adapters](https://huggingface.co/MOHDMUBASHIR/ULTRON-27B-Intermediate-Adapters) | 41 intermediate-step adapters (safetensors only) | 19.2 GB | Public; anonymous download works |
| [ULTRON-Intermediate-Checkpoints](https://huggingface.co/MOHDMUBASHIR/ULTRON-Intermediate-Checkpoints) | The same steps with 43 optimizer checkpoints (`.pt`, pickles) | 79.4 GB | **Gated** (manual approval): log in and request access. Gated because pickles can run code when loaded. Use Intermediate-Adapters for weights |

None of these pilot or intermediate artifacts was evaluated as a result in the report.

## 3. Download and load
```bash
pip install -U "huggingface_hub>=0.30" transformers peft bitsandbytes accelerate
# The report's S adapter (pair 0) at the cited revision
hf download MOHDMUBASHIR/ULTRON-27B-S --revision d3243120642ef618445bff7becd5c3bffc3bac55 \
   --include "pair-0/*" --local-dir ULTRON-27B-S
```
The model cards give the exact loading code: NF4 double quantisation, BF16 compute, then `PeftModel.from_pretrained`. [`mubashir_27b/docs/MODELS.md`](mubashir_27b/docs/MODELS.md) has it too. Running the 27B student needs a GPU with about 24 GB of memory.

## 4. Not public, and why
| Repository | Contents | Status | Reason |
|---|---|---|---|
| `ultron-k2-archive-private` (dataset) | Records and adapters of the registered K = 2 run | **Restricted** | Custody material of the registered confirmatory evaluation, which was not completed. It is not released, even privately |
| `ultron-archive-research` (dataset) | Research run records, configurations and environment files | Private | Contains environment files and cluster records, so it cannot be published as a whole. Course-relevant records are in the instructor's private submission |
| `ultron-archive-owner-only` (dataset) | Owner records and encrypted backups | Private | Owner-only |
| `ultron-archive-models` | empty | Private | unused |

## 5. Teammates' models
| Track | Author | Status |
|---|---|---|
| 4B S, D1 and revised-D2 adapters (LoRA r 16 on `Qwen/Qwen3-4B-Thinking-2507`) | Mina Fahmy | **Not published yet. Ready to upload.** The three `adapter_model.safetensors` files (126 MiB each; sha256 prefixes S `8ff4a54c`, D1 `5a945b91`, revised D2 `6b6b5363`) are safetensors, with valid PEFT configs for `Qwen/Qwen3-4B-Thinking-2507`. The permission she gave covers project code, so the weights are uploaded only after she confirms that model weights are included. Configs and run manifests: [`mina_4b/results/`](mina_4b/results/) |
| 0.6B and 1.7B adapters | Janhavi Gajanan Belnekar | Not available to the team. Her counts are as reported |
| Distilled Qwen2.5-Coder-1.5B (efficiency pilot) | Sandhia Maheshwari | On the course cluster; not released |

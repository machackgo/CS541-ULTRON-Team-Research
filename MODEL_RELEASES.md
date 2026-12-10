# Model releases

**Team models at a glance:** 27B (Mubashir): sections 1–4. 4B (Mina): [ULTRON-4B-Mina](https://huggingface.co/MOHDMUBASHIR/ULTRON-4B-Mina), section 5. 0.6B/1.7B (Janhavi): not available. 1.5B (Sandhia): not published. See section 5.

**Hugging Face collection:** https://huggingface.co/collections/MOHDMUBASHIR/ultron-verl-x-termination-aware-distillation

**Licence (27B releases, sections 1–4):** Apache-2.0 for the student-derived parts. Adapters trained with the teacher are also derivative works of `Qwen3.8-Flash-Next-FP8`, so they carry its Qwen community-licence notice (`NOTICE-teacher-LICENSE.txt` in each repository).

Sections 1–4: every 27B release is a **LoRA adapter** for the 4-bit NF4 student [`Qwen/Qwen3.8-27B`](https://huggingface.co/Qwen/Qwen3.8-27B) at revision `1d4bf0f2ff6012fd82039f2fa52739d0dd7c60c0`. The base model and the teacher (`Qwen/Qwen3.8-Flash-Next-FP8` @ `236dfdf2`) are **not** re-uploaded. Load the base model from Qwen, then apply an adapter.

Status checked on 2026-12-09 from a session with no Hugging Face login. "Anonymous download" means an `adapter_model.safetensors` file returned HTTP 200 without a token.

## 1. Adapters used in the final report
The report (Section 5, Table 3; Appendix K) uses **seed pair 0, step 295** of each arm. The revisions below are the ones the report cites.

| Arm | Repository | Revision cited in the report | Files | Anonymous download |
|---|---|---|---|---|
| **S**: verified self-training | [ULTRON-27B-S](https://huggingface.co/MOHDMUBASHIR/ULTRON-27B-S) | `d3243120642ef618445bff7becd5c3bffc3bac55` | `pair-0/`, `pair-1/`, `pair-2/` `adapter-step000295/`: 467 MB adapter each | yes |
| **D1**: teacher distillation, 0.75 CE + 0.25 bucketed KL | [ULTRON-27B-D1](https://huggingface.co/MOHDMUBASHIR/ULTRON-27B-D1) | `fad7f10558a8958bd65e6f53d98d6a0ba1e1cb1a` | `pair-0/`, `pair-1/` `adapter-step000295/` (pair 2 did not finish and is not released) | yes |
| **D2-pilot**: D1 with `</think>` CE weight × 4/3 | [ULTRON-27B-D2](https://huggingface.co/MOHDMUBASHIR/ULTRON-27B-D2) | `f5e4cd27fc8edcea07ecabee2594eb500f6388d7` (later revisions change only the model card) | `d2pilot-run-p81/D2PILOT/export/d2pilot-p81-pair0/adapter-step000295/` (adapter); `…/train-D1/ckpt-step000295.pt` (resumable checkpoint, pickle) | yes |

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
| 4B S, D1 and revised-D2 adapters (LoRA r 16, all linear layers, on `Qwen/Qwen3-4B-Thinking-2507` @ `768f209d`) | Mina Fahmy | **Public:** [MOHDMUBASHIR/ULTRON-4B-Mina](https://huggingface.co/MOHDMUBASHIR/ULTRON-4B-Mina), commit `9e5e01a7`, uploaded with her permission. She keeps copyright, since no licence was chosen |
| 0.6B and 1.7B adapters | Janhavi Gajanan Belnekar | **Not available.** Never provided to the team. Not in her code package, the team repositories, the team lead's Mac or e-mail, or on Hugging Face. On the cluster they would be in her own account, which only she can access |
| Distilled Qwen2.5-Coder-1.5B (efficiency pilot) | Sandhia Maheshwari | **Not published.** In her own cluster account. Permission for model weights has not been given |

### ULTRON-4B-Mina: files and hashes
Direct downloads at commit `9e5e01a79faba153021cdf8df0c3e664b686e4a9`, no account needed:

| Folder | Experiment | Training job | `adapter_model.safetensors` sha256 |
|---|---|---|---|
| [`S/`](https://huggingface.co/MOHDMUBASHIR/ULTRON-4B-Mina/resolve/9e5e01a79faba153021cdf8df0c3e664b686e4a9/S/adapter_model.safetensors) | Verified self-training | 2593999 | `8ff4a54c937246668f0c7f6ffea3e52df35d9581d6632677dd012e86e35d311e` |
| [`D1/`](https://huggingface.co/MOHDMUBASHIR/ULTRON-4B-Mina/resolve/9e5e01a79faba153021cdf8df0c3e664b686e4a9/D1/adapter_model.safetensors) | Teacher distillation | 2594362 | `5a945b912a5288b3cb233ed5d69fb4c9b9711c657445a462b84efae923eb8629` |
| [`D2-revised/`](https://huggingface.co/MOHDMUBASHIR/ULTRON-4B-Mina/resolve/9e5e01a79faba153021cdf8df0c3e664b686e4a9/D2-revised/adapter_model.safetensors) | Revised D2 (exploratory) | 2595255 | `6b6b53630afc4b698b79d7b6be18223cefe2b99b79831ece4318eb988292ccf8` |

**Contents of each folder:**
- 504 float32 LoRA tensors (33.0 M parameters, 132,187,888 bytes);
- `adapter_config.json`;
- `run_manifest.json`;
- the tokenizer files saved with the adapter.

**Checks on 2026-12-09:**
- **Source and files:** all 18 files, downloaded without an account, match the author's originals by sha256 (`MANIFEST.tsv` in the repository).
- **Records:** the training logs record each save, and the training-data hashes match `mina_4b/results/`.
- **Architecture:** PEFT's loader accepts every tensor on the base architecture, with no unexpected or missing keys. All 252 `lora_B` matrices per adapter are non-zero, so the adapters are trained.

**Not done:** a text-generation test with the downloaded 8 GB base model. There was not enough disk space on the team lead's machine.

Load:
```python
from peft import PeftModel
from transformers import AutoModelForCausalLM
base = AutoModelForCausalLM.from_pretrained("Qwen/Qwen3-4B-Thinking-2507", revision="768f209d9ea81521153ed38c47d515654e938aea")
model = PeftModel.from_pretrained(base, "MOHDMUBASHIR/ULTRON-4B-Mina", subfolder="D1")
```

# Provenance: `mina_4b/`

| | |
|---|---|
| Author | Mina Fahmy (GitHub `minakfahmy`) |
| Source 1 | https://github.com/minakfahmy/verl-x-termination-distillation, branch `4b-termination-distillation_Mina_Fahmy`, commit `1921e0ebeb0f31174ec0149967a9358e082b1bdb` |
| Source 2 | Her shared packages `Mina_4B_S_D1_package` and `Mina_4B_D2_revised_package`, given to the team lead |
| Permission | **Publication permission.** The author gave the team lead permission to publish this project code in this repository (reported by the team lead, 2026-12-09). No licence has been chosen, so the author keeps copyright. The repository's Apache-2.0 licence does **not** apply to this directory. |
| Imported | 2026-12-09 |

## Source 1: her repository (33 files, byte-identical)
`git archive` of the whole branch: 23 Python scripts, `.gitignore` and 9 files in `results/`. Every file is byte-identical to her commit. Her `.gitignore` lists `results/`, but her branch tracks those files, so they were added here explicitly.

## Source 2: her shared packages (17 files added)
The packages' scripts and result files that are also in her repository are byte-identical to it. These package-only files were added under `results/`:

| File | Content | Change |
|---|---|---|
| `D2_revised_metrics.json` | Revised-D2 summary counts (cited in the report) | none |
| `d2_selection.json`, `d2_probe_candidates.jsonl` | D2 stop selection and the forced-answer probe candidates | none |
| `S_adapter_2593999/`, `D1_adapter_2594362/`, `D2_revised_adapter_2595255/`: `adapter_config.json`, `run_manifest.json`, `README.md` | Adapter configuration and run manifests (**no weights**) | none |
| `d1_teacher_scores/manifest.json`, `d2_teacher_scores/manifest.json` | Manifests of the teacher-score tensors | none |
| `s_training.log`, `d1_training.log`, `d2_training.log` | Training logs | her home directory was replaced with `/home/<user>`; nothing else changed |

## Not included
| Item | Why |
|---|---|
| The three adapters' weights (`adapter_model.safetensors`, 126 MiB each; sha256 prefixes S `8ff4a54c`, D1 `5a945b91`, D2 `6b6b5363`) | Too large for git. Published on Hugging Face instead, with her permission: [ULTRON-4B-Mina](https://huggingface.co/MOHDMUBASHIR/ULTRON-4B-Mina), commit `9e5e01a7`, byte-identical to her package |
| Teacher-score tensors (`*.pt`) | Pickle files, which can execute code when loaded |
| Tokenizer and chat-template copies in the adapter folders | Unchanged copies of the public base model's files |

## Checks
No credentials or tokens. Personal paths only in the three logs, masked as above. Her repository history was not merged; her commits remain in her repository.

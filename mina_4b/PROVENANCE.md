# Provenance: `mina_4b/`

| | |
|---|---|
| Author | Mina Fahmy (GitHub `minakfahmy`) |
| Source | https://github.com/minakfahmy/verl-x-termination-distillation, branch `4b-termination-distillation_Mina_Fahmy` |
| Commit | `1921e0ebeb0f31174ec0149967a9358e082b1bdb` (2026-12-09). The `main` branch holds only `.gitignore`. |
| Method | `git archive` of the whole branch at that commit. All 33 files are byte-identical and none were excluded. `README.md` and this file were added for the submission. |
| Licence | None declared upstream. Mina keeps all rights; included for course assessment. |
| Imported | 2026-12-09 |

## Notes
- **`results/` and her `.gitignore`:** her `.gitignore` lists `results/`, but her branch tracks the `results/` files. They were added here explicitly, to match her branch.
- **Not in her repository, and so not here:**
  - the trained adapters (about 132 MB each);
  - the teacher-score tensors (`*.pt`);
  - the training logs;
  - the D2 candidate-probe file.
- **Other copies:** these exist in the team lead's copy of her packages (`Mina_4B_S_D1_package`, `Mina_4B_D2_revised_package`). They were left out on purpose:
  - **adapters:** not released by the author;
  - **`*.pt`:** pickle files;
  - **logs:** contain personal cluster paths.
- **History:** not merged. Her first commit's author address names a cluster login host. Her full history remains in her repository.
- **Secrets:** no credentials, tokens or personal paths in the imported files.

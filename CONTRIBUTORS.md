# Contributors

WPI CS/DS 541 Deep Learning, Fall 2026, team ULTRON. Each member's responsibilities below follow the final report (Appendix J) and the code in this repository.

| Member | GitHub | In this repository | Original code | Research contribution |
|---|---|---|---|---|
| **Mohammed Mubashir Uddin Faraz** (team lead) | [`machackgo`](https://github.com/machackgo) | [`mubashir_27b/`](mubashir_27b/): full implementation | [ULTRON-VERLX](https://github.com/machackgo/ULTRON-VERLX) | 27B track: S, D1 and D2-pilot QLoRA training of Qwen3.8-27B; layer-streamed FP8 teacher scoring and qualification; bucketed KL; deterministic two-GPU training and checkpoint recovery; evaluation harness and sandboxed grader; exploratory 27B comparison; Hugging Face releases; team coordination and report assembly |
| **Mina Fahmy** | [`minakfahmy`](https://github.com/minakfahmy) | [`mina_4b/`](mina_4b/): her code (23 scripts) and results, with permission | [verl-x-termination-distillation](https://github.com/minakfahmy/verl-x-termination-distillation) | 4B track on Qwen3-4B-Thinking-2507: T0, S, D1 and revised-D2 training and evaluation; teacher scoring; stop-candidate inspection and probing; the shared 50-task MBPP file and protocol |
| **Janhavi Gajanan Belnekar** | [`Janhavi30052002`](https://github.com/Janhavi30052002) (see note) | [`janhavi_0.6b_1.7b/`](janhavi_0.6b_1.7b/): her code package, with permission | her code package (`ultron_janhavi_code.zip`) | 0.6B and 1.7B tracks (T0, S, D1, verification-only D2) with the Qwen3-8B teacher; Part 1 Qwen2.5-Coder baseline; paired-bootstrap statistics; independent re-grading of the 4B answers |
| **Sandhia Maheshwari** | [`Sandhia21`](https://github.com/Sandhia21) | [`sandhia_d1/`](sandhia_d1/): her code, tests and results, with permission | [d1](https://github.com/Sandhia21/d1) | Distillation-efficiency track (Qwen2.5-Coder-1.5B student, 7B teacher): data preparation and licence screening, teacher generation, student training, distilled inference, paired efficiency evaluation, EvalPlus scoring preparation and sandbox isolation testing (functional correctness not yet scored) |

## About GitHub's Contributors panel
GitHub's sidebar lists the accounts that authored or co-authored commits **in this repository**. It does not list the research team.
- **Teammates.** Their code is here, copied with their permission, but their commit histories stay in their own repositories (linked above). The import commits are the team lead's, so the teammates do not appear in that panel. Each directory's `PROVENANCE.md` names its author and source.
- **AI assistance.** AI coding assistants helped develop the 27B code and draft this documentation from the members' own code and reports, under the team lead's direction and review. Their use is disclosed in the final report's AI-use appendix and in the README.
- **This repository's history** starts with a single snapshot commit made by the team lead. It imports the approved files of the earlier public release [`machackgo/CS541-ULTRON-Final-Project`](https://github.com/machackgo/CS541-ULTRON-Final-Project) (commit `d5b07c6`). Teammates' later commits here are attributed to them.

The table above is the authoritative record of who did the research.

## How the GitHub identities were verified
- **machackgo:** the repository owner.
- **minakfahmy:** profile name "Mina K. Fahmy". This account owns `minakfahmy/verl-x-termination-distillation`, the source of the 4B track (documented in `mina_4b/`), and invited the team lead to it.
- **Sandhia21:** the account the team lead gave. Profile name "Sandhia Maheshwari"; owner of `Sandhia21/d1`, the source of the efficiency track (documented in `sandhia_d1/`). Her commits in that repository are linked to a second account, `sandhia2024`.
- **Janhavi30052002 (note):** profile name "Janhavi Belnekar", with an M.S. in AI at Worcester Polytechnic Institute in the profile README. Janhavi has not yet confirmed this username herself.

## Commit history and attribution
- This public repository is a curated team submission snapshot (see [`PROVENANCE.md`](PROVENANCE.md)). It contains all four members' code and the team documentation. Teammates' code was copied from their sources, with each author's permission and without their commit histories. Those histories stay in their own repositories:
  - Mina: https://github.com/minakfahmy/verl-x-termination-distillation
  - Sandhia: https://github.com/Sandhia21/d1
  - Mubashir: https://github.com/machackgo/ULTRON-VERLX
  - Janhavi: a course code package, not public.
- GitHub's Contributors graph counts only commits made in this repository. Teammates are welcome to open pull requests, for example to edit the description of their track.
- No commit here is attributed to anyone who did not make it.

`mubashir_27b/PROVENANCE.md` records the exact source, commit and file-level exclusions of the 27B code.

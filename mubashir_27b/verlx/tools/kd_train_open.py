#!/usr/bin/env python3
"""Open training launcher for the 27B ULTRON / VERL-X adapters (S, D1 and the D2-pilot).

    kd_train_open.py train --arm S|D1 --student DIR --examples JSONL --manifest JSON --hparams JSON --out DIR
                           [--store DIR ...] [--val JSONL] [--seed N] [--close-weight W]
                           [--grad-diagnostics full --diag-every 10 --diag-schema 5]
    kd_train_open.py run-hash --arm S|D1 --hparams JSON [--seed N] [--close-weight W]
    add --synthetic to train a tiny random student on CPU (no model download, no GPU)

WHAT THIS IS. A public launcher derived on 2026-12-09 from the private research launcher `tools/kd_train.py`
`train` path, at the graded deploy (branch kd/p78-b8-integ, commit 52b167e). It is NOT that file. These parts are
copied unchanged: the student loader (4-bit NF4 double-quant, bf16 compute, LoRA r 16 / alpha 32 / dropout 0 on all
linear layers, `prepare_kbit_lowmem`, the split2h host-staged two-GPU placement), the teacher-store checks, and the
teacher lookup. Training itself is the public `verlx_harness.kd.trainer.DistillTrainer`, the same class as at the
graded deploy (diff: comments only).

WHAT IS LEFT OUT. The private launcher also enforces the registered study's protocol before it loads the model:
calibration-rule digests and the lambda choice, the pilot cadence and sentinel probes, the signed experiment and
research records, the teacher qualification (J-T1 v3) and fidelity re-check (c4check) reports, the arms check, the
signal manifest and the GPU authorization. Those gates bind a run to the sealed study. They do not change a training
update. They stay private until the study is closed. This launcher therefore does NOT prove that a run satisfied the
registered protocol; it reproduces the training computation.

EQUIVALENCE EVIDENCE. `run-hash` prints `trainer.run_config(arm, hparams).run_hash()`, the training-configuration
identity written into every checkpoint's KD_IDENTITY.json. With `configs/research/research_hparams.json` it gives:
    S  seed 0                      cd23e68e31d425ffbf4ae67510b9e6f52ff70214e140c1fd0ad6358dd57c3400  (ULTRON-27B-S pair-0)
    D1 seed 0                      9704f5d960f7bc4c8add69f736e2bebad89547f042f9b4187dee46dfacd75a92  (ULTRON-27B-D1 pair-0)
    D1 seed 0, close weight 4/3    dbd722d976235b2be371649d33c87db73435562589f5c2d08b1406d477d20569  (ULTRON-27B-D2 D2-pilot)
tests/test_kd_open_launchers.py checks these three values.

The registered termination-aware teacher-distillation arm, D2 (A4), was never trained; `--arm D2` with a real student
is refused by `verlx_harness.kd.withhold`, as in the study. The released "D2" adapter is the D2-pilot: the D1 arm with
close_weight 4/3 (an exploratory termination-token weighting, not the registered D2).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))


# ---- copied unchanged from tools/kd_train.py (kd/p78-b8-integ 52b167e) ----------------------------------------------
class LoadRefused(SystemExit):
    """A load-time safety refusal: exit code 3 (FAIL-STOP in the sbatch) with a reason memtest can record."""
    def __init__(self, msg: str):
        super().__init__(3)
        self.msg = msg


P2P_CHECK: dict = {}      # split2 transfer self-test of this process (load_student)
WEIGHT_REF: dict = {}     # split2h: frozen-base digests after k-bit prep + adapter, re-checked after the steps
LORA = {"r": 16, "alpha": 32, "dropout": 0.0, "target": "all-linear"}       # proposal: all-linear adapters


def prepare_kbit_lowmem(model, grad_ckpt: bool = True):
    """Freeze the base; upcast only 1-D floating parameters (norm weights, gates) to fp32; keep 2-D bf16 matrices
    (embedding, LM head) in bf16; reentrant gradient checkpointing (required by kd/trainer.ActivationOffload) with
    input gradients enabled so LoRA layers inside checkpointed blocks receive gradients."""
    import torch
    for p in model.parameters():
        p.requires_grad_(False)
    for p in model.parameters():
        if p.dtype in (torch.float16, torch.bfloat16) and p.__class__.__name__ != "Params4bit" and p.dim() <= 1:
            p.data = p.data.to(torch.float32)
    if grad_ckpt:
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": True})
        model.enable_input_require_grads()
    return model


def load_student(path, device, synthetic: bool, grad_ckpt: bool = True, lora=LORA, placement: str = "single",
                 split_gib: float = 20.0, seed: int = 0, kbit_prep: str = "lowmem"):
    """placement "split2h": the NF4 model is spread over two A30s with copies only through host memory (kd/p2p.py);
    direct GPU-to-GPU copies were found corrupt on the cluster's A30 pairs. The released adapters used split2h."""
    import torch
    from peft import LoraConfig, get_peft_model
    if synthetic:
        from tests import kd_fixtures as FX
        model = FX.tiny_student(seed=0)
        if grad_ckpt:                 # the same checkpointing path as the real student (fp32 tiny model: no casts)
            model = prepare_kbit_lowmem(model, True)
    else:
        from transformers import AutoModelForCausalLM, BitsAndBytesConfig
        if placement == "split2h":           # P2P-free split: copies only through host memory (kd/p2p.py)
            from verlx_harness.kd import p2p
            p2p.install_staged_transfers()
            P2P_CHECK.clear()
            P2P_CHECK.update(p2p.self_test())
            if not (P2P_CHECK["staged_exact"] and P2P_CHECK["staged_backward_exact"]):
                raise LoadRefused(f"split2h: host-staged transfer is not exact: {P2P_CHECK}")
        if placement == "split2":            # direct GPU-to-GPU copies are corrupt on the cluster's A30 pairs
            from verlx_harness.kd import p2p
            p2p.install_staged_transfers()
            p2p.install_staged_quantization()
            P2P_CHECK.clear()
            P2P_CHECK.update(p2p.self_test())
            if not (P2P_CHECK["staged_exact"] and P2P_CHECK["staged_backward_exact"]):
                raise LoadRefused(f"split2: host-staged transfer is not exact: {P2P_CHECK}")
            if not P2P_CHECK["direct_exact"] and os.environ.get("KD_SPLIT2_ALLOW_BROKEN_P2P") != "diagnostic-only":
                raise LoadRefused("split2: direct GPU-to-GPU copies are corrupt on this node (see kd_p2p_check); "
                                  "the model would load corrupted. Use split2h or a node that passes kd_p2p_check")
        q = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True,
                               bnb_4bit_compute_dtype=torch.bfloat16, bnb_4bit_quant_storage=torch.uint8)
        model = AutoModelForCausalLM.from_pretrained(path, local_files_only=True, quantization_config=q,
                                                     dtype=torch.bfloat16,
                                                     device_map="auto" if placement == "split2" else {"": device},
                                                     max_memory=None if placement != "split2" else
                                                     {0: f"{split_gib}GiB", 1: f"{split_gib}GiB"},
                                                     attn_implementation="sdpa")
        if placement == "split2":
            used = {str(v) for v in getattr(model, "hf_device_map", {}).values()}
            if used != {"0", "1"}:
                raise LoadRefused(f"split2 must place modules on exactly cuda:0 and cuda:1, got {sorted(used)}")
            P2P_CHECK["current_device_check"] = p2p.current_device_check(model)
            P2P_CHECK["device_guards"] = p2p.install_device_guards(model)
        if placement == "split2h":
            P2P_CHECK["split2h"] = rec = p2p.place_split2h(model)
            if not rec["load_integrity"]["ok"]:
                raise LoadRefused(f"split2h: weights changed while moving to cuda:1: {rec['load_integrity']}")
            if rec["misplaced"]:
                raise LoadRefused(f"split2h: tensors off their GPU: {rec['misplaced']}")
            P2P_CHECK["current_device_check"] = p2p.current_device_check(model)
            P2P_CHECK["device_guards"] = p2p.install_device_guards(model)
        if kbit_prep == "peft":
            from peft import prepare_model_for_kbit_training
            model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=grad_ckpt)
        elif kbit_prep == "lowmem":
            model = prepare_kbit_lowmem(model, grad_ckpt)
        else:
            raise SystemExit(f"unknown --kbit-prep {kbit_prep}")
    for p in model.parameters():
        p.requires_grad_(False)
    torch.manual_seed(seed)                       # LoRA A matrices are random: seed BEFORE creating the adapter
    model = get_peft_model(model, LoraConfig(r=lora["r"], lora_alpha=lora["alpha"], lora_dropout=lora["dropout"],
                                             target_modules=lora["target"], init_lora_weights=True))
    if grad_ckpt:
        model.enable_input_require_grads()
    if placement == "split2h" and not synthetic:   # frozen base after k-bit prep: must be unchanged by training
        from verlx_harness.kd import p2p
        dm = P2P_CHECK["split2h"]["device_map"]
        WEIGHT_REF.clear()
        WEIGHT_REF.update(dm=dm, digests=p2p.module_digests(model.get_base_model(), dm))
    return model


def adapter_digest(model) -> str:
    h = hashlib.sha256()
    for n, p in sorted(model.named_parameters()):
        if p.requires_grad:
            h.update(n.encode())
            h.update(p.detach().float().cpu().numpy().tobytes())
    return h.hexdigest()


def check_store(store, close_id: int, k: int, revision: str | None, student_dir=None) -> str:
    """The teacher store must be the expected teacher, k and close id; returns the manifest digest that is bound
    into the training run identity (so a resume against another store is refused)."""
    m = store.manifest
    if m.get("source_corpus"):
        raise SystemExit(f"{store.root}: a source-corpus (benchmark) store can never be a training teacher")
    if revision is not None and (m.get("synthetic") or m.get("mock_teacher") or m.get("h4_placeholder")):
        raise SystemExit(f"{store.root}: synthetic / mock / placeholder store in a real run")
    if int(m["close_id"]) != int(close_id):
        raise SystemExit(f"{store.root}: store close id {m['close_id']} != training close id {close_id}")
    if int(m["k"]) != int(k):
        raise SystemExit(f"{store.root}: store k {m['k']} != expected {k}")
    if revision is not None:
        t = m["teacher"]
        if t.get("revision") != revision or t.get("revision_on_disk") != revision:
            raise SystemExit(f"{store.root}: teacher revision {t.get('revision')} / on disk {t.get('revision_on_disk')}"
                             f" != expected {revision}")
        from verlx_harness.kd.ckpt import load_pins
        want_tok = load_pins()["teacher"]["files"]["tokenizer.json"]["sha256"]
        if t.get("sha256:tokenizer.json") != want_tok or t.get("tokenizer_identical_to_student") is not True:
            raise SystemExit(f"{store.root}: teacher tokenizer is not the pinned one or not identical to the student's")
        want_idx = load_pins()["teacher"]["files"]["model.safetensors.index.json"]["sha256"]
        if t.get("sha256:model.safetensors.index.json") != want_idx:
            raise SystemExit(f"{store.root}: teacher index is not the pinned one")
        if student_dir is not None:
            from verlx_harness.kd.ckpt import sha256_file
            if sha256_file(Path(student_dir) / "tokenizer.json") != t.get("sha256:tokenizer.json"):
                raise SystemExit(f"{store.root}: the current student's tokenizer differs from the store's teacher")
    return hashlib.sha256((Path(store.root) / "manifest.json").read_bytes()).hexdigest()


def check_vocab(stores, student_vocab: int) -> None:
    bad = [f"{st.root}: {st.manifest.get('vocab_size')}" for st in stores
           if int(st.manifest.get("vocab_size", -1)) != int(student_vocab)]
    if bad:
        raise SystemExit(f"refusing: store vocab_size differs from the student's {student_vocab}: {bad}")


def read_jsonl(path):
    return [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]
# ---- end of the unchanged part --------------------------------------------------------------------------------------


def hparams_for(a) -> dict:
    """The hparams file, with the pair seed and (D2-pilot) the close weight applied the way the study applied them:
    research.pair_hparams = dict(base, seed=pair_seed); research_d2pilot.unit_hparams = dict(hp, close_weight=4/3)."""
    hp = json.loads(Path(a.hparams).read_text()) if a.hparams else {}
    if a.seed is not None:
        hp = dict(hp, seed=int(a.seed))
    if a.close_weight is not None:                 # "4/3" is applied exactly as the study did: 4.0 / 3.0
        num, _, den = str(a.close_weight).partition("/")
        hp = dict(hp, close_weight=float(num) / float(den) if den else float(num))
    return hp


def cmd_run_hash(a) -> int:
    from verlx_harness.kd import trainer as TR
    cfg = TR.run_config(a.arm, hparams_for(a), synthetic=a.synthetic)
    print(json.dumps({"arm": a.arm, "run_sha256": cfg.run_hash(), "shared_config_sha256": cfg.shared_hash()}))
    return 0


def cmd_train(a) -> int:
    from verlx_harness.kd.arm_names import internal as _internal
    if _internal(a.arm) == "D2" and not a.synthetic:      # the registered D2 arm was withheld, as in the study
        from verlx_harness.kd.withhold import refuse_real_d2
        refuse_real_d2("kd_train_open")
    from verlx_harness.kd import scorestore as S, trainer as TR
    a.grad_diagnostics = a.grad_diagnostics or "ce_probe"
    a.diag_every = a.diag_every or 1
    if a.diag_schema == 5 and a.grad_diagnostics != "full":
        raise SystemExit("refusing: --diag-schema 5 needs --grad-diagnostics full")
    dev = "cpu" if a.synthetic else "cuda:0"
    hp = hparams_for(a)
    try:
        cfg = TR.run_config(a.arm, hp, synthetic=a.synthetic)
    except TR.TrainerError as e:
        raise SystemExit(f"refusing: {e}") from None
    examples = read_jsonl(a.examples)
    manifest = dict(json.loads(Path(a.manifest).read_text()), synthetic_student=bool(a.synthetic),
                    launcher="tools/kd_train_open.py")
    if not a.synthetic:
        if manifest.get("synthetic") or any(e.get("synthetic") for e in examples):
            raise SystemExit("refusing: synthetic examples or manifests cannot train the real student")
        if "examples_sha256" not in manifest:
            raise SystemExit("refusing: the arm manifest has no examples_sha256")
        manifest = dict(manifest, require_content_hash=True)
        if os.environ.get("KD_COMMIT", "").strip():
            manifest = dict(manifest, code_commit=os.environ["KD_COMMIT"].strip())
        if a.clearance:                                    # optional here; the study required it
            from verlx_harness.kd.clearance import ClearanceSet, tokenizer_sha
            try:
                cs = ClearanceSet(a.clearance, tokenizer_sha256=tokenizer_sha(a.student),
                                  hidden_sha256=a.clearance_hidden_sha256, policy=a.public_example_policy)
            except Exception as e:  # noqa: BLE001
                raise SystemExit(f"refusing: {e}") from None
            for e in examples:
                cs.require(e["problem_id"], e["ids"], e["example_id"])
            manifest = dict(manifest, clearance=cs.record())
        bad_role = [e["example_id"] for e in examples if e.get("role", "train") != "train"]
        if bad_role:
            raise SystemExit(f"refusing: training examples with a non-training role: {bad_role[:5]}")
    val = read_jsonl(a.val) if a.val else []
    if val:
        from verlx_harness.kd.dataset import examples_sha256
        shared = sorted({e["problem_id"] for e in val} & {e["problem_id"] for e in examples})
        if shared and not a.synthetic:
            raise SystemExit(f"refusing: validation shares problems with training: {shared[:5]}")
        manifest = dict(manifest, val_examples_sha256=examples_sha256(val),
                        val_example_ids=[e["example_id"] for e in val])
    teacher = None
    stores = []
    if a.arm != "S":
        from verlx_harness.kd.ckpt import load_pins
        rev = None if a.synthetic else (a.expect_teacher_revision or load_pins()["teacher"]["revision"])
        stores = [S.ScoreStore.open_existing(p) for p in a.store]
        if not stores:
            raise SystemExit(f"arm {a.arm} needs --store")
        manifest = dict(manifest, teacher_stores=[check_store(st, cfg.close_id, a.k, rev,
                                                              None if a.synthetic else a.student) for st in stores])

        def teacher(e):
            """Teacher-shortened D2 examples are scored in pass 2 under '<id>-d2'; all others in pass 1. The token
            hash of the stored record must match the example, so a wrong store can never be used silently."""
            keys = ([e["example_id"] + "-d2"] if e.get("stop_kind") == "teacher_ranked" else []) + [e["example_id"]]
            for k in keys:
                for st in stores:
                    if k in st.done:
                        return st.get(k, e["ids"])
            raise S.StoreError(f"{e['example_id']}: no teacher scores in {a.store}")
    loader = {"kbit_prep": a.kbit_prep or cfg.kbit_prep, "placement": a.placement or cfg.placement}
    differ = {k: (v, getattr(cfg, k)) for k, v in loader.items() if v != getattr(cfg, k)}
    if differ:
        raise SystemExit(f"refusing: loader settings differ from the run configuration (cli, config): {differ}")
    model = load_student(a.student, dev, a.synthetic, seed=int(hp.get("seed", 0)),
                         kbit_prep=cfg.kbit_prep, placement=cfg.placement)
    if stores:
        check_vocab(stores, model.config.vocab_size)
    init_digest = adapter_digest(model)
    manifest = dict(manifest, initial_adapter_sha256=init_digest,
                    measurement={"grad_diagnostics": a.grad_diagnostics, "diag_every": a.diag_every,
                                 "diag_schema": a.diag_schema})
    try:
        tr = TR.DistillTrainer(model, cfg, examples, manifest, a.out, teacher=teacher, val_examples=val,
                               grad_diagnostics=a.grad_diagnostics, diag_every=a.diag_every,
                               diag_schema=a.diag_schema)
        start = tr.resume(restart=a.restart)
    except TR.TrainerError as e:
        raise SystemExit(f"refusing: {e}") from None
    print(f"[train-open] arm={a.arm} examples={len(examples)} resume_step={start} total={cfg.total_steps} "
          f"run_sha256={cfg.run_hash()[:16]} diag={a.grad_diagnostics}/{a.diag_every}/schema{a.diag_schema}")
    try:
        hist = tr.fit(deadline=a.deadline_unix)
    except TR.TrainerError as e:              # fail-stop (non-finite value, invalid diagnostics, wall time)
        stop = {"arm": a.arm, "steps": tr.step, "stopped": f"{type(e).__name__}: {e}", "identity": tr.identity}
        (Path(a.out) / "train_summary.json").write_text(json.dumps(stop, indent=1, default=str))
        raise SystemExit(f"STOP: {e}") from None
    path = tr.save_final()
    if val:
        tr.validate()
    log_check = TR.verify_train_log(tr.log_path, tr.identity, require_diagnostics=a.grad_diagnostics != "off",
                                    diag_every=a.diag_every)
    summary = {"arm": a.arm, "steps": tr.step, "checkpoint": path.name, "identity": tr.identity,
               "run_sha256": cfg.run_hash(), "initial_adapter_sha256": init_digest,
               "teacher_stores": manifest.get("teacher_stores"), "train_log": log_check,
               "last": hist[-1] if hist else None, "synthetic": bool(a.synthetic),
               "tokens_trained": sum(s["tokens"] for s in hist), "launcher": "tools/kd_train_open.py"}
    (Path(a.out) / "train_summary.json").write_text(json.dumps(summary, indent=1, default=str))
    return 0


def main(argv=None):
    from verlx_harness.kd import arm_names as AN
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("train", "run-hash"):
        t = sub.add_parser(name)
        t.add_argument("--arm", required=True, choices=AN.TRAINED_CHOICES)
        t.add_argument("--hparams", help="hyperparameter JSON (configs/research/research_hparams.json)")
        t.add_argument("--seed", type=int, default=None, help="pair seed (the study: 0, 1, 2)")
        t.add_argument("--close-weight", default=None, help="D2-pilot: 4/3 (applied to the D1 arm)")
        t.add_argument("--synthetic", action="store_true", help="tiny random student on CPU")
        if name == "run-hash":
            continue
        for f in ("--student", "--examples", "--manifest", "--val", "--out"):
            t.add_argument(f)
        t.add_argument("--store", action="append", default=[], help="teacher score store (repeat for pass 1 and 2)")
        t.add_argument("--k", type=int, default=64, help="expected teacher top-k of every store")
        t.add_argument("--expect-teacher-revision", default=None, help="default: the pinned teacher revision")
        t.add_argument("--clearance", action="append", default=[], help="optional leakage clearance(s)")
        t.add_argument("--clearance-hidden-sha256", default=None)
        t.add_argument("--public-example-policy", choices=("keep", "strip"), default="keep")
        t.add_argument("--kbit-prep", choices=("lowmem", "peft"), default=None, help="default: from hparams")
        t.add_argument("--placement", choices=("single", "split2", "split2h"), default=None,
                       help="default: from hparams (the study: split2h on two A30s)")
        t.add_argument("--grad-diagnostics", choices=("off", "ce_probe", "full"), default=None)
        t.add_argument("--diag-every", type=int, default=None, help="the study: 10")
        t.add_argument("--diag-schema", type=int, choices=(3, 5), default=3, help="the study: 5")
        t.add_argument("--deadline-unix", type=float, default=None, help="wall-time stop (checkpoint, then exit)")
        t.add_argument("--restart", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "run-hash":
        return cmd_run_hash(a)
    for f in ("student", "examples", "manifest", "out"):
        if not getattr(a, f) and not (a.synthetic and f == "student"):
            ap.error(f"train needs --{f}")
    return cmd_train(a)


if __name__ == "__main__":
    sys.exit(main())

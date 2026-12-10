#!/usr/bin/env python3
"""Open teacher-scoring launcher for the 27B ULTRON / VERL-X study: verify the teacher checkpoint, then score
sequences into a resumable top-k store that tools/kd_train_open.py reads.

    kd_teacher_open.py verify --root DIR --student-root DIR [--full-hash [--write-attestation]]
    kd_teacher_open.py score  --root DIR --student-root DIR --seqs JSONL --store DIR [--k 64] [--device cuda]
    add --synthetic to either command to use a tiny generated teacher checkpoint on CPU

seqs JSONL rows: {"id", "ids": [token ids], "score_from": first scored token index}. For training rows, "id" is the
example_id (pass 1) or "<example_id>-d2" (pass 2, teacher-shortened rows).

WHAT THIS IS. A public launcher derived on 2026-12-09 from the private research launcher `tools/kd_teacher.py`
(`verify` and `score`, branch kd/p58-lead, commit 557d3b8; the graded deploy runs that file unchanged). It is NOT
that file. `verify` and the attestation check are copied unchanged. `score` builds the same
`verlx_harness.kd.teacher.StreamedTeacher` (layer-streamed FP8 teacher on one A30), the same
`scorestore.run_manifest` and the same `scorestore.run_scoring` call, with the same defaults (k 64, super-batch
200,000 tokens, micro-batch 16,384 tokens, bf16 on a real teacher).

WHAT IS LEFT OUT. The private `score` refuses to run without (1) a Slurm allocation with a recorded owner approval,
(2) a passing J-T1 v3 teacher-qualification report for exactly this code, GPU class and settings (protocol module
qualv3, private), and (3) leakage clearances and a held-out isolation attestation bound to the sealed study. Those
gates bind a store to the registered study; they do not change a scored number. Here (3) is optional and (1)-(2) are
absent, so a store written by this launcher is NOT a qualified store of the registered study.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

CLOSE_ID_QWEN38 = 248069        # "</think>" in the Qwen3.8 tokenizer (checked against the tokenizer in `verify`)


# ---- copied unchanged from tools/kd_teacher.py (kd/p58-lead 557d3b8) -------------------------------------------------
def commit() -> str:
    p = REPO / "DEPLOYED_COMMIT"
    if p.exists():
        return p.read_text().strip()
    try:
        return subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True,
                                       stderr=subprocess.DEVNULL).strip()
    except Exception:  # noqa: BLE001
        return "unknown"


def read_seqs(path) -> list:
    out = []
    for line in Path(path).read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            row = {"id": str(r["id"]), "ids": [int(x) for x in r["ids"]], "score_from": int(r["score_from"])}
            for k in ("problem_id", "source", "source_glob"):  # kept for the clearance / own-code checks
                if k in r:
                    row[k] = r[k]
            out.append(row)
    if len({s["id"] for s in out}) != len(out):
        raise SystemExit("duplicate sequence ids")
    return out


def synthetic_root(tmp) -> tuple:
    import torch
    from verlx_harness.kd import synth
    cfg = synth.tiny_text_config()
    m = synth.reference_model(cfg)
    root = Path(tmp) / "synthetic-teacher"
    synth.write_checkpoint(m, root)
    g = torch.Generator().manual_seed(0)
    seqs = [{"id": f"syn{i}", "ids": [1] + torch.randint(3, cfg.vocab_size, (n - 1,), generator=g).tolist(),
             "score_from": n // 3} for i, n in enumerate((48, 64, 33, 80))]
    return root, seqs, 5


def _stat_id(f: Path) -> dict:
    st = f.stat()
    return {"size": st.st_size, "mtime_ns": st.st_mtime_ns, "ino": st.st_ino, "dev": st.st_dev}


def attestation_check(root: Path, pin: dict) -> tuple:
    """(ok, info). The one-time full-hash attestation must exist, be for the pinned revision, carry every pinned
    file's sha256 (equal to the pin), and every file's size, nanosecond mtime, inode and device must be unchanged
    since it was written."""
    att_path = root / "KD_ATTESTATION.json"
    if not att_path.is_file():
        return False, {"reason": "no KD_ATTESTATION.json: run verify --full-hash --write-attestation"}
    att = json.loads(att_path.read_text())
    bad = [] if att.get("revision") == pin["revision"] else ["revision"]
    for name, e in pin["files"].items():
        f, got = root / name, att.get("files", {}).get(name)
        if not f.is_file() or got is None or ("sha256" in e and got.get("sha256") != e["sha256"]) or \
                any(got.get(k) != v for k, v in _stat_id(f).items()):
            bad.append(name)
    if bad:
        return False, {"reason": "attestation does not cover the current files", "files": bad[:8]}
    import hashlib
    return True, {"attestation_sha256": hashlib.sha256(att_path.read_bytes()).hexdigest()}


def cmd_verify(a):
    from verlx_harness.kd import ckpt as C
    pins = C.load_pins()
    pin = pins["teacher"]
    if a.synthetic:
        with tempfile.TemporaryDirectory() as t:
            root, _, _ = synthetic_root(t)
            pin = {"repo_id": "synthetic", "revision": "synthetic",
                   "files": {f.name: {"size": f.stat().st_size, "sha256": C.sha256_file(f)} for f in root.iterdir()}}
            rep = C.verify_files(root, pin, full_hash=True)
            print(json.dumps({"synthetic": True, **rep}, indent=1))
            return 0
    root = Path(a.root)
    att_path = root / "KD_ATTESTATION.json"
    if a.require_attestation:
        ok, info = attestation_check(root, pin)
        if not ok:
            print(json.dumps({"ok": False, **info}))
            return 1
    rep = C.verify_files(root, pin, full_hash=a.full_hash)
    rep["provenance"] = C.provenance(root, pin, a.student_root)
    shards = [f for f in pin["files"] if f.endswith(".safetensors")]
    rep["shards_present"] = sum(1 for f in shards if (root / f).is_file())
    rep["shards_pinned"] = len(shards)
    try:
        from transformers import AutoTokenizer
        tok = AutoTokenizer.from_pretrained(str(root), local_files_only=True)
        rep["close_id"] = tok.convert_tokens_to_ids("</think>")
        rep["close_id_matches_constant"] = rep["close_id"] == CLOSE_ID_QWEN38
    except Exception as e:  # noqa: BLE001
        rep["close_id_error"] = repr(e)
    ok = not rep["missing"] and rep["shards_present"] == rep["shards_pinned"] and \
        rep["provenance"].get("tokenizer_identical_to_student") is True and rep.get("close_id_matches_constant") is True
    if ok and a.full_hash and a.write_attestation:
        files = {}
        for name in pin["files"]:
            f = root / name
            sha = pin["files"][name]["sha256"] if ("sha256" in pin["files"][name] and name in rep["hashed"]) \
                else C.sha256_file(f)
            files[name] = {"sha256": sha, **_stat_id(f)}
        att = {"revision": pin["revision"], "repo_id": pin["repo_id"], "files": files, "tool_commit": commit(),
               "written": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
        tmp = att_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(att, indent=1, sort_keys=True))
        os.replace(tmp, att_path)
        rep["attestation_written"] = str(att_path)
    rep["ok"] = ok
    print(json.dumps(rep, indent=1, default=str))
    return 0 if ok else 1


def refuse_long(seqs, micro_batch_tokens: int) -> None:
    long = [s["id"] for s in seqs if len(s["ids"]) > int(micro_batch_tokens)]
    if long:
        sys.exit(f"refusing: {len(long)} sequence(s) longer than --micro-batch-tokens {micro_batch_tokens}: "
                 f"{long[:5]}")
# ---- end of the unchanged part --------------------------------------------------------------------------------------


def real_checks(a) -> dict:
    """The private preflight minus the Slurm / owner-approval gate: the pinned revision, a valid full-hash attestation
    and the tokenizer identity with the student (the store records all three)."""
    from verlx_harness.kd import ckpt as C
    pin = C.load_pins()["teacher"]
    root = Path(a.root)
    ok, info = attestation_check(root, pin)
    if not ok:
        sys.exit(f"refusing: teacher attestation invalid: {info}")
    prov = C.provenance(root, pin, a.student_root)
    if prov.get("revision_on_disk") != pin["revision"]:
        sys.exit("refusing: the teacher directory has no REVISION file equal to the pinned revision")
    if prov.get("tokenizer_identical_to_student") is not True:
        sys.exit("refusing: the teacher tokenizer is not byte-identical to the student's (--student-root)")
    return {"pin": pin, "attestation_sha256": info["attestation_sha256"], "provenance": prov}


def cmd_score(a):
    import torch
    from verlx_harness.kd import scorestore as S, teacher as T
    from verlx_harness.kd.scoring_code import SCORING_FILES, scoring_code_sha256
    # The study's scoring-code digest also covers private qualification files (layerdiag, qualv2, qualv3, c4check and
    # the private launchers). This launcher records the same kind of digest over the public files of that list
    # plus itself, under a different key, so the two can never be confused.
    open_files = tuple(f for f in SCORING_FILES if (REPO / f).is_file()) + ("tools/kd_teacher_open.py",)
    tmp = tempfile.mkdtemp(prefix="kds-") if a.synthetic else None
    pf, clearance_record = None, None
    if a.synthetic:
        root, seqs, close_id = synthetic_root(tmp)
        if a.seqs:                                   # synthetic teacher, caller's sequences (160-token vocabulary)
            seqs = read_seqs(a.seqs)
        dtype = torch.float32
    else:
        pf = real_checks(a)
        root, seqs, close_id, dtype = Path(a.root), read_seqs(a.seqs), a.close_id, torch.bfloat16
        if a.clearance:                              # optional here; the study required it
            from verlx_harness.kd.clearance import ClearanceSet, tokenizer_sha
            try:
                cs = ClearanceSet(a.clearance, tokenizer_sha256=tokenizer_sha(root),
                                  hidden_sha256=a.clearance_hidden_sha256, policy=a.public_example_policy)
            except Exception as e:  # noqa: BLE001
                sys.exit(f"refusing: {e}")
            clearance_record = cs.record()
            for q in seqs:
                cs.require(q["problem_id"], q["ids"], q["id"])
    refuse_long(seqs, a.micro_batch_tokens)
    st = T.StreamedTeacher(root, device=a.device, dtype=dtype, attn_impl=a.attn, offload_hidden=a.offload_hidden,
                           student_root=a.student_root, pin=pf["pin"] if pf else None)
    man = S.run_manifest(st, seqs, k=a.k, close_id=close_id, code_commit=commit(),
                         extra={"dtype": str(dtype), "attn": a.attn, "backend": "local-fp8-stream",
                                "open_scoring_code_sha256": scoring_code_sha256(files=open_files),
                                "open_scoring_files": list(open_files), "source_corpus": False,
                                "clearance": clearance_record, "qualification": None,
                                "launcher": "tools/kd_teacher_open.py"})
    if a.synthetic:
        man = dict(man, synthetic=True)
    store = S.ScoreStore(a.store, man)
    summ = S.run_scoring(st, seqs, store, close_id, super_batch_tokens=a.super_batch_tokens,
                         micro_batch_tokens=a.micro_batch_tokens)
    secs = sum(p["seconds"] for p in summ["passes"])
    toks = sum(p["tokens"] for p in summ["passes"])
    summ["tokens_per_s"] = round(toks / secs, 2) if secs else None
    (Path(a.store) / f"summary-{int(time.time())}.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps({k: v for k, v in summ.items() if k != "passes"}, indent=1))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("verify", "score"):
        p = sub.add_parser(name)
        p.add_argument("--root")
        p.add_argument("--student-root")
        p.add_argument("--synthetic", action="store_true")
        if name == "verify":
            p.add_argument("--full-hash", action="store_true")
            p.add_argument("--write-attestation", action="store_true", help="with --full-hash, after the download")
            p.add_argument("--require-attestation", action="store_true")
            continue
        p.add_argument("--seqs")
        p.add_argument("--store", required=True)
        p.add_argument("--device", default="cpu")
        p.add_argument("--attn", default="sdpa")
        p.add_argument("--k", type=int, default=64)
        p.add_argument("--close-id", type=int, default=CLOSE_ID_QWEN38)
        p.add_argument("--micro-batch-tokens", type=int, default=16384)
        p.add_argument("--super-batch-tokens", type=int, default=200_000)
        p.add_argument("--offload-hidden", action="store_true")
        p.add_argument("--clearance", action="append", default=[], help="optional leakage clearance(s)")
        p.add_argument("--clearance-hidden-sha256")
        p.add_argument("--public-example-policy", choices=("keep", "strip"), default="keep")
    a = ap.parse_args(argv)
    if not a.synthetic and not a.root:
        ap.error("--root is required unless --synthetic")
    if a.cmd == "score" and not a.synthetic and not a.seqs:
        ap.error("--seqs is required unless --synthetic")
    return {"verify": cmd_verify, "score": cmd_score}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())

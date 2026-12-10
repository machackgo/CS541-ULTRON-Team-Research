"""tools/kd_train_open.py and tools/kd_teacher_open.py (the public 27B launchers).

1. The released adapters' training-configuration identities (KD_IDENTITY.json run_sha256 on Hugging Face) are
   reproduced from configs/research/research_hparams.json: S pair 0, D1 pair 0 and the D2-pilot.
2. CPU end to end: score synthetic rows with a tiny generated teacher, then train S and D1 (schema 5 diagnostics) on a
   tiny student; the checkpoint and train_summary.json are written and the train log verifies."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
HP = ROOT / "configs" / "research" / "research_hparams.json"

_WHY = None
try:
    import torch  # noqa: F401
    import peft  # noqa: F401
    from tests import kd_fixtures as FX
    import kd_teacher_open
    import kd_train_open
    HAVE = True
except Exception as _e:  # noqa: BLE001
    HAVE, _WHY = False, repr(_e)

RELEASED = {   # Hugging Face MOHDMUBASHIR/ULTRON-27B-{S,D1,D2}, report-cited revisions, KD_IDENTITY.json run_sha256
    ("S", None): "cd23e68e31d425ffbf4ae67510b9e6f52ff70214e140c1fd0ad6358dd57c3400",
    ("D1", None): "9704f5d960f7bc4c8add69f736e2bebad89547f042f9b4187dee46dfacd75a92",
    ("D1", "4/3"): "dbd722d976235b2be371649d33c87db73435562589f5c2d08b1406d477d20569",
}


class RunIdentity(unittest.TestCase):
    def test_released_run_hashes(self):
        from verlx_harness.kd import trainer as TR
        hp = json.loads(HP.read_text())
        for (arm, cw), want in RELEASED.items():
            h = dict(hp, seed=0)
            if cw:
                h["close_weight"] = 4.0 / 3.0
            self.assertEqual(TR.run_config(arm, h).run_hash(), want, (arm, cw))

    def test_hparams_file_is_the_frozen_one(self):
        import hashlib
        self.assertEqual(hashlib.sha256(HP.read_bytes()).hexdigest(),
                         "e344ef19e1f0c605a4f7dafed6d481de84ac697cf21b79d1554f5f6fb4efbb0a")


@unittest.skipUnless(HAVE, "torch / transformers / peft not installed: " + str(_WHY))
class EndToEnd(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work = Path(tempfile.mkdtemp(prefix="kd-open-"))
        ex = [FX.rollout(s, reasoning_len=30) for s in range(4)]
        (cls.work / "examples.jsonl").write_text("".join(json.dumps(e) + "\n" for e in ex))
        (cls.work / "seqs.jsonl").write_text("".join(json.dumps({"id": e["example_id"], "ids": e["ids"],
                                                                 "score_from": e["score_from"]}) + "\n" for e in ex))
        (cls.work / "manifest.json").write_text(json.dumps({"example_ids": [e["example_id"] for e in ex],
                                                            "pool_sha256": "synthetic", "synthetic": True}))
        (cls.work / "hp.json").write_text(json.dumps({"close_id": FX.CLOSE, "total_steps": 3, "lr": 5e-3,
                                                      "epochs": 1, "seed": 0, "eval_every": 50, "save_every": 2}))
        rc = kd_teacher_open.main(["score", "--synthetic", "--seqs", str(cls.work / "seqs.jsonl"),
                                   "--store", str(cls.work / "store"), "--k", "16", "--close-id", str(FX.CLOSE)])
        assert rc == 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.work, True)

    def train(self, arm, *extra):
        out = self.work / f"run-{arm}"
        args = ["train", "--synthetic", "--arm", arm, "--examples", str(self.work / "examples.jsonl"),
                "--manifest", str(self.work / "manifest.json"), "--hparams", str(self.work / "hp.json"),
                "--out", str(out), *extra]
        if arm != "S":
            args += ["--store", str(self.work / "store"), "--k", "16"]
        self.assertEqual(kd_train_open.main(args), 0)
        return json.loads((out / "train_summary.json").read_text())

    def test_store_written(self):
        self.assertTrue((self.work / "store" / "manifest.json").is_file())

    def test_s_arm(self):
        s = self.train("S")
        self.assertEqual(s["steps"], 3)
        self.assertTrue(s["train_log"])

    def test_d1_arm_schema5(self):
        s = self.train("D1", "--grad-diagnostics", "full", "--diag-every", "1", "--diag-schema", "5")
        self.assertEqual(s["steps"], 3)
        self.assertEqual(len(s["teacher_stores"]), 1)


if __name__ == "__main__":
    unittest.main()

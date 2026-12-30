import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile


spec = importlib.util.spec_from_file_location(
    "gate", Path(__file__).resolve().parents[2] / "scripts/verified-macos.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
REPO = "owner/repo"
SHA = "a" * 40
BRANCH = "release/pi-v1.2.3"
DONE = {"status": "completed", "conclusion": "success"}


class PromotionTests(unittest.TestCase):
    def test_only_proven_native_builds(self):
        run = dict(DONE, id=42, event="push", head_sha=SHA, path=".github/workflows/release.yml",
                   head_branch=BRANCH, repository={"full_name": REPO}, head_repository={"full_name": REPO},
                   actor={"login": "owner"}, triggering_actor={"login": "owner"}, html_url="test")
        jobs = [dict(DONE, name=n) for n in ("assemble", "macos / macOS arm64", "macos / macOS x64")]

        def find(candidate, results):
            with patch.object(gate, "api", side_effect=[{"workflow_runs": [candidate]}, {"jobs": results}]):
                return gate.find_candidate(REPO, SHA, BRANCH)
        self.assertEqual(find(run, jobs), 42)
        for overrides in [dict(head_sha="0"*40), dict(head_branch="main"), dict(event="pull_request"),
                          dict(path="different.yml"), dict(actor={"login": "other"}),
                          dict(head_repository={"full_name": "fork/repo"}), dict(conclusion="cancelled")]:
            with self.assertRaises(ValueError):
                find({**run, **overrides}, jobs)
        with self.assertRaises(ValueError):
            find(run, jobs[1:])
        with self.assertRaises(ValueError):
            find(run, [*jobs[:-1], dict(jobs[-1], conclusion="failure")])

    def test_artifact_identity(self):
        source = dict(id=42, head_sha=SHA, head_branch=BRANCH, repository_id=9, head_repository_id=9)
        item = dict(name="SecondMindPi-macos-arm64", workflow_run=source, size_in_bytes=123,
                    expired=False, digest="sha256:"+"a"*64)

        def get(items):
            with patch.object(gate, "api", return_value={"artifacts": items}):
                return gate.get_artifact(REPO, 9, SHA, BRANCH, 42, "arm64")
        self.assertEqual(get([item]), item)
        for invalid in [[], [item, item], [dict(item, digest="")], [dict(item, expired=True)],
                        [dict(item, workflow_run=dict(source, id=99))],
                        [dict(item, workflow_run=dict(source, head_repository_id=88))]]:
            with self.assertRaises(ValueError):
                get(invalid)

    def test_archive_and_payload_integrity(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            filename = "SecondMindPi-1.2.3-macos-x64.dmg"
            path = root / "fixture.zip"
            payload = b"fixture"
            expected = hashlib.sha256(payload).hexdigest()

            def unpack(target, extra=False, bad_digest=False, bad_dmg=False):
                with zipfile.ZipFile(path, "w") as bundle:
                    bundle.writestr("SHA256SUMS.txt", f"{expected}  {filename}\n")
                    bundle.writestr(filename, b"changed" if bad_dmg else payload)
                    if extra:
                        bundle.writestr("../escape", b"")
                digest = "b"*64 if bad_digest else hashlib.sha256(path.read_bytes()).hexdigest()
                meta = dict(size_in_bytes=path.stat().st_size, digest=f"sha256:{digest}")
                gate.unpack(path, meta, root / target, "1.2.3", "x64")
            unpack("ok")
            self.assertEqual((root / "ok" / filename).read_bytes(), payload)
            for invalid in ["extra", "bad_digest", "bad_dmg"]:
                with self.assertRaises(ValueError):
                    unpack(invalid, **{invalid: True})
            self.assertFalse((root / "escape").exists())


if __name__ == "__main__":
    unittest.main()

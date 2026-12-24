from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "plugins/project-management/skills/start-project/scripts/project_checkpoint.py"


class CheckpointTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "Demo"
        self.root.mkdir()
        self.record = self.root / "sessions/CURRENT.md"

    def invoke(self, action, *args, body="", success=True):
        result = subprocess.run([sys.executable, "-B", str(SCRIPT), action,
                                 str(self.root), *args], input=body,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0 if success else 2, result.stderr)
        return result.stdout

    def initialize(self):
        self.invoke("init", "--write")
        self.original = self.record.read_text()
        self.token = sha256(self.record.read_bytes()).hexdigest()

    def test_preview_and_repeat_create(self):
        self.assertIn("Demo", self.invoke("init"))
        self.assertFalse(self.record.parent.exists())
        self.initialize()
        self.invoke("init", "--write", success=False)
        self.assertEqual(self.record.read_text(), self.original)

    def test_verified_update_and_stale_writer(self):
        self.initialize()
        self.assertIn(self.token, self.invoke("check"))
        draft = self.original.replace("start-project", "Builder")
        args = ["--expected", self.token]
        self.invoke("update", *args, body=draft)
        self.assertEqual(self.record.read_text(), self.original)
        self.invoke("update", *args, "--write", body=draft)
        saved = self.record.read_text()
        self.assertIn("Builder", saved)
        self.assertIn("Revision — 2", saved)
        self.invoke("update", *args, "--write", body=self.original, success=False)
        self.assertEqual(self.record.read_text(), saved)

    def test_incomplete_draft_and_lock(self):
        self.initialize()
        for text in ("", self.original.replace("Partial", ""), self.original.split("## Resume here")[0]):
            self.invoke("update", "--expected", self.token, "--write", body=text, success=False)
        lock = self.record.with_name(".CURRENT.lock")
        lock.touch()
        self.invoke("update", "--expected", self.token, "--write",
                    body=self.original, success=False)
        self.assertTrue(lock.exists())
        self.assertEqual(self.record.read_text(), self.original)

    def test_refuse_symlink(self):
        self.record.parent.symlink_to(self.root.parent)
        self.invoke("init", "--write", success=False)
        self.assertFalse((self.root.parent / "CURRENT.md").exists())

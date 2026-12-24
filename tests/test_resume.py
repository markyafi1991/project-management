import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "plugins/project-management/skills/resume-project"
CHECK = SKILL / "scripts/inspect_resume.py"
CREATE = SKILL.parent / "start-project/scripts/project_checkpoint.py"


class ResumeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.record = self.root / "sessions/CURRENT.md"

    def setup_record(self):
        subprocess.run([sys.executable, "-I", "-B", str(CREATE), "init",
                        str(self.root), "--name", "Demo", "--write"], check=True, capture_output=True)

    def inspect(self, *options, fails=False):
        def snapshot():
            return {p: p.read_bytes() if p.is_file() else None for p in self.root.rglob("*")}
        before = snapshot()
        proc = subprocess.run([sys.executable, "-I", "-B", str(CHECK), str(self.root), *options],
                              text=True, capture_output=True, cwd=self.root)
        self.assertEqual(snapshot(), before)
        self.assertEqual(proc.returncode, 2 if fails else 0, proc.stderr)
        if not fails:
            return json.loads(proc.stdout)

    def test_no_checkpoint_no_tracker(self):
        report = self.inspect()
        self.assertEqual(report["screening"], "partial")
        self.assertEqual(report["tracker"], "unknown")
        self.assertFalse(self.record.exists())

    def test_snapshot_stale(self):
        self.setup_record()
        saved = hashlib.sha256(self.record.read_bytes()).hexdigest()
        first = self.inspect("--expected", saved)
        self.assertEqual(first["checkpoint_claims"]["Project"], "Demo")
        self.assertEqual(first["conflicts"], [])
        self.record.write_text(self.record.read_text().replace("Revision — 1", "Revision — 2"))
        report = self.inspect("--expected", saved)
        self.assertEqual(report["revision"], 2)
        self.assertEqual(report["screening"], "blocked")

    def test_tracker_conflict(self):
        self.setup_record()
        report = self.inspect("--tracker", "done", "--verification", "failed")
        self.assertIn("Tracker says done", report["conflicts"][0])
        self.assertEqual(report["screening"], "blocked")

    def test_interrupted_transfer(self):
        self.setup_record()
        self.record.with_name(".CURRENT.lock").touch()
        report = self.inspect("--pending-write", "--active-writer")
        self.assertEqual(len(report["conflicts"]), 3)

    def test_nonstandard(self):
        self.setup_record()
        self.record.write_text("Partial owner notes")
        self.assertEqual(self.inspect()["screening"], "partial")

    def test_symlink(self):
        self.record.parent.symlink_to(self.root)
        self.inspect(fails=True)

    def test_local_changes_and_new_revision(self):
        def git(*args):
            return subprocess.check_output(["git", "-c", "maintenance.auto=false",
                                            "-c", "gc.auto=0", "-c", "user.name=Fixture",
                                            "-c", "user.email=test@example.invalid",
                                            "-c", "core.hooksPath=/dev/null",
                                            "-c", "commit.gpgsign=false",
                                            *args], cwd=self.root, text=True).strip()
        self.setup_record()
        git("init", "-q")
        git("add", "sessions/CURRENT.md")
        git("commit", "-qm", "fixture")
        sha = git("rev-parse", "HEAD")
        self.assertFalse(self.inspect("--git", "--tested-revision", sha)["local_changes"])
        (self.root / "unfinished").write_text("local")
        git("commit", "--allow-empty", "-qm", "new revision")
        report = self.inspect("--git", "--tested-revision", sha)
        self.assertTrue(report["local_changes"])
        self.assertIn("Tested revision differs from HEAD.", report["conflicts"])

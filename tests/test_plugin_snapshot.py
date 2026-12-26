import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from tools import plugin_snapshot as snap


class SnapshotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name).resolve()
        cls.base = cls.root / "baseline"
        cls.base.mkdir()
        # Use committed bytes even when the developer has edits in the worktree.
        repo = Path(__file__).resolve().parents[1]
        archive = cls.root / "export.tar"
        subprocess.run(["git", "archive", "--format=tar", "-o", archive, snap.BASE,
                        *snap.CATALOGS, snap.PLUGIN], cwd=repo, check=True)
        shutil.unpack_archive(archive, cls.base)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=self.root)
        self.addCleanup(tmp.cleanup)
        self.copy = shutil.copytree(self.base, Path(tmp.name) / "copy")

    def set_version(self, value):
        for name in snap.MANIFESTS:
            path = self.copy / snap.PLUGIN / name
            manifest = json.loads(path.read_bytes())
            manifest["version"] = value
            path.write_text(json.dumps(manifest))

    def test_pins_and_explicit_switch(self):
        self.assertEqual(snap.verify(self.base), self.base)
        self.assertEqual(snap.digest(self.base / snap.PLUGIN), snap.PLUGIN_SHA)
        self.set_version("0.3.1")
        pin = snap.digest(self.copy)
        self.assertEqual(snap.verify(self.base, self.copy, pin), self.copy)
        (self.copy / snap.CATALOGS[0]).write_text("{}")
        for expected in (None, pin, snap.digest(self.copy)):
            with self.assertRaises(ValueError):
                snap.verify(self.base, self.copy, expected)

    def test_no_fallback(self):
        for v in ("0.1.0", "0.3.0", "latest"):
            self.set_version(v)
            with self.assertRaises(ValueError):
                snap.verify(self.base, self.copy, snap.digest(self.copy))
        self.set_version("0.3.1")
        for bad in (self.root / "missing", self.copy):
            with self.assertRaises(ValueError):
                snap.verify(bad, self.copy, snap.digest(self.copy))

    def test_inconsistent_manifests_block_a_pinned_candidate(self):
        self.set_version("0.3.1")
        manifest = snap.PLUGIN / snap.MANIFESTS[0]
        shutil.copyfile(self.base / manifest, self.copy / manifest)
        with self.assertRaises(ValueError):
            snap.verify(self.base, self.copy, snap.digest(self.copy))

    def test_linked_snapshot_refused(self):
        path = self.copy / snap.PLUGIN / "README.md"
        path.unlink()
        path.symlink_to(self.base / snap.PLUGIN / path.name)
        with self.assertRaises(ValueError):
            snap.verify(self.copy)

    def test_same_version_drift_and_conflicting_evidence(self):
        root = self.copy / snap.PLUGIN
        plugin = dict(source=snap.ID, path=str(root), version="0.3.0")
        event = dict(type="system", subtype="init", plugins=[plugin])
        self.assertTrue(snap.status("claude", event)["matches_433bcdf"])
        (root / "README.md").write_text("edited")
        report = snap.status("claude", event)
        self.assertEqual(report["version"], "0.3.0")
        self.assertFalse(report["matches_433bcdf"])
        plugin["version"] = "0.3.1"
        self.assertEqual(snap.status("claude", event)["version"], "unknown")
        event["plugins"].append(plugin)
        self.assertEqual(snap.status("claude", event)["loaded_path"], "unknown")

    def test_codex_requires_one_enabled_root(self):
        rel = snap.PLUGIN / "skills/start-project/SKILL.md"
        skill = dict(pluginId=snap.ID, enabled=True, path=str(self.base / rel))
        skills = [skill, dict(skill, enabled=False, path=str(self.copy / rel))]
        event = {"result": {"data": [{"skills": skills}]}}
        self.assertEqual(snap.status("codex", event)["loaded_path"], str(self.base / snap.PLUGIN))
        skills[1]["enabled"] = True
        self.assertEqual(snap.status("codex", event)["loaded_path"], "unknown")

    def test_registry_is_not_startup_evidence(self):
        for provider in ("claude", "codex"):
            result = subprocess.run([sys.executable, "-IB", snap.__file__, "status", provider],
                                    input=b'{"installPath":"cache","version":"0.3.0"}',
                                    capture_output=True)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(json.loads(result.stdout), dict(
                provider=provider, loaded_path="unknown", version="unknown",
                matches_433bcdf="unknown"))

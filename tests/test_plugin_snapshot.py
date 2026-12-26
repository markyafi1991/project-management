import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from tools import plugin_snapshot as snap


# Independent fixtures from the pinned Git export, replacing only the three
# version literals. Do not generate these values with the verifier under test.
PIN_031 = "3d32800ad41f6e69ee76e22feda9ecb67371af49053d2879abd9d0b808081447"
PIN_0100 = "37ce2ee39db5c90e0a7b0c58b42728ec7ef6ce68f91f4ab030f5162829347e2f"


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
            data = path.read_bytes()
            old = json.loads(data)["version"]
            path.write_bytes(data.replace(json.dumps(old).encode(), json.dumps(value).encode()))

    def test_pins_and_explicit_switch(self):
        self.assertEqual(snap.verify(self.base), self.base)
        self.assertEqual(snap.digest(self.base / snap.PLUGIN), snap.PLUGIN_SHA)
        self.set_version("0.3.1")
        self.assertEqual(snap.verify(self.base, self.copy, PIN_031), self.copy)

    def test_numeric_upgrade(self):
        self.set_version("0.10.0")
        self.assertEqual(snap.verify(self.base, self.copy, PIN_0100), self.copy)

    def test_candidate_requires_independent_checksum(self):
        self.set_version("0.3.1")
        for wrong in (None, "", PIN_0100):
            with self.subTest(wrong=wrong), self.assertRaises(ValueError):
                snap.verify(self.base, self.copy, wrong)
        (self.copy / snap.PLUGIN / "README.md").write_text("changed after review")
        with self.assertRaisesRegex(ValueError, "checksum mismatch"):
            snap.verify(self.base, self.copy, PIN_031)

    def test_refusal_exit_code(self):
        self.set_version("0.3.1")
        for args in ([self.root / "absent"], [self.base, "--candidate", self.copy],
                     [self.base, "--candidate", self.copy, "--sha256", PIN_0100]):
            result = subprocess.run([sys.executable, "-IB", snap.__file__, "verify", *args],
                                    capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, b"")
            self.assertIn(b"Refused", result.stderr)

    def test_catalog_change_even_with_matching_pin(self):
        self.set_version("0.3.1")
        for catalog in snap.CATALOGS:
            path = self.copy / catalog
            path.write_text("{}")
            with self.assertRaisesRegex(ValueError, "marketplace source"):
                snap.verify(self.base, self.copy, snap.digest(self.copy))
            shutil.copyfile(self.base / catalog, path)

    def test_checkout_and_nested_git_metadata(self):
        self.set_version("0.3.1")
        for path in (self.copy / ".git", self.copy / snap.PLUGIN / ".git"):
            path.mkdir()
            with self.assertRaisesRegex(ValueError, "Git metadata"):
                snap.verify(self.base, self.copy, PIN_031)
            path.rmdir()
            path.write_text("gitdir: ../other")
            with self.assertRaisesRegex(ValueError, "Git metadata"):
                snap.verify(self.base, self.copy, PIN_031)
            path.unlink()

    def test_unexpected_and_missing_entries_even_with_matching_pin(self):
        self.set_version("0.3.1")
        for extra in ("README.md", ".env", snap.PLUGIN / "extra.py"):
            path = self.copy / extra
            path.write_text("unexpected")
            with self.assertRaisesRegex(ValueError, "unexpected"):
                snap.verify(self.base, self.copy, snap.digest(self.copy))
            path.unlink()
        folder = self.copy / "empty"
        folder.mkdir()
        with self.assertRaisesRegex(ValueError, "unexpected"):
            snap.verify(self.base, self.copy, PIN_031)
        folder.rmdir()
        (self.copy / snap.PLUGIN / "README.md").unlink()
        with self.assertRaisesRegex(ValueError, "incomplete"):
            snap.verify(self.base, self.copy, snap.digest(self.copy))

    def test_hard_link_to_another_tree(self):
        path = self.copy / snap.PLUGIN / "README.md"
        os.link(path, self.copy.parent / "outside")
        with self.assertRaisesRegex(ValueError, "independent"):
            snap.verify(self.copy)

    def test_executable_bit_is_part_of_digest(self):
        path = self.copy / snap.PLUGIN / "scripts/scaffold.py"
        path.chmod(path.stat().st_mode ^ 0o100)
        with self.assertRaisesRegex(ValueError, "modified baseline"):
            snap.verify(self.copy)

    def test_manifest_name_must_identify_this_plugin(self):
        self.set_version("0.3.1")
        for name in snap.MANIFESTS:
            path = self.copy / snap.PLUGIN / name
            original = path.read_bytes()
            path.write_text(json.dumps(dict(json.loads(original), name="different")))
            with self.assertRaisesRegex(ValueError, "inconsistent manifests"):
                snap.verify(self.base, self.copy, snap.digest(self.copy))
            path.write_bytes(original)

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

    def assert_unknown(self, provider, event):
        self.assertEqual(snap.status(provider, event), dict(
            provider=provider, loaded_path="unknown", version="unknown",
            matches_433bcdf="unknown"))

    def test_claude_requires_system_init_and_matching_source(self):
        plugin = dict(source=snap.ID, path=str(self.base / snap.PLUGIN), version="0.3.0")
        event = dict(type="system", subtype="init", plugins=[plugin])
        for change in (dict(type="user"), dict(subtype="result"),
                       dict(plugins=[dict(plugin, source="another")])):
            self.assert_unknown("claude", event | change)

    def test_claude_requires_absolute_physical_plugin_directory(self):
        root = self.copy / snap.PLUGIN
        alias = self.copy.parent / "alias"
        alias.symlink_to(root, target_is_directory=True)
        for path in (alias, self.copy, root / "README.md", root / "missing",
                     Path(os.path.relpath(root))):
            plugin = dict(source=snap.ID, path=str(path), version="0.3.0")
            self.assert_unknown("claude", dict(type="system", subtype="init", plugins=[plugin]))

    def test_codex_requires_explicit_boolean_enablement(self):
        path = self.base / snap.PLUGIN / "skills/start-project/SKILL.md"
        skill = dict(pluginId=snap.ID, path=str(path))
        for fields in ({}, {"enabled": None}, {"enabled": 1}, {"enabled": "true"},
                       {"enabled": True, "pluginId": "another"}):
            self.assert_unknown("codex", {"result": {"data": [{"skills": [skill | fields]}]}})

    def test_codex_requires_existing_skill_path(self):
        root = self.copy / snap.PLUGIN
        other = root / "skills/start-project/README.md"
        other.write_text("extra")
        outside = root / "templates/docs/SKILL.md"
        outside.write_text("extra")
        for path in (root / "skills/missing/SKILL.md", other, outside):
            skill = dict(pluginId=snap.ID, enabled=True, path=str(path))
            self.assert_unknown("codex", {"result": {"data": [{"skills": [skill]}]}})

    def test_registry_is_not_startup_evidence(self):
        for provider in ("claude", "codex"):
            result = subprocess.run([sys.executable, "-IB", snap.__file__, "status", provider],
                                    input=b'{"installPath":"cache","version":"0.3.0"}',
                                    capture_output=True)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(json.loads(result.stdout), dict(
                provider=provider, loaded_path="unknown", version="unknown",
                matches_433bcdf="unknown"))

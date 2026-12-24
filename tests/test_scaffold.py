from pathlib import Path
import subprocess
import sys
import re
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1] / 'plugins/project-management'


class ScaffoldTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dest = Path(tmp.name).resolve() / 'Synthetic project'

    def run_cli(self, *options, lane='software', expected=0):
        result = subprocess.run([sys.executable, '-I', '-B', str(ROOT/'scripts/scaffold.py'),
                                 str(self.dest), '--name', 'Demo', '--goal', 'Verify a handoff',
                                 '--owner', 'Example', '--lane', lane, *options], capture_output=True)
        self.assertEqual(result.returncode, expected, result.stderr)

    def test_preview_create_and_resume(self):
        self.run_cli()
        self.assertFalse(self.dest.exists())
        self.run_cli('--write')
        for p in self.dest.rglob('*.md'):
            for link in re.findall(r'\]\(([^)]+)\)', p.read_text()):
                self.assertTrue((p.parent/link).is_file(), link)
        check = ROOT/'skills/resume-project/scripts/inspect_resume.py'
        report = subprocess.check_output([sys.executable, '-I', '-B', str(check), str(self.dest)])
        self.assertIn(b'Linear pending review', report)
        self.assertIn(b'Verify a handoff', report)

    def test_preserve_owner_files(self):
        self.run_cli('--write', lane='business')
        self.assertIn('ClickUp pending review', (self.dest/'sessions/CURRENT.md').read_text())
        self.run_cli('--write', expected=2)
        self.run_cli('--kit-only', '--write', lane='business')
        kit = self.dest/'docs/kits/business.md'
        kit.write_text('Owner change')
        self.run_cli('--kit-only', '--write', lane='business', expected=2)
        self.assertEqual(kit.read_text(), 'Owner change')

    def test_refuse_linked_kit_folder(self):
        self.dest.mkdir()
        (self.dest/'docs').symlink_to(self.dest.parent)
        self.run_cli('--kit-only', '--write', expected=2)
        self.assertFalse((self.dest.parent/'kits').exists())

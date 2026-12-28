import os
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
        self.env = dict(os.environ, HOME=tmp.name)
        self.dest = Path(tmp.name).resolve() / 'Synthetic project'

    def run_cli(self, *options, lane='software', expected=0):
        result = subprocess.run([sys.executable, '-I', '-B', str(ROOT/'scripts/scaffold.py'),
                                 str(self.dest), '--name', 'Demo', '--goal', 'Verify a handoff',
                                 '--owner', 'Example', '--lane', lane, *options], capture_output=True, env=self.env)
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

    def test_reuse_review_in_software_plan(self):
        self.run_cli('--guided', '--provider-review', '--write')
        plan = (self.dest/'docs/project-plan.md').read_text()
        self.assertEqual(plan.count('## Reuse review before architecture'), 1)
        for item in ('Search GitHub', 'License and upkeep', 'Custom build', 'synthetic test'):
            self.assertIn(item, plan)
        for skill in ('start-project', 'project-initialization'):
            self.assertIn('../../standards/reuse-review.md', (ROOT/'skills'/skill/'SKILL.md').read_text())

    def test_business_plan_stays_lightweight(self):
        self.run_cli('--write', lane='business')
        self.assertNotIn('Search GitHub', (self.dest/'docs/project-plan.md').read_text())

    def test_provider_review_is_opt_in(self):
        self.run_cli('--write')
        self.assertFalse((self.dest/'docs/provider-evaluation').exists())
        before = {p: p.read_bytes() for p in self.dest.rglob('*.md')}
        self.run_cli('--review-only')
        self.assertFalse((self.dest/'docs/provider-evaluation').exists())
        self.run_cli('--review-only', '--write')
        for path, content in before.items():
            self.assertEqual(path.read_bytes(), content)
        review = self.dest/'docs/provider-evaluation'
        score = review/'scorecards/template.md'
        score.write_text('Reviewed')
        self.run_cli('--review-only', '--write', expected=2)
        self.assertEqual(score.read_text(), 'Reviewed')

    def test_provider_review_new_project(self):
        self.run_cli('--provider-review', lane='business')
        self.assertFalse(self.dest.exists())
        self.run_cli('--provider-review', '--write', lane='business')
        review = self.dest/'docs/provider-evaluation'
        self.assertEqual(len(list(review.rglob('*.md'))), 6)
        self.assertIn('orientation-brief.md', (self.dest/'README.md').read_text())
        for path in self.dest.rglob('*.md'):
            for link in re.findall(r'\]\(([^)]+)\)', path.read_text()):
                self.assertTrue((path.parent/link).is_file(), link)

    def test_review_rejects_invalid_modes_and_links(self):
        self.run_cli('--review-only', '--write', expected=2)
        self.run_cli('--provider-review', '--kit-only', '--write', expected=2)
        self.dest.mkdir()
        (self.dest/'docs').symlink_to(self.dest.parent)
        self.run_cli('--review-only', '--write', expected=2)
        self.assertFalse((self.dest.parent/'provider-evaluation').exists())

    def test_skill_links_and_manifest_consistency(self):
        import json
        skills = list((ROOT/'skills').glob('*/SKILL.md'))
        self.assertEqual(len(skills), 10)
        for path in skills:
            for link in re.findall(r'\]\(([^)]+)\)', path.read_text()):
                self.assertTrue((path.parent/link).is_file(), link)
        versions = {json.loads(path.read_text())['version'] for path in
                    [ROOT/'plugin.json', ROOT/'.claude-plugin/plugin.json',
                     ROOT/'.codex-plugin/plugin.json']}
        self.assertEqual(len(versions), 1)

    def test_guided_preview_and_owner_preferences(self):
        options = ('--guided', '--working-style', 'hands-on', '--provider-review')
        self.run_cli(*options)
        self.assertFalse(self.dest.exists())
        self.run_cli(*options, '--write')
        files = list(self.dest.rglob('*.md'))
        self.assertEqual(len(files), 19)
        role = 'docs/agent-roles/project-initialization-lead.md'
        self.assertIn(role, (self.dest/'README.md').read_text())
        self.assertEqual((self.dest/role).read_bytes(),
                         (ROOT/'guided'/Path(role).name).read_bytes())
        charter = (self.dest/'docs/project-charter.md').read_text()
        self.assertIn('Hands-on', charter)
        self.assertIn('Draft 0.1', charter)
        before = {path: path.read_bytes() for path in files}
        self.run_cli(*options, '--write', expected=2)
        self.assertEqual(before, {path: path.read_bytes() for path in files})

    def test_guided_business_no_trials(self):
        self.run_cli('--guided', '--write', lane='business')
        self.assertIn('Pending.', (self.dest/'docs/project-charter.md').read_text())
        self.assertFalse((self.dest/'docs/provider-evaluation').exists())
        self.assertIn('ClickUp pending review', (self.dest/'sessions/CURRENT.md').read_text())

    def test_guided_rejects_incompatible_modes(self):
        self.run_cli('--working-style', 'mixed', '--write', expected=2)
        self.run_cli('--write')
        self.assertEqual(len(list(self.dest.rglob('*.md'))), 12)
        for mode in ('--kit-only', '--review-only'):
            self.run_cli('--guided', mode, '--write', expected=2)
        self.assertEqual(len(list(self.dest.rglob('*.md'))), 12)

    def test_initialization_covers_each_supporting_skill(self):
        guide = ROOT/'skills/project-initialization/SKILL.md'
        for skill in (ROOT/'skills').glob('*/SKILL.md'):
            if skill != guide:
                self.assertIn(f'../{skill.parent.name}/SKILL.md', guide.read_text())

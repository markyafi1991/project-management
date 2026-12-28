import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1] / "plugins/project-management/scripts"


class PrivateProjects(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.project = self.home / "project"
        self.project.mkdir()
        config = self.home / ".config/project-management"
        config.mkdir(parents=True)
        (config / "require-private-github").touch()
        self.env = dict(os.environ, HOME=str(self.home), PATH=f"{self.home}:{os.environ['PATH']}")
        fake = self.home / "gh"
        fake.write_text("""#!/bin/sh
case "$4" in
 repos/demo/sample) echo "{\\"private\\":${PRIVATE-true},\\"visibility\\":\\"${VIS-private}\\",\\"full_name\\":\\"demo/sample\\"}" ;;
 repos/demo/sample/branches) echo "${BRANCHES-[]}" ;;
 repos/demo/sample/branches/main) echo "{\\"commit\\":{\\"sha\\":\\"$SHA\\"}}" ;;
 *) exit 1 ;;
esac
""")
        fake.chmod(0o700)

    def call(self, *args, ok=True):
        r = subprocess.run(args, cwd=self.project, env=self.env, text=True, capture_output=True)
        self.assertEqual(r.returncode, 0 if ok else 2, r.stderr)
        return r.stdout.strip()

    def git(self, *args):
        return self.call("git", *args)

    def clone(self):
        self.git("init", "-b", "main")
        self.git("remote", "add", "origin", "git@github.com:demo/sample.git")

    def scaffold(self, *args, lane="software", ok=True):
        self.call(sys.executable, "-IB", ROOT/"scaffold.py", self.project, "--lane", lane,
                  "--goal", "test", "--owner", "example", "--name", "test", *args, ok=ok)

    def check(self, mode="verify", ok=True):
        return self.call(sys.executable, "-IB", ROOT/"github_first.py", mode, self.project, ok=ok)

    def test_both_lanes(self):
        self.assertEqual(self.check("policy"), "required")
        for lane in ("business", "software"):
            self.scaffold("--write", lane=lane, ok=False)
        self.clone()
        self.scaffold()
        self.assertEqual(list(self.project.iterdir()), [self.project/".git"])
        self.scaffold("--write", lane="business")
        self.assertIn("Private GitHub required", (self.project/"AGENTS.md").read_text())
        self.assertEqual((self.project/".github-first").read_text().strip(), "demo/sample")
        self.assertTrue((self.project/".gitignore").exists())
        self.check(ok=False)
        self.git("add", ".")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-m", "test")
        self.env["SHA"] = "0"*40
        self.check(ok=False)
        self.env["SHA"] = self.git("rev-parse", "HEAD")
        self.assertIn(self.env["SHA"], self.check())
        (self.project/"extra").touch()
        self.check(ok=False)
        self.scaffold("--write", ok=False)

    def test_public_exception(self):
        self.clone()
        self.env.update(VIS="public", PRIVATE="false")
        allow = self.home / ".config/project-management/public-repositories"
        allow.write_text("other/sample\n")
        self.scaffold("--write", ok=False)
        allow.write_text("demo/sample\n")
        self.scaffold("--guided", "--provider-review", "--write")
        self.assertTrue((self.project/".private/sessions/CURRENT.md").is_file())
        self.git("add", ".")
        self.assertEqual(set(self.git("ls-files").splitlines()), {".github-first", ".github-public", ".gitignore"})
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-m", "test")
        self.env["SHA"] = self.git("rev-parse", "HEAD")
        self.assertIn("public", self.check())
        self.git("add", "-f", ".private/sessions/CURRENT.md")
        self.check("identity", ok=False)

    def checkpoint(self, ordinal=0, parent=None):
        tree = self.git("write-tree")
        args = ["-p", parent] if parent else []
        commit = self.git("-c", "user.name=Test", "-c", "user.email=test@example.org",
                          "commit-tree", tree, *args, "-m", f"checkpoint {ordinal}")
        ref = f"refs/t3/orchestration-v2/checkpoints/test_thread-1/ordinal/{ordinal}"
        self.git("update-ref", ref, commit)
        return commit

    def test_empty_t3_checkpoints(self):
        self.clone()
        self.checkpoint()
        self.checkpoint(1)
        refs = self.git("for-each-ref")
        self.scaffold()  # private origin
        self.env.update(VIS="public", PRIVATE="false")
        self.scaffold(ok=False)  # no exception
        (self.home / ".config/project-management/public-repositories").write_text("demo/sample\n")
        self.assertIn("public origin", self.check("identity"))
        self.check("setup")
        self.check("verify", ok=False)  # no published commit
        self.scaffold("--guided", "--provider-review")
        self.assertEqual(list(self.project.iterdir()), [self.project / ".git"])
        self.assertEqual(self.git("for-each-ref"), refs)
        self.env["BRANCHES"] = '[{"name":"main"}]'
        self.scaffold(ok=False)
        del self.env["BRANCHES"]
        (self.project / "existing").touch()
        self.scaffold(ok=False)

    def test_t3_nonempty_tree(self):
        self.clone()
        self.checkpoint()
        path = self.project / "existing"
        path.touch()
        self.git("add", "existing")
        self.checkpoint(1)
        self.git("rm", "-f", "existing")
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.scaffold("--write", ok=False)
        self.assertFalse((self.project / "README.md").exists())

    def test_t3_parented_empty_commit(self):
        self.clone()
        self.checkpoint(1, parent=self.checkpoint())
        self.check("setup", ok=False)

    def test_t3_symbolic_checkpoint(self):
        self.clone()
        self.checkpoint()
        prefix = "refs/t3/orchestration-v2/checkpoints/test_thread-1/ordinal/"
        self.git("symbolic-ref", prefix + "1", prefix + "0")
        self.check("setup", ok=False)

    def test_t3_public_history_still_checked(self):
        self.clone()
        self.checkpoint()
        self.env.update(VIS="public", PRIVATE="false")
        (self.home / ".config/project-management/public-repositories").write_text("demo/sample\n")
        self.scaffold("--guided", "--write")
        self.git("add", ".")
        commit = ("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-m")
        self.git(*commit, "initial")
        self.env["SHA"] = self.git("rev-parse", "HEAD")
        self.check()
        self.git("add", "-f", ".private/sessions/CURRENT.md")
        self.git(*commit, "private record")
        self.git("rm", "--cached", ".private/sessions/CURRENT.md")
        self.git(*commit, "remove from index")
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.check("identity", ok=False)

    def test_t3_other_refs(self):
        self.clone()
        commit = self.checkpoint()
        for ref in ("refs/heads/main", "refs/tags/empty", "refs/t3/other",
                    "refs/t3/orchestration-v2/checkpoints/test/ordinal/not-a-number"):
            with self.subTest(ref=ref):
                self.git("update-ref", ref, commit)
                self.check("setup", ok=False)
                self.git("update-ref", "-d", ref)
        self.git("update-ref", "refs/t3/orchestration-v2/checkpoints/test/ordinal/2",
                 self.git("write-tree"))
        self.check("setup", ok=False)

    def test_refusals(self):
        self.clone()
        self.env["VIS"] = "public"
        self.scaffold("--write", ok=False)
        self.env["VIS"] = "private"
        self.env["BRANCHES"] = "[{}]"
        self.scaffold("--write", ok=False)
        del self.env["BRANCHES"]
        self.git("remote", "set-url", "--push", "origin", "git@github.com:demo/other.git")
        self.scaffold("--write", ok=False)
        self.assertFalse((self.project/"README.md").exists())

"""Check GitHub before setup, at resume and after a reviewed push."""
import argparse
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import quote


def required():
    path = Path.home() / ".config/project-management/require-private-github"
    try:
        path.lstat()
    except FileNotFoundError:
        return False
    return True


def run(root, *cmd):
    try:
        proc = subprocess.run(cmd, cwd=root, text=True, capture_output=True, timeout=30,
                              stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        raise ValueError(f"Cannot run {cmd[0]}. Check installation and connectivity.") from None
    if proc.returncode:
        raise ValueError(f"{cmd[0]} {cmd[1]} failed. Check the clone, access and gh auth status.")
    return proc.stdout.strip()


def public_allowed(repo):
    path = Path.home() / ".config/project-management/public-repositories"
    try:
        return repo.lower() in {line.strip().lower() for line in path.read_text().splitlines()}
    except FileNotFoundError:
        return False


def has_project_refs(git):
    """T3 can checkpoint an unborn branch before the first project file exists."""
    refs = git("for-each-ref", "--format=%(refname) %(objecttype)|%(tree)|%(parent)|%(symref)")
    if not refs:
        return False
    # Use the repository's object format. run() supplies an empty stdin, without -w.
    empty_tree = git("hash-object", "-t", "tree", "--stdin")
    for line in refs.splitlines():
        name, _, metadata = line.partition(" ")
        if not re.fullmatch(r"refs/t3/orchestration-v2/checkpoints/[A-Za-z0-9_-]+/ordinal/[0-9]+", name):
            return True
        if metadata != f"commit|{empty_tree}||":
            return True
    return False


def inspect(root, mode):
    root = root.resolve()
    def git(*args):
        return run(root, "git", *args)

    def api(suffix):
        return json.loads(run(root, "gh", "api", "--hostname", "github.com",
                              f"repos/{repo}{suffix}"))

    if not (root / ".git").exists() or git("rev-parse", "--show-toplevel") != str(root):
        raise ValueError("Clone an approved GitHub repository and use its root.")
    url = git("remote", "get-url", "--all", "origin")
    match = re.fullmatch(r"(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)"
                         r"([\w-]+/[\w.-]+?)(?:\.git)?/?", url, re.ASCII)
    if not match or git("remote", "get-url", "--push", "--all", "origin") != url:
        raise ValueError("Require one matching GitHub fetch and push URL for origin.")
    repo = match[1]
    if repo.split("/")[1] in {".", ".."}:
        raise ValueError("Invalid repository name.")
    info = api("")
    public = public_allowed(repo)
    visibility = "public" if public else "private"
    if (not isinstance(info, dict) or info.get("private") is not (visibility == "private")
            or info.get("visibility") != visibility or info.get("archived")
            or str(info.get("full_name")).lower() != repo.lower()):
        raise ValueError(f"GitHub must confirm the exact {visibility}, unarchived repository.")
    branch = git("symbolic-ref", "--short", "HEAD")
    marker = root / ".github-first"
    if marker.is_symlink() or (marker.exists() and marker.read_text().strip().lower() != repo.lower()):
        raise ValueError("Project repository changed. Check ownership.")
    if public:
        if marker.exists() and not (root / ".github-public").is_file():
            raise ValueError("Do not expose private project history. Use a fresh public clone.")
        restricted = (".private", "sessions", "AGENTS.md", "CLAUDE.md", "docs/provider-evaluation")
        if git("ls-files", "--", *restricted) or (has_project_refs(git) and
                git("log", "-1", "--format=%H", "HEAD", "--", *restricted)):
            raise ValueError("Private records in the public index or history. Stop before pushing.")
    if mode == "identity":
        return f"{visibility} origin {repo} on {branch}. Sync unchecked."
    if git("status", "--porcelain", "--untracked-files=all"):
        raise ValueError("Local changes present. Review before claiming sync.")
    if mode == "setup":
        if has_project_refs(git) or api("/branches") != []:
            raise ValueError("Expected an empty clone and no remote branches. Resume existing work.")
        return repo, public
    head = git("rev-parse", "--verify", "HEAD")
    remote = api("/branches/" + quote(branch, safe=""))
    if not isinstance(remote, dict) or remote.get("commit", {}).get("sha") != head:
        raise ValueError("GitHub branch differs from local HEAD. Reconcile before continuing.")
    if marker.exists():
        needed = [".github-public", ".gitignore"] if public else ["AGENTS.md", "sessions/CURRENT.md"]
        git("ls-files", "--error-unmatch", ".github-first", *needed)
    return f"Verified {visibility} GitHub sync {repo} {branch} {head}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("policy", "setup", "identity", "verify"))
    parser.add_argument("root", nargs="?", type=Path, default=Path.cwd())
    args = parser.parse_args()
    try:
        print(("required" if required() else "optional") if args.mode == "policy"
              else inspect(args.root, args.mode))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))

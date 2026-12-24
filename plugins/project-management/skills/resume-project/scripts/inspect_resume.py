"""Inspect a standard checkpoint and compare independent observations without writes."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "start-project/scripts"))
from project_checkpoint import ASSET, validate


def git(root, *args):
    return subprocess.run(
        ["git", "--no-optional-locks", "-c", "core.fsmonitor=false", "-C", str(root), *args],
        check=True, timeout=15, capture_output=True, text=True,
    ).stdout.strip()


def inspect(a):
    root = Path(a.project)
    if root.is_symlink() or not root.is_dir():
        raise ValueError("Expected a project directory")
    root = root.resolve()
    folder = root / "sessions"
    record = folder / "CURRENT.md"
    gaps, conflicts = [], []
    result = {"gaps": gaps, "conflicts": conflicts, "tracker": a.tracker,
              "verification": a.verification, "authority": "No authority conferred"}
    if folder.is_symlink() or record.is_symlink():
        raise ValueError("Refusing symlink checkpoint location")
    if (folder / ".CURRENT.lock").exists():
        conflicts.append("Checkpoint lock present. Check active writer before proceeding.")
    if not record.is_file():
        gaps.append("No standard checkpoint. Check the project home or authorized snapshot.")
    else:
        raw = record.read_bytes()
        fingerprint = hashlib.sha256(raw).hexdigest()
        result["sha256"] = fingerprint
        if a.expected and a.expected != fingerprint:
            conflicts.append("Checkpoint differs from supplied fingerprint. Reconcile changes.")
        try:
            body = raw.decode()
            result["revision"] = validate(body)
            fields = dict(line[2:].split(" — ", 1) for line in body.splitlines()
                          if line.startswith("- ") and " — " in line)
            labels = [line[2:].split(" — ", 1)[0] for line in
                      ASSET.read_text(encoding="utf-8").splitlines() if line.startswith("- ")]
            fields = {label: fields[label] for label in labels}
            result["checkpoint_claims"] = fields
            if fields["Transfer status"].lower() != "verified":
                gaps.append("Transfer requires review.")
            if any(v.lower().startswith("unknown") for v in fields.values()):
                gaps.append("Checkpoint contains unknown fields.")
        except ValueError:
            gaps.append("Nonstandard or incomplete checkpoint. Review manually.")
    if a.git:
        try:
            if Path(git(root, "rev-parse", "--show-toplevel")).resolve() != root:
                raise ValueError("Use the exact repository root for --git")
            head = git(root, "rev-parse", "--verify", "HEAD")
            result["head"] = head
            result["branch"] = git(root, "branch", "--show-current") or "detached"
            result["local_changes"] = bool(git(root, "status", "--porcelain=v1",
                                               "--untracked-files=normal", "--ignore-submodules=none"))
            if result["local_changes"]:
                gaps.append("Local changes present. Preserve edits and check their ownership.")
            if not a.tested_revision:
                gaps.append("Tested commit unknown.")
            elif a.tested_revision != head:
                conflicts.append("Tested revision differs from HEAD.")
        except (OSError, subprocess.SubprocessError):
            gaps.append("Git evidence unavailable or HEAD missing.")
    if a.tracker == "unknown":
        gaps.append("Tracker unverified. Check assignment and latest updates.")
    if a.verification == "unknown":
        gaps.append("Completion unverified. Check artifact evidence.")
    if a.verification == "failed":
        conflicts.append("Tracker says done but verification failed." if a.tracker == "done"
                         else "Verification failed. Review evidence before continuing.")
    if a.pending_write:
        conflicts.append("Read back pending operation before any retry.")
    if a.active_writer:
        conflicts.append("Confirm transfer with active writer.")
    result["screening"] = "blocked" if conflicts else "partial" if gaps else "manual review required"
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("project")
    p.add_argument("--expected", help="SHA256 from the handoff")
    p.add_argument("--git", action="store_true", help="Inspect trusted repository root")
    p.add_argument("--tested-revision", help="Full tested commit ID, requires --git")
    p.add_argument("--tracker", choices=["unknown", "open", "done", "inapplicable"], default="unknown")
    p.add_argument("--verification", choices=["unknown", "passed", "failed"], default="unknown")
    p.add_argument("--active-writer", action="store_true")
    p.add_argument("--pending-write", action="store_true")
    args = p.parse_args()
    if args.tested_revision and not args.git:
        p.error("--tested-revision requires --git")
    try:
        print(json.dumps(inspect(args), indent=2, ensure_ascii=False))
    except (OSError, ValueError) as exc:
        p.error(str(exc))

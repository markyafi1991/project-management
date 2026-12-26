"""Verify a marketplace before switching, or report a provider's observed plugin."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys

BASE = "433bcdf7c67d52988763bd2726a0d02d868314df"
PLUGIN = Path("plugins/project-management")
ID = "project-management@project-tools"
MANIFESTS = ("plugin.json", ".claude-plugin/plugin.json", ".codex-plugin/plugin.json")
CATALOGS = (".claude-plugin/marketplace.json", ".agents/plugins/marketplace.json")
PLUGIN_SHA = "c760930ab9f3c8b0778129fcdba4c81b0eed76118b6f505650c65bc143025d0d"
MARKET_SHA = "93851188824fe451b4271189d5a0bafa1524c2438661ed2d6b2f13d1b389a206"


def entries(root):
    """Walk a physical export, refusing links and nested checkout metadata."""
    if not root.is_dir() or root.absolute() != root.resolve():
        raise ValueError("missing or indirect directory")
    def fail(error):
        raise error

    for directory, folders, files in os.walk(root, onerror=fail):
        for name in folders + files:
            path = Path(directory) / name
            if name.casefold() == ".git":
                raise ValueError("Git metadata in snapshot")
            if path.is_symlink():
                raise ValueError("linked entry")
            if not path.is_dir() and (not path.is_file() or path.stat().st_nlink != 1):
                raise ValueError("expected independent regular files")
            yield path


def digest(root):
    """Hash relative names, executable bits and bytes."""
    records = []
    for path in entries(root):
        if path.is_file():
            records.append((path.relative_to(root).as_posix(), path.stat().st_mode & 0o111,
                            hashlib.sha256(path.read_bytes()).hexdigest()))
    return hashlib.sha256(json.dumps(sorted(records)).encode()).hexdigest()


def version(root):
    manifests = [json.loads((root / name).read_bytes()) for name in MANIFESTS]
    versions = {m["version"] for m in manifests}
    if len(versions) != 1 or any(m["name"] != PLUGIN.name for m in manifests):
        raise ValueError("inconsistent manifests")
    value = versions.pop()
    part = r"(?:0|[1-9][0-9]*)"
    if not isinstance(value, str) or not re.fullmatch(rf"{part}\.{part}\.{part}", value):
        raise ValueError("expected a three-part version")
    return value


def verify(baseline, candidate=None, expected=None):
    if digest(baseline) != MARKET_SHA:
        raise ValueError("modified baseline")
    if candidate is None and expected is None:
        return baseline
    if candidate is None or not expected:
        raise ValueError("candidate and independent checksum required")
    # Derive allowed directories from pinned files, never from empty folders.
    files = {p.relative_to(baseline) for p in entries(baseline) if p.is_file()}
    folders = {parent for f in files for parent in f.parents}
    for path in entries(candidate):
        if path.relative_to(candidate) not in (folders if path.is_dir() else files):
            raise ValueError("unexpected candidate entry")
        if path.is_file():
            files.remove(path.relative_to(candidate))
    if files:
        raise ValueError("incomplete candidate")
    if digest(candidate) != expected:
        raise ValueError("candidate checksum mismatch")
    if any((candidate / f).read_bytes() != (baseline / f).read_bytes() for f in CATALOGS):
        raise ValueError("marketplace source changed")
    if tuple(map(int, version(candidate / PLUGIN).split("."))) <= (0, 3, 0):
        raise ValueError("candidate must be newer than 0.3.0")
    return candidate


def loaded(provider, event):
    if provider == "claude":
        if event["type"] != "system" or event["subtype"] != "init":
            raise ValueError("expected startup evidence")
        plugin, = [p for p in event["plugins"] if p.get("source") == ID]
        return Path(plugin["path"]), plugin.get("version")
    workspace, = event["result"]["data"]
    roots = set()
    for skill in workspace["skills"]:
        if skill.get("pluginId") != ID or skill.get("enabled") is not True:
            continue
        path = Path(skill["path"])
        if (path.name != "SKILL.md" or path.parent.parent.name != "skills"
                or not path.is_file() or path != path.resolve()):
            raise ValueError("unexpected skill path")
        roots.add(path.parents[2])
    root, = roots
    return root, None


ERRORS = (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError, RuntimeError)


def status(provider, event):
    result = dict(provider=provider, loaded_path="unknown", version="unknown",
                  matches_433bcdf="unknown")
    try:
        root, reported = loaded(provider, event)
        if not root.is_absolute() or not root.is_dir() or root != root.resolve():
            return result
        matches = digest(root) == PLUGIN_SHA
        value = version(root)
        result["loaded_path"] = str(root)
        result["matches_433bcdf"] = matches
        if reported is None or reported == value:
            result["version"] = value
    except ERRORS:
        pass
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    check = commands.add_parser("verify")
    check.add_argument("baseline", type=Path)
    check.add_argument("--candidate", type=Path)
    check.add_argument("--sha256")
    commands.add_parser("digest").add_argument("directory", type=Path)
    commands.add_parser("status").add_argument("provider", choices=("claude", "codex"))
    args = parser.parse_args()
    if args.action == "status":
        try:
            event = json.load(sys.stdin)
        except ValueError:
            event = {}
        report = status(args.provider, event)
        print(json.dumps(report))
        return int("unknown" in report.values())
    try:
        if args.action == "digest":
            print(digest(args.directory))
        else:
            print(verify(args.baseline, args.candidate, args.sha256).resolve())
    except ERRORS as exc:
        print(f"Refused: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Create or update a private project's single Markdown checkpoint."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import os
from pathlib import Path
import re
from string import Template
import sys
import tempfile

ASSET = Path(__file__).resolve().parents[1] / "assets/CURRENT.md"


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def render(project, home, tracker, goal, author="start-project"):
    fields = dict(project=project, home=home, tracker=tracker, goal=goal, author=author)
    return Template(ASSET.read_text(encoding="utf-8")).substitute(
        revision=1, updated=now(), **{k: " ".join(v.split()) for k, v in fields.items()}
    )


def validate(body):
    if "\n## Resume here\n" not in body or not body.partition("\n## Resume here\n")[2].strip():
        raise ValueError("Missing resume instructions")
    for label in re.findall(r"^- (.+?) — ", ASSET.read_text(encoding="utf-8"), re.M):
        values = re.findall(r"^- " + re.escape(label) + r" — (.*)$", body, re.M)
        if len(values) != 1 or not values[0].strip():
            raise ValueError(f"Missing, blank or duplicate field: {label}")
    match = re.search(r"^- Revision — ([1-9][0-9]*)$", body, re.M)
    if not match:
        raise ValueError("Invalid revision")
    return int(match[1])


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def run(args):
    root = Path(args.project)
    if root.is_symlink() or not root.is_dir():
        raise ValueError("Use an existing, non-symlink project directory")
    folder = root.resolve() / "sessions"
    path = folder / "CURRENT.md"
    if folder.is_symlink() or path.is_symlink():
        raise ValueError("Refusing symlink checkpoint destination")
    if args.action == "init":
        if path.exists():
            raise FileExistsError(f"Existing checkpoint preserved: {path}")
        body = render(args.name or root.resolve().name, args.home, args.tracker, args.goal)
    else:
        if not path.is_file():
            raise ValueError("No regular checkpoint file")
        current = path.read_bytes()
        rev = validate(current.decode("utf-8"))
        expected = sha256(current).hexdigest()
        if args.action == "check":
            print(f"Structure only, revision {rev}, SHA256 {expected}")
            return
        if not args.expected or args.expected != expected:
            raise ValueError("Missing or stale --expected SHA256. Reconcile before updating.")
        body = sys.stdin.read()
        if validate(body) != rev:
            raise ValueError("Start from the current revision")
        for label, value in (("Revision", str(rev + 1)), ("Updated (UTC)", now())):
            body = re.sub(r"^- " + re.escape(label) + r" — .*$", f"- {label} — {value}", body, flags=re.M)
    validate(body)
    if not args.write:
        print(body)
        return
    folder.mkdir(mode=0o700, exist_ok=True)
    lock = folder / ".CURRENT.lock"
    staged = None
    with lock.open("x"):
        try:
            with tempfile.NamedTemporaryFile(dir=folder, delete=False) as tmp:
                staged = Path(tmp.name)
                tmp.write(body.encode("utf-8"))
                tmp.flush()
                os.fsync(tmp.fileno())
            if args.action == "init":
                os.link(staged, path)
            else:
                if path.is_symlink() or digest(path) != expected:
                    raise ValueError("Concurrent change. Reconcile before updating.")
                os.replace(staged, path)
            if path.read_bytes() != body.encode("utf-8"):
                raise ValueError("Read-back mismatch. Check saved state before retrying.")
            print(f"Verified local checkpoint {path} SHA256 {digest(path)}")
        finally:
            if staged is not None:
                staged.unlink(missing_ok=True)
            lock.unlink()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["init", "check", "update"])
    parser.add_argument("project")
    parser.add_argument("--name")
    parser.add_argument("--home", default="Project README and governing instructions")
    parser.add_argument("--tracker", default="Pending review")
    parser.add_argument("--goal", default="Confirm project scope")
    parser.add_argument("--expected", help="SHA256 from check, required for update via stdin")
    parser.add_argument("--write", action="store_true", help="Apply instead of preview")
    try:
        run(parser.parse_args())
    except (OSError, ValueError) as error:
        parser.error(str(error))

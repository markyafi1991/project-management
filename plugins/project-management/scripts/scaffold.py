"""Preview or create project records and optional kit checklists."""
import argparse
from pathlib import Path
import sys
from string import Template

ROOT = Path(__file__).resolve().parents[1]
START = ROOT / "skills/start-project"
sys.path.insert(0, str(START / "scripts"))
from project_checkpoint import render, validate

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("destination", type=Path)
p.add_argument("--lane", choices=["software", "business"], required=True)
p.add_argument("--name")
p.add_argument("--goal")
p.add_argument("--owner")
p.add_argument("--kit-only", action="store_true")
p.add_argument("--write", action="store_true")
args = p.parse_args()
dest = args.destination.absolute()
if ".." in dest.parts or any(x.is_symlink() for x in [dest, *dest.parents]):
    p.error("Use a direct absolute path with no symlinks or parent traversal")
if args.kit_only:
    if not dest.is_dir():
        p.error("Select an existing project")
    files = {Path("docs/kits") / (args.lane + ".md"):
             (ROOT / "kits" / args.lane / "checklist.md").read_text(encoding="utf8")}
else:
    if dest.exists() and (not dest.is_dir() or any(dest.iterdir())):
        p.error("Use a new or empty private project folder")
    values = dict(project=args.name, goal=args.goal, owner=args.owner, lane=args.lane)
    if any(not v or not v.strip() or len(v.splitlines()) != 1 or "|" in v for v in values.values()):
        p.error("Supply single-line --name, --goal and --owner without pipes")
    templates = ROOT / "templates"
    files = {f.relative_to(templates): Template(f.read_text(encoding="utf8")).substitute(values)
             for f in templates.rglob("*.md")}
    files[Path("docs/project-management.md")] = (ROOT / "standards/project-management.md").read_text()
    procedure = (START / "references/continuity.md").read_text()
    procedure = procedure.split("## Local helper")[0] + "## Transfer" + procedure.split("## Transfer")[1]
    files[Path("docs/continuity.md")] = procedure.replace("../assets/CURRENT.md", "../sessions/CURRENT.md").replace("../assets/HANDOFF.md", "handoff-template.md")
    files[Path("docs/handoff-template.md")] = (START / "assets/HANDOFF.md").read_text()
    tracker = "Linear" if args.lane == "software" else "ClickUp"
    record = render(args.name, "[Project home](../README.md)", tracker + " pending review", args.goal)
    validate(record)
    files[Path("sessions/CURRENT.md")] = record
for rel in files:
    out = dest / rel
    if out.exists() or out.is_symlink() or any(x.is_symlink() or (x.exists() and not x.is_dir()) for x in out.parents):
        p.error(f"Unsafe destination or existing file: {out}")
    print(out)
if args.write:
    for rel, content in files.items():
        out = dest / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("x", encoding="utf8") as stream:
            stream.write(content)
        if out.read_text(encoding="utf8") != content:
            p.error(f"Verify saved state before continuing: {out}")
print("Verified local files" if args.write else "Preview only")

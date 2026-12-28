"""Preview or create project records and optional kit checklists."""
import argparse
from pathlib import Path
import sys
from string import Template

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import github_first
START = ROOT / "skills/start-project"
sys.path.insert(0, str(START / "scripts"))
from project_checkpoint import render, validate

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("destination", type=Path)
p.add_argument("--lane", choices=["software", "business"], required=True)
p.add_argument("--name")
p.add_argument("--goal")
p.add_argument("--owner")
mode = p.add_mutually_exclusive_group()
mode.add_argument("--kit-only", action="store_true")
mode.add_argument("--provider-review", action="store_true", help="Include optional provider trials in a new project")
mode.add_argument("--review-only", action="store_true", help="Add only the trial records to an existing project")
p.add_argument("--guided", action="store_true", help="Include the temporary setup role and working agreement")
p.add_argument("--working-style", choices=("hands-on", "delegated", "mixed"),
               help="Record the owner's chosen setup style with --guided")
p.add_argument("--write", action="store_true")
args = p.parse_args()
if args.guided and (args.kit_only or args.review_only):
    p.error("--guided applies only to new projects")
if args.working_style and not args.guided:
    p.error("--working-style requires --guided")
dest = args.destination.absolute()
if ".." in dest.parts or any(x.is_symlink() for x in [dest, *dest.parents]):
    p.error("Use a direct absolute path with no symlinks or parent traversal")
public = False
files = {}
if (args.review_only or args.kit_only) and (dest / ".github-public").exists():
    p.error("Run this helper in the local .private project home.")
if args.review_only:
    if not dest.is_dir():
        p.error("Select an existing private project")
elif args.kit_only:
    if not dest.is_dir():
        p.error("Select an existing project")
    files = {Path("docs/kits") / (args.lane + ".md"):
             (ROOT / "kits" / args.lane / "checklist.md").read_text(encoding="utf8")}
else:
    repo = None
    try:
        if github_first.required():
            repo, public = github_first.inspect(dest, "setup")
            print(f"Verified GitHub origin {repo}. Initial push required after review.")
    except (ValueError, OSError) as exc:
        p.error(str(exc))
    if dest.exists() and (not dest.is_dir() or any(
            not (repo and x.name == ".git" and x.is_dir() and not x.is_symlink())
            for x in dest.iterdir())):
        p.error("Use a new or empty private project folder")
    values = dict(project=args.name, goal=args.goal, owner=args.owner, lane=args.lane)
    if any(not v or not v.strip() or len(v.splitlines()) != 1 or "|" in v for v in values.values()):
        p.error("Supply single-line --name, --goal and --owner without pipes")
    templates = ROOT / "templates"
    files = {f.relative_to(templates): Template(f.read_text(encoding="utf8")).substitute(values)
             for f in templates.rglob("*.md")}
    files[Path("docs/project-management.md")] = (ROOT / "standards/project-management.md").read_text()
    if args.lane == "software":
        files[Path("docs/project-plan.md")] += "\n## Reuse review before architecture\n\n" + (
            ROOT / "standards/reuse-review.md"
        ).read_text(encoding="utf8").split("\n", 1)[1].lstrip() + (
            "\n### Findings · Pending\n\nSearch date, terms, existing assets and constraints — pending\n\n"
            "| Candidate and revision | Fit and gaps | License and upkeep | Data access and exit cost | Decision |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| Custom build | Pending | Pending | Pending | Pending |\n\n"
            "Recommendation, smallest synthetic test and remaining checks — pending\n"
        )
    procedure = (START / "references/continuity.md").read_text()
    procedure = procedure.split("## Local helper")[0] + "## Transfer" + procedure.split("## Transfer")[1]
    files[Path("docs/continuity.md")] = procedure.replace("../assets/CURRENT.md", "../sessions/CURRENT.md").replace("../assets/HANDOFF.md", "handoff-template.md")
    files[Path("docs/handoff-template.md")] = (START / "assets/HANDOFF.md").read_text()
    tracker = "Linear" if args.lane == "software" else "ClickUp"
    record = render(args.name, "[Project home](../README.md)", tracker + " pending review", args.goal)
    validate(record)
    files[Path("sessions/CURRENT.md")] = record
    if repo:
        files[Path(".github-first")] = repo + "\n"
        files[Path(".gitignore")] = (ROOT / "standards/github.ignore").read_text()
        files[Path("AGENTS.md")] += (ROOT / "standards/github-first.md").read_text()
if args.guided:
    role = Path("docs/agent-roles/project-initialization-lead.md")
    files[role] = (ROOT / "guided" / role.name).read_text(encoding="utf8")
    style = {
        None: "Pending. Explain the next step and confirm who will perform it.",
        "hands-on": "Hands-on. The owner performs each action. Explain why and wait for confirmation.",
        "delegated": "Delegated. Execute only authorized work and verify the result.",
        "mixed": "Mixed. Agree who owns each action before proceeding.",
    }[args.working_style]
    files[Path("README.md")] += (
        f"\n## Guided setup\n\nRead the [temporary initialization role]({role.as_posix()}). "
        "Resume from the first unresolved decision.\n"
    )
    files[Path("docs/project-charter.md")] += f"\n## Setup preferences\n\n{style}\n"
if args.provider_review or args.review_only:
    source = ROOT / "review"
    folder = Path("docs/provider-evaluation")
    if (dest / folder).exists() or (dest / folder).is_symlink():
        p.error("Existing evaluation records must be reconciled manually")
    for item in sorted(source.rglob("*.md")):
        files[folder / item.relative_to(source)] = item.read_text(encoding="utf8")
    if args.provider_review:
        files[Path("README.md")] += "\n## Provider selection\n\nStart with the [orientation brief](docs/provider-evaluation/orientation-brief.md).\n"
if public:
    # Keep all intake data, including the name and goal, outside the public files.
    ignore = files.pop(Path(".gitignore"))
    marker = files.pop(Path(".github-first"))
    files[Path("AGENTS.md")] = (ROOT / "templates/AGENTS.md").read_text() + (
        "\nPublic origin. Keep this entire local project home outside version control.\n"
    )
    files = {Path(".private") / key: value for key, value in files.items()}
    files[Path(".gitignore")] = ignore + "\n/.private/\n/AGENTS.md\n/CLAUDE.md\n/sessions/\n/docs/provider-evaluation/\n"
    files[Path(".github-first")] = marker
    files[Path(".github-public")] = "Public repository. Keep operational records local under .private/.\n"
    files[Path("AGENTS.md")] = (
        "Read .private/AGENTS.md and .private/sessions/CURRENT.md locally. "
        "Only publish reviewed public deliverables within approved scope. "
        "Run github_first.py identity at the clone root before pushing and verify after. "
        "Never force-add ignored records or push private history.\n"
    )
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

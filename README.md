# Project Management · v0.3.4

Use **Codex or Claude Code** to start a project, record decisions and hand work to
a different agent. The next agent can resume from ordinary Markdown files without
the original chat or the plugin.

[MIT license](LICENSE) · [Project standard](plugins/project-management/standards/project-management.md)


## Guided setup

In a fresh project, ask the plugin to run project-initialization. For example:

> Act as my temporary Project Initialization Lead. Walk me through one step at a
> time and let me do the work. Preview the structure first. I want to compare
> providers before appointing a coordinator.

The guide asks only for missing decisions. It preserves existing assets, separates
draft creation from acceptance and hands control back to the owner or appointed
coordinator. A solo project can skip selection. Use start-project for intake only.

To preview locally from the repository root with a new private destination:

~~~sh
python3 -I -B plugins/project-management/scripts/scaffold.py "$HOME/GuidedDemo" --name Demo --owner Example \
  --goal "Validate one small deliverable" --lane software --guided --working-style hands-on
~~~

Add --provider-review for optional trial records. Use mixed or delegated instead
of hands-on as needed. The preview writes nothing. Add --write only when approved.
For a project already in progress, resume from existing records without scaffolding.

## Ten workflows

| Workflow | Result |
| --- | --- |
| project-initialization | Guide discovery, staged approvals, optional team selection and handoff |
| start-project | Clarify owner, objective, delivery lane and approval boundaries |
| project-scaffold | Preview and create a charter, plan, status, decision log, role, instructions and checkpoint |
| project-kit | Add a software or business delivery checklist |
| provider-orientation | Agree on roles, configurations, identical prompts and evaluation criteria |
| provider-evaluation | Independently score evidence and compare finalists on role-specific tasks |
| provider-appointment | Record owner decisions and review provisional appointments at milestones |
| project-sync | Compare authorized GitHub and tracker evidence and propose corrections |
| session-handoff | Verify progress and prepare a checkpoint or transfer snapshot |
| resume-project | Inspect the checkpoint and report unresolved decisions without editing |

## Install a fixed copy

Follow [Plugin snapshots](docs/plugin-snapshots.md) to export and verify v0.3.0,
install it, identify the loaded copy, upgrade or restore. Keep the verified
marketplace directory separate from development. Claude Code can read local
plugins directly from a checkout, and reinstalling in Codex can copy changes
even when the version stays the same.

In a fresh session, ask “Use the Project Management plugin to start a software
project. Preview the structure before writing.” In Claude Code you can also
invoke /project-management:start-project. Select the plugin namespace explicitly
if a similarly named skill exists.

## Try a local preview

From the repository root with Python 3.10+ and an empty or new private destination:

~~~sh
python3 -I -B plugins/project-management/scripts/scaffold.py "$HOME/ProjectDemo" \
  --lane software --owner Example --name Demo --goal "Verify a provider switch"
~~~

Add --write to create the files. Use a physical path without symlinks. Inspect README.md
and sessions/CURRENT.md. Fill in decisions and acceptance criteria before delivery.
Ask a fresh agent to open the README, compare the checkpoint with available evidence,
and report the next safe action without editing. Use a private home for operational
records if the project source is public.

## Optional provider comparison

During start-project, choose whether to run a comparison. The owner may defer it,
skip it, or appoint directly. For a new project add --provider-review to the scaffold
preview. For an existing private project preview only the six evaluation templates
from the repository root.

~~~sh
python3 -I -B plugins/project-management/scripts/scaffold.py "$PROJECT" --lane software --review-only
~~~

Use the project's absolute private path and actual lane. Add --write after approval.
Existing review folders are preserved. Keep the identity key private and give reviewers
only sanitized evidence. The helper creates local records. It does not run providers,
send prompts, score responses automatically or grant permissions.

1. Use provider-orientation to freeze the common prompt, independent reviewer and
   rubric. Run identical trials in separate threads for every selected configuration.
2. Use provider-evaluation to shortlist candidates and run a separate work sample for
   each role. Keep unavailable runs, ties and evidence gaps visible.
3. Use provider-appointment to capture the owner's decision, limits and review date.
   Reassess the appointment against actual work at the agreed milestone.

## Boundaries

The default helpers are local. Tracker reconciliation is agent-guided and requires
separately configured access. There is no scheduled sync, hosted service or bundled
credential. Preview changes and verify the audience of connected tools before posting.
Keep each task in one approved tracker. No plugin installation confers project permissions.
This standalone edition contains generic checklists and omits organization-specific systems.

## Verify

The snapshot tests require Git history containing commit `433bcdf`.

~~~sh
python3 -B -m unittest discover -s tests
claude plugin validate plugins/project-management
claude plugin validate .claude-plugin/marketplace.json
~~~

## Require private GitHub for new projects

Run `mkdir -p ~/.config/project-management` then
`touch ~/.config/project-management/require-private-github` to enable for both
lanes. Start in an empty private GitHub clone. Git and authenticated gh are
required. The scaffold queries GitHub and adds a repository marker, ignore
rules and agent instructions. Commit and push are agent actions under owner
authority. See the [verification workflow](plugins/project-management/standards/github-workflow.md).

For public projects list the exact GitHub owner/repository on its own line in ~/.config/project-management/public-repositories. Private remains the default. Operational files for public projects stay local in .private/.

## Before choosing an architecture

Software intake includes a [reuse review](plugins/project-management/standards/reuse-review.md). Compare existing projects, libraries and design references against a custom build. The software plan records the evidence and proposed test.

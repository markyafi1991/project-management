# Project Management

Run ten project workflows from Codex or Claude Code. Start with start-project for intake and project-scaffold for an empty private workspace. Use project-kit for a delivery checklist and project-sync for an evidence-based tracker review. Use session-handoff before a switch and resume-project to recover context in a fresh session.

Python 3.10 or newer runs the local helpers without third-party libraries. Git is required in private GitHub mode. External reconciliation uses separately authorized host connectors. No background services, credentials or automatic posting are included. See standards/project-management.md for operating rules.

For Claude Code, use the marketplace command below.

    /plugin install project-management --marketplace markyafi1991/project-management

See the [project repository](https://github.com/markyafi1991/project-management) for Codex installation and a local preview. Distributed under the [MIT license](LICENSE).


## Guided setup

In a fresh project, ask the plugin to run project-initialization. For example:

> Act as my temporary Project Initialization Lead. Walk me through one step at a
> time and let me do the work. Preview the structure first. I want to compare
> providers before appointing a coordinator.

The guide asks only for missing decisions. It preserves existing assets, separates
draft creation from acceptance and hands control back to the owner or appointed
coordinator. A solo project can skip selection. Use start-project for intake only.

To preview locally from the plugin directory with a new private destination:

~~~sh
python3 -I -B scripts/scaffold.py "$HOME/GuidedDemo" --name Demo --owner Example \
  --goal "Validate one small deliverable" --lane software --guided --working-style hands-on
~~~

Add --provider-review for optional trial records. Use mixed or delegated instead
of hands-on as needed. The preview writes nothing. Add --write only when approved.
For a project already in progress, resume from existing records without scaffolding.

## Optional provider comparison

During start-project, choose whether to run a comparison. The owner may defer it,
skip it, or appoint directly. For a new project add --provider-review to the scaffold
preview. For an existing private project preview only the six evaluation templates
from the plugin root.

~~~sh
python3 -I -B scripts/scaffold.py "$PROJECT" --lane software --review-only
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

## Require private GitHub for new projects

Run `mkdir -p ~/.config/project-management` then
`touch ~/.config/project-management/require-private-github` to enable for both
lanes. Start in an empty private GitHub clone. Git and authenticated gh are
required. The scaffold queries GitHub and adds a repository marker, ignore
rules and agent instructions. Commit and push are agent actions under owner
authority. See the [verification workflow](standards/github-workflow.md).

For public projects list the exact GitHub owner/repository on its own line in ~/.config/project-management/public-repositories. Private remains the default. Operational files for public projects stay local in .private/.

## Before choosing an architecture

Software intake includes a [reuse review](standards/reuse-review.md). Compare existing projects, libraries and design references against a custom build. The software plan records the evidence and proposed test.

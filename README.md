# Project Management · v0.3.0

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

## Install from a local checkout

Use your existing checkout or clone the published branch once, then run the commands for your agent. Keep the checkout in place for the local marketplace.

~~~sh
git clone --depth 1 https://github.com/markyafi1991/project-management.git
cd project-management
~~~

### Codex

~~~sh
codex plugin marketplace add "$PWD"
codex plugin add project-management@project-tools
~~~

### Claude Code

~~~sh
claude plugin marketplace add "$PWD"
claude plugin install project-management@project-tools
~~~

Open a fresh session in the target workspace. Ask “Use the Project Management plugin
to start a software project. Preview the structure before writing.” In Claude Code
you can also invoke /project-management:start-project. If a similarly named skill exists,
select the plugin namespace explicitly.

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

The Python helpers are local. Tracker reconciliation is agent-guided and requires
separately configured access. There is no scheduled sync, hosted service or bundled
credential. Preview changes and verify the audience of connected tools before posting.
Keep each task in one approved tracker. No plugin installation confers project permissions.
This standalone edition contains generic checklists and omits organization-specific systems.

## Verify

~~~sh
python3 -B -m unittest discover -s tests
claude plugin validate plugins/project-management
claude plugin validate .claude-plugin/marketplace.json
~~~

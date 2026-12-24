# Project Management · v0.1.0

Use **Codex or Claude Code** to start a project, record decisions and hand work to
a different agent. The next agent can resume from ordinary Markdown files without
the original chat or the plugin.

[Download v0.1.0](https://github.com/markyafi1991/project-management/releases/tag/v0.1.0) · [MIT license](LICENSE) · [Project standard](plugins/project-management/standards/project-management.md)

## Six workflows

| Workflow | Result |
| --- | --- |
| start-project | Clarify owner, objective, delivery lane and approval boundaries |
| project-scaffold | Preview and create a charter, plan, status, decision log, role, instructions and checkpoint |
| project-kit | Add a software or business delivery checklist |
| project-sync | Compare authorized GitHub and tracker evidence and propose corrections |
| session-handoff | Verify progress and prepare a checkpoint or transfer snapshot |
| resume-project | Inspect the checkpoint and report unresolved decisions without editing |

## Install v0.1.0

Clone the release once, then run the commands for your agent. Keep the checkout in place for the local marketplace.

~~~sh
git clone --branch v0.1.0 --depth 1 https://github.com/markyafi1991/project-management.git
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

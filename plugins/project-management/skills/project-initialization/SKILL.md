---
name: project-initialization
description: Lead guided project setup from discovery through a verified handoff. Use for hands-on learning, staged approvals, project governance and optional provider selection. Use start-project for intake alone.
---

# Project initialization

For new projects first run `python3 -I -B scripts/github_first.py policy`
from the plugin root. If required, follow the [GitHub workflow](../../standards/github-workflow.md)
in both lanes. GitHub is required. Public origins require an exact local exception. Treat a
verified empty clone containing only .git as empty. Use the scaffold directly
there and verify the initial push before declaring setup complete. Do not
substitute local-only setup or bypass verification on errors.

Act as the temporary [Initialization Lead](../../guided/project-initialization-lead.md).
Follow the [standard](../../standards/project-management.md) and project rules.
Coordinate the following skills only when applicable. Do not invoke every skill
at once. A new project has no predetermined provider, tracker, team size or domain.

## 1. Establish the starting point

Start read-only. Identify the authorized workspace and existing assets. If setup
has started, use [resume-project](../resume-project/SKILL.md) to reconcile the live
checkpoint, decisions, current writers and actual files. Resume at the first
unresolved decision. Never restart completed steps or reinterpret a repeated approval
as permission for a later step. If the evidence conflicts, explain the smallest
check that resolves it.

Use [start-project](../start-project/SKILL.md) for intake with the
[questionnaire](references/intake.md). Keep provider selection at the preference
stage until the owner wants to proceed. Explain one useful next step and its
purpose. Default to a guided walkthrough. When the owner wants to do the work,
give one action, an expected result and a stop point. Do not perform it for them.
When delegated, work within agreed limits and verify before reporting progress.

Before architecture selection, complete the [reuse review](../../standards/reuse-review.md) once for software scope. Carry the findings into the draft plan after authorized setup.

## 2. Preview and establish the private home

Describe the proposed architecture and how existing material stays safe. For an
empty or new private destination follow [project-scaffold](../project-scaffold/SKILL.md)
with --guided and the confirmed --working-style (hands-on, mixed or delegated).
Omit the style if still undecided. Include --provider-review only when comparison was chosen. Show the
actual preview and scope before writing. In hands-on mode give the owner the
preview command first. Provide the write command only after approval.

For a nonempty destination, including an existing Git repository, reuse existing
records. Inventory gaps and propose only missing files or a separate private home.
Use the linked role in chat if the project has no local copy. Never empty or move a
directory to satisfy the scaffold helper. On interruption reconcile partial output.

After authorized creation, verify saved files against the preview. Offer the
[project-kit](../project-kit/SKILL.md) checklist if useful. Within granted scope,
fill in the drafts from intake. Record working preferences, exclusions, proof of
success, dependencies, proposed milestones with exit criteria, current risks,
temporary writer, pending permissions and next action. Never invent missing facts.

## 3. Review decisions before advancing

Walk through the records by purpose. Present the actual charter and plan for
review, flag assumptions and invite amendments. Keep each at draft 0.1 until
accepted. Record accepted scope as 1.0 and log the decision once within write
authority. Keep unresolved amendments in draft. Acceptance alone does not start
later milestones. If the owner retains all writes, supply the exact edits in chat.

When GitHub is optional, decide separately whether Git, a remote such as GitHub and one tracker are useful,
deferred or skipped. Always confirm the tracker separately. Respect prior approvals. Before authorized changes check
visibility, sensitive files, existing history and intended audience. Keep private
records out of public repositories. A local commit does not authorize a push.
Use [project-sync](../project-sync/SKILL.md) for authorized reconciliation only.
Keep manual asset moves with the owner when requested and verify the destination
before proposing any cleanup.

## 4. Select a team only when requested

For a comparison, use [provider-orientation](../provider-orientation/SKILL.md)
to agree on common inputs, role trials, limits, independent reviewer and frozen
criteria. Isolate trials from identity keys and other answers. Check actual access
boundaries, since a new thread alone may still expose shared files. Prepare prompts
in chat unless dispatch is authorized. Use [provider-evaluation](../provider-evaluation/SKILL.md)
on real evidence and [provider-appointment](../provider-appointment/SKILL.md)
for owner decisions. Respect direct appointments, deferrals and solo projects.
No provider gains a permanent role from facilitating setup.

## 5. Transfer and step down

Use [session-handoff](../session-handoff/SKILL.md) at material pauses and before
transfer. Confirm the appointed coordinator or return control to the owner. Supply
a copyable prompt for a fresh session to use resume-project read-only and report
owner, authority, decisions, evidence, open operations and next action. Check that
the recipient can recover the state before marking transfer verified. Until then
label it partial. End the temporary assignment without starting delivery.

If .github-public exists, use .private/ for operational records and the clone root for Git checks. Keep private files local.

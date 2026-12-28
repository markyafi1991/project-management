---
name: start-project
description: Gather the owner, objective and scope for a new project and choose a delivery lane.
---

# Start Project

For new projects first run `python3 -I -B scripts/github_first.py policy`
from the plugin root. If required, follow the [GitHub workflow](../../standards/github-workflow.md)
in both lanes. GitHub is required. Public origins require an exact local exception. Treat a
verified empty clone containing only .git as empty. Use the scaffold directly
there and verify the initial push before declaring setup complete. Do not
substitute local-only setup or bypass verification on errors.

Use the [standard](../../standards/project-management.md). Identify the owner, goal, evidence of success, existing work, exclusions and intended private home. Ask only for missing decisions. Propose software or business delivery and one tracker. Respect the existing approval process.
For an empty private destination use [project-scaffold](../project-scaffold/SKILL.md). For an existing project reuse the current record. If missing, preview initialization with [the local helper](references/continuity.md). Confirm the entry link and what remains unverified.

Before architecture selection, complete the [reuse review](../../standards/reuse-review.md) once for software scope. Carry the findings into the draft plan after authorized setup.

Ask once whether the owner wants to compare providers for particular roles, defer, skip
or use an existing appointment. Respect prior answers. Capture the choice in the charter
or checkpoint within write authority. When requested, continue with
[provider-orientation](../provider-orientation/SKILL.md) after the project home is ready.
Offer [provider-evaluation](../provider-evaluation/SKILL.md) for existing trials and
[provider-appointment](../provider-appointment/SKILL.md) for an owner's role decision.

If .github-public exists, use .private/ for operational records and the clone root for Git checks. Keep private files local.

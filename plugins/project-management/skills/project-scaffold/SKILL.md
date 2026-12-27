---
name: project-scaffold
description: Preview or create Markdown project records in a new or empty private directory.
---

# Project Scaffold

For new projects first run `python3 -I -B scripts/github_first.py policy`
from the plugin root. If required, follow the [GitHub workflow](../../standards/github-workflow.md)
in both lanes. GitHub is required. Public origins require an exact local exception. Treat a
verified empty clone containing only .git as empty. Use the scaffold directly
there and verify the initial push before declaring setup complete. Do not
substitute local-only setup or bypass verification on errors.

Review intake and the [standard](../../standards/project-management.md). From the plugin root run the following with real approved values and an absolute private path.

    python3 -I -B scripts/scaffold.py "$PROJECT" --name "$NAME" --owner "$OWNER" --goal "$GOAL" --lane software

Use business for a non-code project. Show the planned paths and confirm scope before adding --write. Inspect the resulting README and checkpoint. Keep template drafts proposed until accepted. On interruption inspect the partial directory. Never overwrite or clear existing work. No repository or external tasks are created.

If the owner chose a provider comparison, add --provider-review to the preview and
approved creation command. Use [provider-orientation](../provider-orientation/SKILL.md)
for an existing private project. No evaluation files are created by default.

During guided initialization include --guided for the temporary lead role and
add --working-style hands-on, mixed or delegated when the owner has chosen one.
Keep identical options for preview and creation. These options work with
--provider-review on new projects only. They grant no authority to act.

If .github-public exists, use .private/ for operational records and the clone root for Git checks. Keep private files local.

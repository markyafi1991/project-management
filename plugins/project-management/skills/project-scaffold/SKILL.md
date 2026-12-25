---
name: project-scaffold
description: Preview or create Markdown project records in a new or empty private directory.
---

# Project Scaffold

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

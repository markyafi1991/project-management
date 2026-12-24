---
name: project-scaffold
description: Preview or create Markdown project records in a new or empty private directory.
---

# Project Scaffold

Review intake and the [standard](../../standards/project-management.md). From the plugin root run the following with real approved values and an absolute private path.

    python3 -I -B scripts/scaffold.py "$PROJECT" --name "$NAME" --owner "$OWNER" --goal "$GOAL" --lane software

Use business for a non-code project. Show the planned paths and confirm scope before adding --write. Inspect the resulting README and checkpoint. Keep template drafts proposed until accepted. On interruption inspect the partial directory. Never overwrite or clear existing work. No repository or external tasks are created.

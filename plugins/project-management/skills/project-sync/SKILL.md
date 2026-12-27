---
name: project-sync
description: Reconcile GitHub revisions, approved project records and Linear or ClickUp tasks using available connectors.
---

# Project Sync

For projects with .github-first, follow the [GitHub workflow](../../standards/github-workflow.md).
Run its live verify check and report pending sync on any failure. Verify again after authorized changes before reporting completion.

Start read-only with the [standard](../../standards/project-management.md). Confirm the project, tracker, owner and scope. Read current records, decisions and tracker items by stable ID. Check local edits and compare the actual remote branch and tested revision when permitted. Inspect integration sharing before posting. No connector access means partial verification.

Return a table of ID, observed states, evidence, conflict, proposed change and authority. Preserve unrelated items. Never infer completion from a commit alone. For authorized updates reread each target, skip unchanged items, stop on conflicts, apply only scoped changes and read back. Respect project comment rules and audience restrictions. After timeouts reconcile before retrying. Keep publishing, messages and access grants separate. Report verified changes, outstanding differences and the next owner decision. This workflow runs on request.

If .github-public exists, use .private/ for operational records and the clone root for Git checks. Keep private files local.

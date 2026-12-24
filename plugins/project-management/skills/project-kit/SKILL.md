---
name: project-kit
description: Add the bundled software or business delivery checklist to an existing project.
---

# Project Kit

Read project rules, checkpoint and lane first. Preview the selected checklist from the plugin root.

    python3 -I -B scripts/scaffold.py "$PROJECT" --kit-only --lane business

Use software for engineering. Read the checklist in kits/<lane>/checklist.md, verify relevance and obtain write authority before adding --write. Compare the saved file with the source and record its path, version and next review in the authorized checkpoint. Preserve existing checklists and human approval gates.

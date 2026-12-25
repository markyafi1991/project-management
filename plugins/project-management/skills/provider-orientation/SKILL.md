---
name: provider-orientation
description: Prepare a common project briefing, candidate register and fair role trials before comparing AI providers. Use for planning or onboarding candidates before scoring.
---

# Prepare the comparison

Read the [standard](../../standards/project-management.md), project rules, charter,
plan, decisions and live checkpoint where available. Reuse existing trial records.
Ask only for missing choices. Distinguish providers visible in a menu from configurations
that completed a test. Include all owner-selected candidates and record unavailable ones.

For an existing private project, preview the optional records from the plugin root.
Use the approved absolute path and actual lane. Add --write only after approval.

    python3 -I -B scripts/scaffold.py "$PROJECT" --lane software --review-only

If records already exist, preserve them. Work in chat when no write is authorized.
Use the [brief](../../review/orientation-brief.md) and [rubric](../../review/evaluation-rubric.md)
to prepare the following before soliciting responses.

1. Identify roles from actual tasks and define success, constraints and independence.
2. Assign anonymous IDs per configuration. Record provider, model/version, reasoning
   effort, available tools, permissions, time and cost limits. Mark unknowns explicitly.
3. Produce one sanitized copyable prompt for all candidates. Prepare one identical
   work sample per role for finalists. Set scoring weights, gates, ties and advancement
   rules with the owner. Freeze the versions, inputs and conditions before each round.
4. Give the owner the exact prompts and instructions for isolated fresh threads.
   Keep the identity key and other responses out of candidate context. Do not dispatch
   tests without authorization. Record sanitized evidence and deviations separately.

Return the candidate count, missing decisions, test instructions and next step.
Continue to [provider-evaluation](../provider-evaluation/SKILL.md) when evidence arrives.

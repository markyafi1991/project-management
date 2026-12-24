# Shared checkpoint procedure · pilot 0.1

Use the existing project home and one live [current record](../assets/CURRENT.md) per assignment.
For parallel work, index the separate records and writers from the project home.
The fixed-path helper handles a single project record only. Keep action ownership in the
approved tracker, scope in the plan, approvals in the decision record and evidence at its source.
Use ordinary Markdown so a replacement can resume without the skill.

## When to save

On authorization, after a material change, decision, test, failure, blocker or transfer,
and before switching agents, refresh the record within the granted scope. Before a long
or external operation record what is pending and how to check its outcome. On long tasks
agree on an interval appropriate to the cost of lost work. Keep working drafts accessible
through authorized links. Label local-only work. Exclude credentials, raw transcripts and
private data. Never copy restricted records into broader workspaces.

## Local helper

From the skill directory, substitute the approved private project path. Preview first.

~~~sh
python3 scripts/project_checkpoint.py init "$PROJECT" --home README.md --tracker "Linear pending review"
python3 scripts/project_checkpoint.py check "$PROJECT"
python3 scripts/project_checkpoint.py update "$PROJECT" --expected "$HASH" < "$DRAFT"
~~~

Add --write to init or update only within existing write authority. Run check after creation
to obtain HASH. Prepare DRAFT as the full edited record in a permitted private location,
keeping the original revision and updating the author. Retain every field and the resume
instructions. Update advances revision and UTC time. Compare the saved file and check again.
Check only validates structure and yields a fingerprint. Review claims against real evidence.
For a stale hash, reload and reconcile. The lock coordinates helper writers only. If interrupted
with .CURRENT.lock present, verify no active writer and inspect saved state before authorized
cleanup. Preserve other edits. A local read-back says nothing about remote availability.

## Transfer

Update the existing tracker item by ID where authorized. Apply the project's comment rules
and read back changes. Record pending changes explicitly. After timeouts check saved state
before retrying. Verify that the successor can reach the referenced revision. Use a dated
[handoff snapshot](../assets/HANDOFF.md) only when requested or required. It refers to the
live revision and never becomes a competing status record. Stop editing transferred work.
If writes or access are unavailable, provide the permitted copyable summary, flag any loss
risk and mark transfer partial. Never infer approval to create files, publish or contact others.

The recipient starts read-only and checks the governing instructions, approved scope,
actual branch or artifact, verification evidence, ownership, open operations and tracker.
Reconcile discrepancies before acting. Preserve builder, independent judge, specialist and
owner review gates. Confirm ownership and await direction before new work.

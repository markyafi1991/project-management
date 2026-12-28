# GitHub from the first commit

## Empty clones in T3 Code

T3 can create local checkpoints before the first commit. For the empty-clone
check, only direct refs under `refs/t3/orchestration-v2/checkpoints/<thread>/ordinal/<number>`
that point to parentless commits with an empty tree are exempt. Preserve them.
Other refs, existing files and remote branches still block setup. Checkpoints
never count as a published commit.

## Public exceptions

An exact owner/repository line in ~/.config/project-management/public-repositories
selects public visibility for that clone only. Require an empty public clone
for initial setup. Scaffold at its root. Use .private/ as the operational home
for setup, checkpoints, reviews and handoff. These records stay on this machine.
Use the clone root for identity and verify. Commit only reviewed public files
under explicit authority. Check outgoing history for sensitive material.
Never apply the private commit procedure to a public project. Do not change
visibility or publish existing private history.

## Private default

The local presence of ~/.config/project-management/require-private-github enables
this rule for new projects in both lanes. Remove the preference file to disable
it for future projects. Existing marked projects retain the rule.

1. Confirm the intended GitHub owner and repository. Reuse the owner's choice.
   If authorized, create a private repository without starter files and clone
   it, or use the owner's empty private clone. Never create another repository
   inside it. Use Git and authenticated GitHub CLI on github.com.
2. Use project-scaffold at the clone root. Preview and write both verify the
   live private origin. Never bypass by scaffolding elsewhere. Preserve existing
   files. For a populated project use resume-project. For new work in a populated
   destination resolve the conflict with the owner before creating records.
3. Follow the [commit procedure](github-first.md) immediately after setup,
   at milestones and before handoff. For marked projects run these from the
   plugin root with the absolute project directory as PROJECT.
   - Before pushing run `python3 -I -B scripts/github_first.py identity "$PROJECT"`.
     Stop on failure. Review outgoing commits and use a normal, explicit
     `git push -u origin HEAD` in the project only within granted authority.
   - On resume and after pushing run `python3 -I -B scripts/github_first.py verify "$PROJECT"`.
     A nonzero exit means incomplete sync. Report discrepancies, keep work safe
     and retry verification after reconciliation. Never infer push authority
     from the marker. Honor existing standing approval within its scope.

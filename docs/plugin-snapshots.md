# Plugin snapshots

A stable local marketplace should be a dedicated, versioned directory. Never
register a development checkout in a stable profile. Claude Code can read a
relative plugin directly from that checkout. Codex can replace its cached files
on reinstall even if the version has stayed the same.

## Freeze v0.3.0

Use Python 3.10+ and a trusted clone containing the full commit below. From the
repository root, set `BASELINE` to a **new absolute path** in a private, persistent
location outside active checkouts. For a disposable test use a private sandbox.
Use physical paths without symlinks. Run each block with errors fatal.

~~~sh
set -eu
: "${BASELINE:?choose a new snapshot directory}"
pin=433bcdf7c67d52988763bd2726a0d02d868314df
mkdir "$BASELINE"
git archive --format=tar "$pin" .claude-plugin/marketplace.json \
  .agents/plugins/marketplace.json plugins/project-management | tar -xf - -C "$BASELINE"
tool=tools/plugin_snapshot.py
id=project-management@project-tools
source_dir=$(python3 -IB "$tool" verify "$BASELINE")
~~~

Only proceed on success. The check covers file names, executable bits and
contents of both catalog entries and the entire plugin. Keep the snapshot
unchanged and available, including after an upgrade. Protect it from writes.
Never update it in place. The tool verifies files at the time of the check.
It does not lock them, manage providers or authenticate a publisher.

## Install in a fresh profile

Use the commands for your provider only. First verify the intended profile and
the absence of another `project-tools` registration. For an existing installation,
review the transition below before doing anything.

~~~sh
claude plugin marketplace add "$source_dir"
claude plugin install "$id"
~~~

~~~sh
codex plugin marketplace add "$source_dir"
codex plugin add "$id"
~~~

## Identify the loaded copy

Use fresh provider output from the target workspace. Keep events private.
Feed the checker **one JSON object** on standard input.

* Claude Code supplies a `system` event with subtype `init` in verbose stream-JSON
  output. Use its `plugins` entry with `source`, `path` and `version`. A registry's
  `installPath` can point at a cache while the loader uses a different directory.
* In an initialized Codex app-server client, request `skills/list` with
  `{"cwds":["/absolute/sample"],"forceReload":true}`. Supply the response with
  `result.data` for that single workspace. The check uses enabled skill paths
  belonging to this plugin ID.

~~~sh
python3 -IB "$tool" status claude < "$CLAUDE_INIT_JSON"
python3 -IB "$tool" status codex < "$CODEX_SKILLS_JSON"
~~~

The JSON report names the provider, loaded path, version and
`matches_433bcdf`. Check the path against the intended source or profile cache.
The comparison reads the current files at the reported path. Old events cannot
establish what is loaded now. Missing or ambiguous evidence produces `unknown`
and a nonzero exit. Stop and investigate. A known mismatch reports `false`
even if the manifests say 0.3.0. Require `true` for a baseline restore.
Loader evidence alone does not establish that a signed-in model ran a skill.

## Explicit upgrade, rollback and restore

Reuse the variables from the freeze step. Stop other writers. Record the existing source, scope, enabled state and loaded
copy. Preserve the prior snapshot and back up affected registrations privately.
Check that no other plugins depend on the marketplace. Removal can uninstall
them. The commands below assume a dedicated user-scope marketplace.

1. Choose **one** target before removing anything.
   * Upgrade with a separately reviewed, exported marketplace in `CANDIDATE`.
     Obtain the expected digest independently from the reviewed artifact using
     `python3 -IB "$tool" digest "$CANDIDATE"`. Pin that value for deployment.
     Run `source_dir=$(python3 -IB "$tool" verify "$BASELINE" --candidate "$CANDIDATE" --sha256 "$EXPECTED")`.
     This requires unchanged catalog files and three agreeing numeric manifests
     newer than 0.3.0. Confirm the target is also newer than the active version.
   * Roll back or restore with
     `source_dir=$(python3 -IB "$tool" verify "$BASELINE")`.
     Missing or changed baseline files block both operations and upgrades.
     Never select an old cache, a tag, or a moving branch as a fallback.
2. For a switch, remove the previous registration using the applicable pair
   below. Skip this step for an already absent install. If any command fails,
   stop and inspect the partial state before retrying.

   ~~~sh
   claude plugin uninstall "$id" --keep-data
   claude plugin marketplace remove project-tools --scope user
   ~~~

   ~~~sh
   codex plugin remove "$id"
   codex plugin marketplace remove project-tools
   ~~~

3. Repeat the selected verification, install from its returned directory, and
   check a fresh loader event. Compare the loaded directory's `digest` with
   that of `"$source_dir/plugins/project-management"`. Confirm all ten skills
   for v0.3.0 and verify that project records have not changed. If verification
   fails, stop. A deliberate return to the verified baseline uses the rollback
   steps above. No step upgrades project data.

## Rehearse without touching a daily profile

Use an ignored sandbox with independent homes for mutable and stable profiles,
a disposable Git checkout and a separate synthetic project repository.
Launch provider processes with an empty inherited environment, explicit tool
paths and sandbox-local `HOME`, `CLAUDE_CONFIG_DIR`, `CODEX_HOME` and temporary
directories. Check resolved paths before installation. Block network and
credential-store access. Compare relevant live registration, cache and source
fingerprints before and after each phase. Stop on unexpected changes.

1. Install from the disposable checkout. Rename a skill directory and its
   frontmatter name there without changing the version. Observe both loaders
   before and after. Try `claude plugin update "$id"` and
   `codex plugin marketplace upgrade project-tools`. Codex's Git marketplace
   refresh rejects a local directory. Exercise `codex plugin add "$id"` there too.
2. Install the fixed export in the stable profile. Repeat the edit in the
   disposable checkout, commit, switch away and back, and pull another
   same-version change. Repeat the refresh commands. After every step check
   the loaded paths, skill names and baseline hashes.
3. In the stable test profile exercise the transition above with a synthetic
   higher version, roll back, uninstall, confirm absence and restore. Try a
   0.1.0 candidate, a missing baseline and a tampered copy. Each must fail
   verification before any provider change. Compare the sample's committed
   tree and clean working status throughout.

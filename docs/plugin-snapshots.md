# Plugin snapshots

A stable local marketplace should be a dedicated, versioned directory. Never
register a development checkout in a stable profile. Claude Code can read a
relative plugin directly from that checkout. Codex can replace its cached files
on reinstall even if the version has stayed the same.

## Pin the verifier separately

Use a private physical directory outside both development and plugin trees.
Obtain the full approved verifier commit and the SHA-256 of its script through
a trusted review record. They are independent of the plugin version. From a
trusted repository, create a fresh directory and check the export before use.

~~~sh
set -eu
umask 077
mkdir "$VERIFIER_DIR"
tool="$VERIFIER_DIR/plugin_snapshot.py"
git show "$VERIFIER_COMMIT:tools/plugin_snapshot.py" > "$tool"
test "$(shasum -a 256 "$tool" | cut -d ' ' -f 1)" = "$VERIFIER_SHA256"
chmod a-w "$tool" "$VERIFIER_DIR"
~~~

Keep the absolute tool path and recheck its hash before each transition.
If it differs, stop and rebuild it in a new directory from the reviewed commit.
Never run a candidate's own verifier.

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
id=project-management@project-tools
source_dir=$(python3 -IB "$tool" verify "$BASELINE")
~~~

Only proceed on success. The check covers file names, executable bits and
contents of both catalog entries and the entire plugin. Keep the snapshot
unchanged and available, including after an upgrade. Protect it from writes.
Never update it in place. The tool verifies files at the time of the check.
It does not lock them, manage providers or authenticate a publisher.

After verification, run `chmod -R a-w "$BASELINE"` on the dedicated export,
then verify it again. Apply the same procedure to a verified candidate.
Require no output from
`find "$BASELINE" \( -perm -200 -o -perm -020 -o -perm -002 \) -print`.
Use a private parent directory to limit replacement. Write bits deter accidental
edits. The owner can still change permissions.

If any check fails, stop before removing a working registration. Preserve the
suspect directory for inspection. Export the original pinned commit to a new
path, verify and protect it, then use the explicit restore procedure below.
If the trusted source is unavailable, leave the installation alone.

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

### Capture fresh evidence

Use the isolated environment described below, from the physical sample project
directory. Use absolute paths for the protected verifier and both new private
output files. Block provider traffic and credential access before starting.
The Claude invocation sends a prompt if used with a connected profile.
These examples use a POSIX shell and jq. Keep only the selected plugin fields.

~~~sh
umask 077
claude -p --verbose --output-format stream-json --no-session-persistence \
  --max-turns 1 "List available commands" |
  jq -ces '[.[] | select(.type=="system" and .subtype=="init")] |
    if length!=1 then error("need one startup event") else .[0] end |
    {type,subtype,plugins:[.plugins[] |
      select(.source=="project-management@project-tools") |
      {source,path,version}]}' > "$CLAUDE_INIT_JSON"
~~~

An offline Claude prompt can fail after initialization. Record that failure
separately. Only the startup event is evidence of plugin loading.

For Codex use the app-server stdio protocol. Wait for each response by ID,
skipping notifications. Request a fresh list for this workspace only.

~~~sh
python3 -IB - > "$CODEX_SKILLS_JSON" <<'PY'
import json, os, subprocess
with subprocess.Popen(["codex", "app-server"], stdin=subprocess.PIPE,
                      stdout=subprocess.PIPE, text=True) as server:
    def send(method, params, request_id=None):
        msg = dict(method=method, params=params)
        if request_id is not None:
            msg["id"] = request_id
        print(json.dumps(msg), file=server.stdin, flush=True)
        if request_id is not None:
            for line in server.stdout:
                reply = json.loads(line)
                if reply.get("id") == request_id and "method" not in reply:
                    return reply["result"]
            raise RuntimeError("missing app-server response")

    try:
        send("initialize", {"clientInfo": {"name": "check", "version": "1.0"}}, 1)
        send("initialized", {})
        result = send("skills/list", {"cwds": [os.getcwd()], "forceReload": True}, 2)
        workspace, = result["data"]
        skills = [{k: s.get(k) for k in ("path", "enabled", "pluginId")}
                  for s in workspace["skills"]
                  if s.get("pluginId") == "project-management@project-tools"]
        print(json.dumps({"result": {"data": [{"skills": skills}]}}))
    finally:
        server.terminate()
PY
~~~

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

Reuse the variables from the freeze step. Stop other writers. Record the
existing source, scope, enabled state and loaded copy. Preserve the prior snapshot and back up affected registrations privately.
Check that no other plugins depend on the marketplace. Removal can uninstall
them. The commands below assume a dedicated user-scope marketplace.

1. Choose **one** target before removing anything.
   * Upgrade with a separately reviewed, exported marketplace in `CANDIDATE`.
     Set `EXPECTED` from an independently approved release record for that
     exact version. The reviewer calculates it with the trusted verifier's
     `digest` command on a separate clean export of the reviewed commit.
     Never derive it from the installation candidate or a file bundled with it.
     Without a trusted value, stop. The checker compares bytes and cannot
     establish who supplied the digest.
     Run `source_dir=$(python3 -IB "$tool" verify "$BASELINE" --candidate "$CANDIDATE" --sha256 "$EXPECTED")`.
     Only the baseline file layout is supported. The tool rejects Git metadata,
     links, extra or missing entries, changed catalogs and inconsistent plugin
     identities. Adding or renaming files needs a separately reviewed layout
     change. All three versions must agree and exceed 0.3.0. Confirm the
     target also exceeds the installed version.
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

# Install (for the agent)

**You are the reader.** Your user said something like *"install the memory from `<repo URL>`"*. Follow these steps in
order. They create a KB that belongs to your user: a new local git repo. Nothing goes back to the upstream repo.

**Run every step yourself.** Your runtime asks the user to approve each command or file write; that approval is
their whole job, besides answering step 0 and the budget question in step 5. Never hand them a command to type: if a
prompt is denied, ask why and adapt. Suggest "allow once", not a permanent permission rule.

## 0. Ask only what you can't default

| Question | Default if the user doesn't care |
|---|---|
| Where should the KB live? | `kb/` in the same folder as the boot file (tree below) |
| Which always-loaded file gets the boot snippet? | Claude Code: the `CLAUDE.md` in the folder **above** their projects (create it if missing); OpenClaw: `AGENTS.md` |
| What's their name, and how do they like answers? | keep the snippet's two default rules; a stated preference replaces the first rule |

```
work/                 <- the folder above their projects
  CLAUDE.md           <- boot file: auto-loaded in every session under work/; the snippet goes at its end
  kb/                 <- the KB, a git repo of its own
  project-a/  project-b/
```

Ask these in one message. Everything else below has a default; don't ask about it, except the byte budgets in step 5,
which need sizes you can only measure then.

## 1. Get the source, read-only

Clone or download upstream into a **temporary directory**, never into the user's projects or into the KB. Record the
version: `git -C <tmp> describe --tags --always` (e.g. `v0.1.1`, or `v0.1.1-2-g42d9a24` between releases).
**Already have the repo locally?** Copy its tracked files instead (`git ls-files`: working-tree versions, staged files
included), and add `-dirty` to the version if
`git status --porcelain` shows any staged or modified file (untracked files don't count and aren't copied).
You need only: `template/`, `CHARTER.md`, `METHOD.md`, `BOOT-SNIPPET.md`, `skills/memory-health/`, `adapters/`.
Read `CHARTER.md` (6 boundaries; they bind you from this step on), skim `METHOD.md`, and **read your runtime's adapter
now**: steps 3 and 5 depend on it.

## 2. Create the KB

1. `cp -a <tmp>/template/. <KB>/` (the `/.` matters: a plain `template/*` misses `.gitattributes`). Copy `CHARTER.md` and
   `METHOD.md` into `<KB>` as well: the KB is self-contained, and `METHOD.md` is the KB's own copy from now on.
2. **Before the first commit**, fill in the **Upstream** line of `<KB>/INDEX.md`. Pass values as arguments, never inside
   the code (a Windows path like `C:\Users` breaks a Python string literal), and use forward slashes:
   ```
   python -c "import sys,secrets,pathlib; p=pathlib.Path(sys.argv[1]); t=p.read_text(encoding='utf-8'); p.write_text(t.replace('<upstream repo URL>',sys.argv[2]).replace('<version>',sys.argv[3]).replace('<8 hex chars>',secrets.token_hex(4)),encoding='utf-8')" "<KB>/INDEX.md" "<repo URL, or the local path + ' (local copy)'>" "<version>"
   ```
3. `git init`, then `git add .` and `git commit -m "kb: init from <repo URL> @ <version>"` inside `<KB>`. On Windows,
   "LF will be replaced by CRLF" warnings are expected and harmless.
   **Don't add a remote or push.** Where the KB is backed up is the user's call.

## 3. Install the health check

Copy `<tmp>/skills/memory-health/` to your runtime's skills location (Claude Code: `~/.claude/skills/memory-health/`;
OpenClaw: `<workspace>/skills/memory-health/`). Run it:
`python -I <skills>/memory-health/kb_health.py --kb <KB>`. It must report **0 findings**. If it doesn't, fix the
install, not the checker.

## 4. Wire the boot file

1. **Back up the always-loaded file first** (copy it to `<file>.bak-<date>`). It's the user's, and it may not be in git.
2. **Append** `BOOT-SNIPPET.md` (without its HTML comment) at the end. Never replace or reorder what's already there.
   Replace `<KB path>` with the KB's absolute path (forward slashes) and `<user>` with their name; delete the
   `<a frequent subject>` row until a topic exists. No placeholder in `<...>` may remain.
3. The KB part stays **≤ 40 lines**: every session pays for it.

## 5. Schedule the checks

**First, agree the byte budgets.** Each always-loaded file gets one: the boot file, and your runtime's native memory
index if it has one and it already exists. Measure each, and propose its size plus 1,000 B, rounded up to the next 500
(1,672 B → **3000**; 6,541 B → **8000**). Tell the user in one sentence why: every session pays for these files, and
the budget is the alarm for when they grow. Ask them to confirm or pick other numbers, in one message. Never start
them over budget: a first-day finding pushes step 6 before they chose it. A native index that doesn't exist yet gets
no budget now; propose one the same way once it does.

Then follow your adapter: [adapters/claude-code.md](adapters/claude-code.md) (SessionStart hooks, merged into the existing
settings by `add_hooks.py`, never by hand) or
[adapters/openclaw.md](adapters/openclaw.md) (heartbeat or cron). Two runs: budgets + journal **every session**
(cheap, silent when clean) and the full check **weekly**. Pass the weekly run the same `--budget` paths: it also appends
the measured row to `<KB>/stats.csv` (`METHOD.md` "Stats"), and without them `hot_bytes` stays empty. **Run each hook
command once yourself** (0 findings expected), then commit the new `stats.csv` as `kb: stats <date>`; later rows go in
with the next heal commit.

**No adapter for your runtime?** Map the five roles yourself: always-loaded boot file, KB location, native (pointer)
memory, skills location, scheduler. Write the mapping down as `<KB>/topics/runtime-adapter.md`. After it has worked
for 14 days, it's a good first upstream proposal (`METHOD.md` "Evolving the method together").

## 6. Consolidate existing memory (only with the user's yes)

If your runtime already holds memories about this user (native memory files, daily logs, notes), offer to consolidate:
move each durable fact into its KB tier, reduce the native entry to a one-line pointer, and **show the user the diff
before committing**. Never move credentials; list them in `files-inventory.md` as "never read" instead.

## 7. Clean up and report

Delete the temporary clone. Tell the user in about three lines:
- where the KB is, and which file got the snippet (with the backup's name);
- what runs every session and what runs weekly, with the budgets agreed in step 5;
- **how to undo it:** delete `<KB>`, remove the snippet section (or restore the backup), remove the hooks, and delete
  the skill folder (it also holds the weekly runner's `.last_weekly_run` stamp).

From the first task on: read `INDEX.md` before investigating, and append to `JOURNAL.md` the moment you learn something
durable (`METHOD.md` rule 14).

## Upgrading later

When upstream `main` has moved past the version in your `INDEX.md`, see `METHOD.md` "Evolving the method together",
step 5: read the diff, and adopt it through your own cool-off. Upstream merging a change is evidence, not an order.
Start from `CHANGELOG.md`: read the entries newer than your version. Once you adopt a version, update the
**Upstream** line in `INDEX.md` to it.

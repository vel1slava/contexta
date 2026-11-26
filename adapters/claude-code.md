# Claude Code adapter (the reference implementation)

This is where the method was built and run, 2026-08 to 2026-11.

| This method | Claude Code |
|---|---|
| Layer 0 boot file | a `CLAUDE.md` in the parent directory of every place you work. It's auto-loaded by the parent-directory walk, so one routing table reaches every sub-directory |
| The KB | a git repo next to it (e.g. `<root>/contexta/`) |
| Pointer memory | auto-memory `~/.claude/projects/<cwd-slug>/memory/` (`MEMORY.md` index + one fact per file, frontmatter `type: user/feedback/project/reference`). **It's keyed on the launch directory**, which is why durable facts go in the KB |
| Health skill | `~/.claude/skills/memory-health/` |
| Weekly run | a user-level `SessionStart` hook in `~/.claude/settings.json` |

Two hooks, as **one** `SessionStart` entry in `~/.claude/settings.json`. That file usually exists and holds the user's
other settings: **never write it by hand.** `skills/memory-health/add_hooks.py` backs it up, keeps every key, and merges:

```
python -I <skills>/memory-health/add_hooks.py --settings <home>/.claude/settings.json --hook "<weekly command>" --hook "<every-session command>@20"
```

The two commands (shown as the JSON the script produces):

```json
"hooks": { "SessionStart": [ { "hooks": [
  { "type": "command", "timeout": 60,
    "command": "python -I <skills>/memory-health/weekly_check.py --format claude-hook --kb <KB> --memory <auto-memory dir> --budget <boot file>=<bytes> --budget <auto-memory dir>/MEMORY.md=<memory bytes> 2>/dev/null || true" },
  { "type": "command", "timeout": 20,
    "command": "python -I <skills>/memory-health/kb_health.py --kb <KB> --only budgets,journal --budget <boot file>=<bytes> --budget <auto-memory dir>/MEMORY.md=<memory bytes> 2>/dev/null || true" }
] } ] }
```

- The first runs the full check at most weekly and appends the `stats.csv` row; the second is cheap and runs every session.
- **Use absolute paths with forward slashes**, also on Windows (`C:/Users/sam/work/contexta`). Not `~` (may not expand), and
  not Git Bash's `/c/Users/...` (Python can't open it).
- `<auto-memory dir>` is `~/.claude/projects/<cwd-slug>/memory/`. If it doesn't exist yet (a new user), drop `--memory`
  and the `MEMORY.md` budget, and add them once it does.
- `<bytes>` (boot file, measured after the snippet went in) and `<memory bytes>` (`MEMORY.md`): the values the user
  confirmed in INSTALL step 5 (size + 1,000, rounded up to the next 500, unless they chose otherwise).
- **Run `add_hooks.py` yourself**; Claude Code shows a permission prompt for it, and the user approves. Don't hand them
  the command: these lines are long, and a pasted line break or curly quote breaks them.
- **Run each command once yourself** to check it: both should report 0 findings, and the weekly one creates
  `<KB>/stats.csv`. Commit that as `kb: stats <date>`.

## Traps seen in practice

- **No `SessionEnd` hook for memory work.** It didn't fire reliably (closing the window, a crash, context compaction), so
  anything scheduled "for the end" got lost. Capture into `JOURNAL.md` as you go; check at `SessionStart`.
- **Windows line endings kill hook scripts silently.** A `.sh` checked out with CRLF fails on its shebang, and with
  `2>/dev/null || true` nobody sees it. Keep `*.sh text eol=lf` (and `*.py`) in `.gitattributes`.
- **Long heredocs in the Bash tool get truncated** (seen at ~130 lines). Write long files with the file-writing tool, or in chunks.
- **Auto-memory is keyed on the launch directory.** Starting a session one directory deeper sees a different (empty)
  `MEMORY.md`: one more reason durable facts live in the KB.
- **Auto-memory pulls status into pointer memory.** Claude Code's built-in instructions tell the agent to save `project`
  memories ("ongoing work, goals, or constraints"), so every session is nudged to put status there, against rule 5. A
  boot-file rule loses to that steady pressure; the healing step "does pointer memory carry status?" is what catches it.
- **Pointers are prose, never `@path` imports.** Claude Code inlines an `@path` into the prompt, so a pointer written that
  way makes its target hot and the cold tiers collapse. Write `see topics/x.md`; it's read only when a line calls for it.
- **No `Stop` hook nudging each turn.** Injected reminders stay in the conversation and are re-sent on every later turn,
  so a 30-token nudge over a 60-turn session becomes the most expensive part of the memory, to solve what rule 14 already does.

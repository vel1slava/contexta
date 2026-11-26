# OpenClaw adapter

> Tested 2026-11: an OpenClaw agent installed and adopted the method from this page. File names can change between
> OpenClaw versions; check them against your version's docs.

OpenClaw already has a memory of its own: a workspace with `AGENTS.md` (always loaded), `MEMORY.md` (long-term memory)
and `memory/YYYY-MM-DD.md` (daily logs). This method sits on top of it rather than replacing it.

| This method | OpenClaw |
|---|---|
| Layer 0 boot file | a short section in `AGENTS.md`: copy `BOOT-SNIPPET.md` into it |
| The KB | `<workspace>/contexta/`, copied from `template/`, `git init`-ed |
| Pointer memory | `MEMORY.md`: one line per pointer into `contexta/`, **no durable content** |
| Raw input | `memory/YYYY-MM-DD.md` daily logs: promote anything durable into `contexta/`, then leave them alone |
| Health skill | `<workspace>/skills/memory-health/`: copy `skills/memory-health/` (SKILL.md uses `{baseDir}`) |
| Weekly run | an OpenClaw cron job or a `HEARTBEAT.md` item that runs `python -I skills/memory-health/weekly_check.py --kb contexta` and heals |

## Install

1. `cp -r template <workspace>/contexta`, then `git init`, `git add .` and `git commit -m "kb: init"` inside it.
2. `cp -r skills/memory-health <workspace>/skills/`
3. Paste `BOOT-SNIPPET.md` into `AGENTS.md`, filling in the user's name and their few working rules.
4. Copy `CHARTER.md` and `METHOD.md` into `<workspace>/contexta/` so the agent can read them on demand (and index both).
5. Schedule the weekly check, e.g. a heartbeat line: "once a week, run the memory-health weekly check and heal what it finds".
6. **Consolidate once:** have the agent read the existing `MEMORY.md` and recent daily logs, move the substance into the
   KB tiers, and shrink `MEMORY.md` to pointers. Review that diff before committing.

## Drift check on OpenClaw

`--memory <workspace>` makes the drift check read every `*.md` directly in the workspace (`AGENTS.md`, `SOUL.md`, …) as if
it were a pointer file, which is noisy. Either keep pointers in a dedicated dir (e.g. `<workspace>/pointers/`, with
`MEMORY.md` linking there), or skip `--memory` and rely on the KB checks alone.

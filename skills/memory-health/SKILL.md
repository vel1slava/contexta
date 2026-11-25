---
name: memory-health
description: Self-healing check of the memory KB and of the agent's native memory that points into it. Finds broken links, files missing from INDEX.md, tool files nothing links to, oversized files, open threads untouched for 14+ days, stale or undated RESUME/in-progress markers, "verified" stamps older than 60 days, journal lines that break the grammar or a journal due for folding, always-loaded files over their byte budget, and memory↔KB drift, then heals what CHARTER.md allows. Use when the user says "memory health", "check the kb", "is the kb stale", weekly, or when knowledge feels out of date.
---

# Memory health check

Find the decay, **fix it yourself** within `CHARTER.md`, commit each fix with its reason, then tell the user.
Ask first only if a fix would delete knowledge, override the user's decision, or touch the charter or memento.

## 1. Run the checker

```
python -I {baseDir}/kb_health.py --kb <KB path> [--memory <native memory dir>] [--memory-index MEMORY.md]
```

`--kb` and `--memory` fall back to the env vars `MEMORY_KB` and `MEMORY_POINTERS`. Thresholds are at the top of the script
(threads 14 days, markers 14 days, verified stamps 60 days, topic files 300 lines, INDEX 150 lines). Agents may tune them
with evidence (METHOD.md "Evolving the method").
Not age-checked, on purpose: rows under "## Parked — kept on purpose" and "## Closed recently" in `open-threads.md`, and
the markers of any file a Parked row links to. To accept a file as oversized, pass `--accept-oversized <rel path>`
and record it in `decisions.md`.

Every session (cheap): `--only budgets,journal --budget <file>=<bytes> ...`; a due fold means: fold the journal
(METHOD.md "Capture now, fold later").

Stats: `kb_stats.py` (same args) appends one measured row to `<KB>/stats.csv`; the weekly runner calls it. Never edit that file by hand; commit it with the next heal.

Weekly: `weekly_check.py` runs the checker at most every 7 days (stamp file `.last_weekly_run` next to it) and prints a
summary for the session. Extra args go through to `kb_health.py`. Delete the stamp to force a run.

## 2. Add what a script can't see

- **Open threads vs reality:** for each row older than 14 days, is it still open, or did it finish without moving to "Closed recently"?
- **Contradictions:** two files stating the same fact differently (a version, a host, an owner). Keep the better-evidenced one and supersede the other.
- **Decisions:** a decision contradicted by later work. If an agent made it, reverse it with a new row; if the user made it, ask.
- **Pointer memory carrying status** that belongs in `open-threads.md`: move it there and reduce the pointer.
- Re-verify a volatile fact when that's cheap and safe (a read). Otherwise leave its stamp and list it.

- **Ripe proposals** (listed by the checker): re-read each one cold, as if someone else wrote it, and record a verdict:
  accept (apply it now), reject, or revise (the clock restarts). Overdue ones must be decided this session.

## 3. Fix

Small fixes only. A fix you found that is a **big change** (METHOD.md "Big changes cool off") becomes a row in `proposals.md`, not an edit.

Apply what the charter allows (METHOD.md "Healing" and "Compacting without loss"). Commit only the files you changed,
one commit per kind of fix: `git -C <KB> add <paths> && git -C <KB> commit -m "kb: heal - <what>, because <why>"`.
If the checker missed something you found by hand, improve the checker.

## 4. Tell the user (1–3 lines)

Say what was healed, what is waiting on their yes (boundary crossings only), and what was left alone and why.

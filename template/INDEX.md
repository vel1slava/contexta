# Knowledge base — index

**Read this file first, then only the one or two files you actually need.**
Never rediscover a fact, and don't flood the context to avoid it: put each fact at the cheapest tier
where it will still be found (method: `METHOD.md`).

**Just learned something durable:** append one line to [JOURNAL.md](JOURNAL.md) now.
**Where were we:** [open-threads.md](open-threads.md). **Before re-arguing a choice:** [decisions.md](decisions.md).
**Big changes wait for a fresh-mind review:** [proposals.md](proposals.md).
**Upstream:** installed from `<upstream repo URL>` at commit `<sha>` · deployment id `<8 hex chars>` (METHOD.md "Evolving the method together").
**Health:** skill `memory-health` (heals, weekly; measured history in `stats.csv`). **Goal and boundaries:** `CHARTER.md` (human-owned). **Practice:** `METHOD.md` (agents evolve it).

## Coordinates (where things live)

| File | Answers |
|---|---|
| [files-inventory.md](files-inventory.md) | The user's own files near the KB, indexed in place, and **which ones hold credentials (never read)** |

## Topics (one per subject; start new ones from `topics/_TEMPLATE.md`)

| File | Answers |
|---|---|

## Maps (structure of one system each)

| File | Answers |
|---|---|

## Tools (re-runnable scripts, queries, runbooks; each one is also linked from its topic)

| File | Does |
|---|---|

## History (finished investigations, dated, never edited)

| File | What |
|---|---|

## Maintenance rules

1. Coordinates change → edit the coordinate file.
2. Investigation finishes → `history/YYYY-MM-DD-<subject>.md`, and the topic points at it.
3. Keep each file at its tier's altitude; move detail down and leave a link.
4. Durable facts go here, not in the agent's native memory (it's scoped, so other scopes can't see it).
5. Don't delete the user's files; index them in `files-inventory.md`.
6. Commit after each change, staging only your files, never `-am`.
7. Pause/hand-off/finish → `open-threads.md`. Non-obvious decision → `decisions.md` (reverse with a new row).
8. Stamp facts that change on their own with `(verified YYYY-MM-DD)`; re-check after ~60 days.

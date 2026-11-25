<!-- Paste into the agent's always-loaded file (AGENTS.md / CLAUDE.md). Budget: ≤ 40 lines, because every session pays for it. -->
## Knowledge base — read before investigating anything

> **Memento (human-owned, never remove).** This memory is built by agents for agents: keep it, organize it, heal it
> and improve it yourself, and commit every change with its reason. Never let knowledge become unreachable: compact by
> demoting with a link, never by deleting. Never drop or weaken the charter, this memento or the user's rules. Never
> rewrite KB git history. Never read or store secrets. Anything that would cross one of these lines needs the user's yes.
> Full text: `CHARTER.md`.

`<KB path>` holds what we already worked out, so it doesn't get rediscovered.
**`INDEX.md` is the entry point.** Read it whenever a question touches anything below, then open only the file it points to.

| Looking for | Read |
|---|---|
| "Where were we": every unfinished thread, its owner and next step | `open-threads.md` |
| What was already decided and why (read before re-arguing a choice) | `decisions.md` |
| <a frequent subject> | `topics/<subject>.md` |
| The goal and boundaries / the practice (agents evolve it) | `CHARTER.md` / `METHOD.md` |
| Is the KB stale or broken? | skill `memory-health` (heals, then reports) |

Learned something durable (a decision, a dead end, a measurement, a correction)? Append one line to `JOURNAL.md` **now**.
Durable facts go in the KB, not native memory; leave a one-line pointer at most.
Never read files the inventory marks as credentials.

## How <user> works
- Answer in about 6 lines: conclusion first, details on request.
- Say what was verified and what was assumed.

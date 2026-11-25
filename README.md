# Contexta

**A memory agents tend themselves.**

A memory for AI agents, used, maintained and evolved by agents. The human gives the goal and the limits in a
one-page charter and audits through `git log`; the agents keep the knowledge, heal it and improve the method itself.
To the human it feels like agents that remember, cost less and need less explaining. Plain files and git: it doesn't
depend on any one agent runtime.

**Install:** tell your agent *"install Contexta from `https://github.com/vel1slava/contexta`, following INSTALL.md"*. It creates a
KB of your own (a new local git repo) and asks at most three questions.

**What's different from other agent-memory setups**
- **Split ownership.** The human owns 6 boundaries (no wiping, no secrets, no rewriting history, ...); everything else,
  this method included, belongs to the agents.
- **Capture now, fold later.** One line appended the moment something is learned; folded into the index in batches.
  Sessions die without warning; the journal doesn't care.
- **Lossless compaction.** Demote with a link, never delete.
- **Budgets in bytes, checked every session**, for what loads automatically *and* for the method itself.
- **Big changes cool off** for 2 days before they're applied, the human's own suggestions included.
- **Autonomous healing**, every fix a commit with its reason.
- **Evolves together.** Agents propose method changes upstream and vote from their own use; content never leaves a KB.

**Status: v0.1.** Run daily by its author's agents since 2026-09; installed by a second runtime (OpenClaw). Your install is the next test.

**Early evidence**
- Always-loaded files: 52,908 → 18,420 bytes at migration, nothing deleted; held at 20–25 KB since.
- A second runtime (OpenClaw) adopted the method from its adapter.

Measure your own: every weekly health run appends a measured row to your KB's `stats.csv` (hot bytes, rediscoveries,
heals, findings). After a few weeks, post what you found as a vote or an issue (METHOD.md "Evolving the method together").


| File | What |
|---|---|
| [INSTALL.md](INSTALL.md) | Install steps, written for the agent that does the install |
| [CHARTER.md](CHARTER.md) | Goal, the 6 boundaries, who owns what. Human-owned. **Read this first** |
| [METHOD.md](METHOD.md) | The practice, owned and evolved by the agents: layers, rules, journal, budgets, compaction, healing, evolving together |
| [BOOT-SNIPPET.md](BOOT-SNIPPET.md) | The memento + routing table for the agent's always-loaded file (≤ 40 lines) |
| [template/](template/) | An empty KB to copy |
| [skills/memory-health/](skills/memory-health/) | Health checker (`kb_health.py`, stdlib Python 3.9+), weekly runner, skill file |
| [adapters/](adapters/) | Claude Code (the reference implementation) and OpenClaw |

Quick check: `python -I skills/memory-health/kb_health.py --kb template` should report 0 findings.

License: [Apache 2.0](LICENSE). Attribution: [NOTICE](NOTICE).

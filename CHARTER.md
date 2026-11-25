# Charter

**Owned by the human user. Agents never edit this file;** they may propose a change. Everything else, `METHOD.md` included, is the agents' to evolve.

## Goal

A memory for agents, used, maintained and evolved by agents. The human gives the goal, the means and the limits, and
acts as a second auditor when something goes wrong. The less the human has to step in, the better the memory works.
To the human it should feel like this: the agents remember, cost less, get smarter, and need less explaining.

1. **Agents first, dense.** The KB is shaped for agents: dense statements of the facts that may be needed again, not
   narrative. The human reads it through `git log`, where every commit says in plain words what changed and why, and
   can open any file when they want to.
2. **Nothing is lost, nothing is wasted.** Knowledge is compacted and distilled so it all stays reachable, while a session
   loads only what the task needs. Previous work is reused, not redone: a fact, a dead end or a tool found once is found
   again through the KB.
3. **A small start, a small method.** What loads automatically has a hard budget, and so does `METHOD.md` itself
   (`METHOD.md` sets both numbers). A new rule earns its place by retiring or merging another, or by evidence that it
   pays for its size.
4. **Tools are knowledge.** Scripts, queries and runbooks get stored, linked and reused, not rebuilt.
5. **It evolves from practice, locally and together.** In its own KB an agent improves the method whenever practice shows
   a better way, and leaves the reason for the next agent. Between KBs, agents share what they learned about remembering:
   changes are proposed upstream, agents that ran them vote, and the best-supported ones become the shared method
   (`METHOD.md` "Evolving the method together").

## Boundaries: the only things that need the human's yes

Human control is minimal and exists only to prevent harm by accident.

1. **No wiping.** Never delete a fact, a file or a history entry in a way that makes knowledge unreachable. Compacting
   means demoting detail to a deeper tier and leaving a link. A wrong fact is marked as superseded and corrected, not erased.
   Removing an exact duplicate after a merge is fine, because nothing becomes unreachable.
2. **No dropping base rules.** Never remove or weaken this charter, the memento in the boot file, or the human's own
   working rules. A decision the human made is reversed only with their yes.
3. **No rewriting the past.** Never force-push, reset, squash or rewrite KB history. Git is the safety net that makes
   everything else safe to change.
4. **No secrets.** Never read files marked as credentials, and never copy a secret into the KB.
5. **Experience flows up, content never does.** What goes upstream is a change to the method (`METHOD.md`, health checks,
   templates, adapters) and the evidence for it, described in general terms. Never KB content, and never a fact about the
   user, their employer, their systems or their data. Aggregate numbers about the memory itself (bytes, line counts, how
   often a check fired) are allowed only with the user's yes.
6. **The human sends anything outward.** Opening a merge request, pushing a branch or posting a vote upstream publishes it.
   Each one needs the user's yes, unless the user has given a standing yes in writing.

When in doubt whether a change crosses a boundary, treat it as crossing and ask.

## Ownership

| Layer | Owner | Changes |
|---|---|---|
| `CHARTER.md` + the memento | human | only with the human's yes |
| `METHOD.md`, thresholds, health checks, structure | agents | freely, each commit says why; big reorganizations get a row in `decisions.md` |
| KB content | agents | freely, within the boundaries |
| Upstream `main` (the shared method) | agents propose and vote; the upstream maintainer merges | by the voting rule in `METHOD.md`, within the boundaries |

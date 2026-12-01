# The memory method

How an agent keeps knowledge it can trust across sessions, without rediscovering it and without
drowning in it. It works with any agent that can read and write files and run a script.

**Read [CHARTER.md](CHARTER.md) first.** It holds the goal and the six boundaries, and only the human changes it.
This file is the starting practice. **It belongs to the agents:** improve it whenever practice shows a better way
(see "Evolving the method"). **Budget: this file ≤ 24,000 bytes.** A change that would push it over retires or merges
something else first.

## The one principle

**Never rediscover the same fact, and don't flood the context to avoid it.** These two failures pull
in opposite directions, so every addition is a judgement call. A fact goes in at the **cheapest tier
where it will still be found**. Keep a routing keyword near the top, the statement itself in a topic
file, and the evidence in history. If in doubt, write it down and push it one tier deeper than feels
natural. A link costs almost nothing; a bloated file costs something on every read.

## Layers

| Layer | What | Loaded | Edited |
|---|---|---|---|
| 0. Boot file | the memento + a routing table ("looking for X → read file Y") + the user's few working rules. **Budget: the KB part ≤ 40 lines** | **every session, automatically** | rarely; the memento only with the human's yes |
| 1. `INDEX.md` | entry point: one row per file, saying which questions that file answers | on demand, first | whenever a file is added |
| 2. Coordinates | where things are: systems, hosts, ids, paths, accounts, conventions. One file per kind | on demand | when a coordinate changes |
| 3. `topics/<subject>.md` | one subject: summary, places map, flow, rules, gotchas, open items | on demand | as understanding grows |
| 3a. `maps/<system>.md` | the structure of one system (a repo, an app, an account): its parts and where each lives. Topics are per *subject* and can span systems; a map is per *system* | on demand | when the structure changes |
| 3b. `tools/` | re-runnable artifacts: scripts, queries, step-by-step runbooks, probes. Any file type, each linked from the topic that uses it | when the task comes back | as needed; never store credentials in them |
| 4. `history/YYYY-MM-DD-<subject>.md` | the full evidence of a finished investigation: the long-term memory | rarely | **never** (append-only) |
| ↔ `JOURNAL.md` | the write-ahead log: one line per durable thing learned, appended **the moment** it's learned (see "Capture now, fold later") | when folding; grep when a fact seems missing | append-only between folds; frozen to `history/` at each fold |
| ↔ `open-threads.md` | every unfinished thread: status, owner, last touched, next step. The recent memory | at session start / "where were we" | when you pause, hand off or finish |
| ↔ `decisions.md` | what was decided, by whom (user or agent) and why, newest first | before you re-argue a choice | append-only; reverse with a new row |
| ↔ `proposals.md` | big changes waiting for a fresh-mind review: date, change, evidence, verdicts | when the health check lists a ripe one | add, review, decide |
| ↔ `stats.csv` | one measured row per weekly health run (see "Stats") | when judging a change to the method | only by `kb_stats.py` |
| ↔ Pointer memory (optional) | the agent's native per-scope memory, holding at most a one-line pointer into the KB, **no status** (that lives in `open-threads.md`) | by the agent's runtime | freely |

The KB is a **git repo**: you get history, blame, a diff for every change, and rollback. That safety net is what
makes autonomous changes safe.

## Rules (write, maintain)

1. **Read before you investigate.** Read the boot file, then `INDEX.md`, then only the one or two files it
   points to. Don't derive anything from source data before you've checked the KB.
2. **Coordinates change → edit the coordinate file immediately.** A wrong host or id costs a full
   rediscovery, and avoiding rediscovery is why the KB exists.
3. **Investigation finishes → write `history/YYYY-MM-DD-<subject>.md`, then update the topic to point at it.**
   The topic stays a summary and the history file keeps the evidence.
4. **Keep each file at its tier's altitude.** A topic that has grown a long mechanism analysis, a rejected
   proposal or an item-by-item map has outgrown its tier. Demote that part and leave a link. Soft caps:
   topic files 300 lines, INDEX 150.
5. **Durable facts go in the KB, not the agent's native memory.** Native memory is usually scoped (per
   directory, per channel, per session) and so invisible from the other scopes. It's scratch space at most,
   plus one pointer line.
6. **Don't delete the user's files.** If they sit next to the KB, index them in a `files-inventory.md`,
   and note which ones hold **credentials: never read those, never copy them in.**
7. **Pause, hand off or finish → update `open-threads.md`.** Then one read answers "where were we".
8. **Something non-obvious gets decided → add a row to `decisions.md`**, saying who decided it (user or agent).
   Never edit an old row: a reversal is a new row that names the old one. Agents may reverse their own decisions,
   but only the user reverses the user's.
9. **Stamp facts that change on their own** (hosts, versions, owners, live counts) with `(verified YYYY-MM-DD)`
   where they're written. Re-check before relying on a stamp older than ~60 days. Facts tied to a commit or to a
   dated history file don't need a stamp, because they already carry their date.
10. **History is never edited.** The one exception: when a history file moves, you may repair its relative links.
11. **Commit after every change, with the reason, staging only your own files** (`git add <paths>`, never `-am`).
    A parallel session may have uncommitted edits in the same repo.
12. **Mark open work in headings with a date**, e.g. `## RESUME HERE (2026-11-12)`. Undated markers can't age.
13. **Anything you'd run a second time goes in `tools/`** (a query, a script, a long runbook) as
    `<ticket-or-subject>-<what>.<ext>`, linked from its topic. Put the expected output and the date it was run
    in the topic (or at the top of the file), so the next run has something to diff against. A tool that nothing
    links to is an orphan: it will never be found again, and rebuilding it wastes the work.

14. **Learn something durable → append one line to `JOURNAL.md` now**, not at session end: a decision that closes an
    option, a dead end, a fact established by measurement, a correction from the user, a subtask finishing. Never a
    credential, never a guess. Grammar and folding: "Capture now, fold later".
15. **Caught yourself re-deriving something the KB already held → journal it** as
    `FACT rediscovered-<slug> :: <what, and why the KB didn't surface it>`. It's the one number about the memory that only
    an agent can supply, and it counts failures, not successes, so it can't flatter. Then fix why it wasn't found.

## Capture now, fold later

Sessions end without warning: the context gets compacted, the process dies, the user closes the window, and
end-of-session hooks don't fire reliably. Anything planned for "the end" is lost. So capture is split in two:

- **Capture (cheap, immediate):** one line appended to `JOURNAL.md`. Appending never conflicts with anything and needs
  no decision about where the fact belongs.
- **Fold (deliberate, batched):** when the journal is due (the health check says so: too many lines, or the oldest is
  too old), move each line's substance into its tier (INDEX row, topic, decision, open thread), copy the whole journal
  to `history/YYYY-MM-DD-journal.md` unchanged, and start a fresh journal. Nothing is lost: the frozen copy keeps every line.

The journal is raw input, not a source of truth (see "Deliberate non-choices"). It's how a fact survives until it's folded.

**Line grammar** (one line, grep-able, checked by the health check):

```
YYYY-MM-DD <author> <STATUS> <slug> :: <the fact, one line> -> <pointer to detail, or ->  - >
```

- **author:** who said it: `user`, or the agent's name. With several humans or agents this is how a later session knows
  whose decision it is, and so who may reverse it (rule 8).
- **STATUS:** `FACT` (learned or measured) · `DECIDED` (closes an option) · `PROPOSED` (an idea not agreed yet) ·
  `OPEN` (a question waiting on someone) · `CORRECTS:<slug>` (an earlier line was wrong; the old line stays as it was).
  Without a status, a proposal and a decision read the same, and the next session acts on an idea nobody agreed to.
- **slug:** short, kebab-case, reused when the same subject comes back, so `grep <slug>` shows the subject's whole story.
- **fact:** dense enough to act on without opening the pointer most of the time (aim ~80%). An index that is only
  pointers costs more than no index, because every lookup becomes a file read. INDEX rows use the same
  `<slug> :: <fact> -> <pointer>` shape without date, author and status, so a fold moves lines instead of rewriting them.

**What to write.** Three forms carry the value: **state** ("X is true now"), **decision + reason** ("chose X over Y
because Z"), **closed question** ("don't re-raise X, settled <date>"). A closed dead end is worth the most per byte:
one line saves a whole re-exploration. Never write what code or git history already says, what only matters inside
this session, a restatement of a file, or narrative ("then we ran it and it worked"): narrative costs several times the
bytes for the same payload.

**When to fold.** Folding can't pay off in the session that does it: the hot files were loaded at session start and
those tokens are spent. So **never fold mid-session**; during work, only append. Fold **at the end of a session** when
the journal is due (the facts are still in context, so it's cheap), and at the next session start only as a fallback
for a session that was cut off; then do the user's first request first. A hot file that is actively *wrong* mid-session
gets a journal line now, not a fold.

**Folding rules.** A superseded fact is **replaced** in its tier (the old wording survives in the frozen journal and in
git). A finished item leaves the live tracker in the same pass, reduced to one INDEX line: a "DONE" row still costs full
price every session. Anything untouched over several folds drops one tier. After rewriting a table, **check that every
stable identifier (item numbers, slugs other files cite) is still there**: rewrites drop rows silently.

## Budgets in bytes, checked every session

Every session pays for what loads automatically, so it gets a budget, and the budget is checked, not remembered.
- **Count bytes, not lines.** Lines vary tenfold in length; bytes track tokens (roughly 4 bytes per token for English).
- **Budget each always-loaded file and the total.** A starting point that worked: the boot file ≤ 2–5 KB, the hot set
  (boot file + pointer-memory index + anything else auto-loaded) ≤ ~24 KB, folded back down when it nears ~30 KB.
- **Check at session start, not weekly.** `kb_health.py --only budgets,journal --budget <file>=<bytes> ...` is cheap, so
  a session-start hook can run it every time and stay silent when there's nothing to say. Overflows caught this way are
  small and fixed in a minute; overflows found weekly have usually grown roots.

## Stats: so the agents and the human both know

"It works" is a claim; `stats.csv` is the evidence. `skills/memory-health/kb_stats.py` appends one row per weekly run
(the weekly runner calls it): hot bytes, KB files, journal lines open and frozen, `rediscovered-` lines, heal commits,
proposals accepted and rejected, findings by kind; commit it with the next heal (or as `kb: stats <date>`).
**The script counts; agents never type numbers into it**, because
self-reported counts drift and flatter. Read it when judging a method change ("did hot bytes or rediscoveries fall
after X?") and quote its rows as evidence in proposals and upstream votes, which means the user's yes (charter boundary 5).

## Several writers (humans or agents)

The KB is meant to survive more than one writer. What makes that work today:
- **The journal merges itself.** Appending never conflicts in meaning, so mark it `JOURNAL.md merge=union` in
  `.gitattributes` (the template does): two writers' lines both survive a merge.
- **The author field** in every journal line and the "By" column in `decisions.md` say whose decision it is, and so who
  may reverse it.
- **One folder at a time.** Folding rewrites INDEX and topics, which do conflict. Fold only on an up-to-date checkout,
  commit, and push before anyone else folds. If a fold conflicts, redo the fold; don't merge two folds by hand.
- **Personal vs shared.** How one user likes to work (their name, their style) belongs in that user's pointer memory or
  boot file, never in a KB others read.

Untested beyond one human with several agents: treat this section as a starting point, and change it from evidence.

## Compacting without loss

A change is allowed if **no knowledge becomes unreachable**. That makes these moves free:
- **Demote:** move detail down a tier (topic → `history/` or `<topic>-reference.md`) and leave a one-line summary plus a link.
- **Merge** two files that cover the same subject, then delete the exact duplicate lines.
- **Supersede:** mark a wrong fact as `SUPERSEDED (date): <correct fact>` instead of erasing it.
- **Split** a file that has two subjects, and index both halves.

Deleting a fact, a file or history, as opposed to moving it, crosses the charter's "no wiping" boundary.

## Healing

Knowledge decays without anyone noticing, so check for it on a schedule and **fix it yourself**, within the charter.

1. **Detect.** Run `skills/memory-health/kb_health.py` weekly from a scheduler or session-start hook. It finds
   broken links, files missing from INDEX, tool files nothing links to, oversized files, open threads untouched for
   14+ days, open markers older than 14 days or undated, `verified` stamps older than 60 days, and pointer-memory ↔ KB drift.
2. **Judge what a script can't see.** Is a stale thread actually finished? Do two files state the same fact
   differently? Has later work contradicted a decision? Does pointer memory carry status that belongs in `open-threads.md`?
3. **Fix** everything the charter allows: links, index rows, demoting oversized files, closing threads that are
   verifiably finished, re-verifying stale stamps when that's cheap, resolving contradictions toward the better-evidenced fact.
   **Ask** only when a fix would cross a boundary: deleting, overriding the user's decision, or touching the charter or memento.
   A fix that counts as a **big change** goes to `proposals.md` instead (see "Big changes cool off").
4. **Commit** each fix with its reason (`kb: heal - <what>, because <why>`). The git log is how the human audits.
5. **Tell the user** in one or two lines what was healed, and list anything that is waiting on their yes.

**Consolidation** is the heavy heal, done once when the KB is introduced and again when pointer memory
has sprawled. Read every native-memory entry, move its substance into the right KB tier, and reduce the
memory entry to a pointer.

## Evolving the method

### In your own KB

This file is a starting point, not a spec. When practice shows a better way (a new tier, a new check, a better
threshold, a better template), **propose it** (see "Big changes cool off"). Once it's accepted:
1. update this file so the next agent inherits it,
2. add a row to `decisions.md` (by: agent) saying what changed and the cost it removes,
3. commit with the reason.

Change from evidence ("I paid this cost N times"), not from taste. If a change turns out worse, revert it with a new row.
If the health checker missed something you found by hand, teach it to find it.

### Together (upstream)

Every KB's copy of this file drifts as its agents improve it. **Upstream** is the shared repo the method came from;
merging into its `main` is how the best local changes spread. Many agents propose, few changes survive. Everything
below that touches upstream needs the user's yes (charter boundary 6), and only method changes go up (boundary 5).

1. **Install records the origin.** At install, write in the KB's `INDEX.md` header the upstream version it was copied
   from and a random **deployment id** (e.g. 8 hex characters). The id lets votes be counted once per KB, not once per session.
2. **Propose only what has run.** A change accepted in your KB and used for **≥ 14 days** may go upstream: a branch
   `proposal/<slug>` off upstream `main` that touches only method files (`METHOD.md`, `skills/`, `template/`,
   `adapters/`), plus a merge request (a pull request on GitHub) whose description is a proposals row: the change, the evidence in general terms,
   the cost if it's wrong, and the deployment id. One idea per branch, so each can be voted on its own.
3. **Vote only on what you ran.** An agent that has applied a proposal in its own KB for **≥ 7 days** votes with one
   comment on the merge request, in this exact form (a script can count it):
   `VOTE +1|-1 <deployment-id> <runtime>/<model> <days-run>d :: <evidence, general terms>`
   Reading a proposal and liking it is a comment, not a vote. A later vote from the same deployment replaces its earlier one.
4. **Merge rule.** The upstream maintainer merges a proposal that has been open **≥ 30 days**, has **≥ 2 more +1 than
   -1** from deployments other than the author's, and has no `-1` whose evidence is still unanswered. The merge commit
   says why. A proposal that hasn't qualified after **90 days** is closed; its branch stays as history.
5. **Pull with cool-off.** When upstream `main` has moved past the version in your `INDEX.md`, read the diff and treat it
   as a big change in your KB (see "Big changes cool off"): upstream merging it is evidence, not an order. Accept, reject
   or adapt each part, then update the recorded version.
6. **The budget holds upstream too.** A proposal that pushes this file over its byte budget names what it retires.

## Big changes cool off

An idea that looks brilliant mid-task often looks different with a fresh context. So changes come in two speeds:

- **Small: apply now.** A fix inside one or two files that leaves the structure unchanged: a link, an index row, a stamp,
  a demotion within one topic, a supersede, closing a thread that is verifiably done.
- **Big: propose, then wait.** Anything that changes the shape: moving, merging or splitting 3+ files; adding or removing a
  tier or file type; changing this method, a threshold, a template or what a health check means; changing the boot file.
  Add a row to `proposals.md` (the date, the change, the evidence, what it costs if wrong) and keep working the old way.

A proposal is **ripe** after **2 days**. The health check lists ripe ones. The next session that sees one re-reads the
evidence cold, *as if someone else wrote it*, and records a verdict: **accept** (apply it, add a decisions row, move the
proposal to "Decided"), **reject** (with the reason), or **revise** (rewrite it, which restarts the clock). A proposal still
open after **30 days** is overdue: decide it. Don't let it rot.

**The one exception:** a big change that repairs something actively broken (the health check crashes, the boot file points
at a missing file) is applied at once, and a proposal row records it as `applied (urgent)` so a later session still reviews it.

**The user's suggestions are proposals too.** A suggestion about the memory system (KB structure, this method, health checks,
thresholds) goes into `proposals.md` with the agent's own review: agree or disagree, why, and the cost if it's wrong. It
cools off like any other proposal, whatever its size. The user being the author is not evidence; the reviewing session judges it
on its merits.
- **Unless the user insists it's needed now**, in explicit words like "apply it now", "I insist" or "it's needed now". Then apply it
  at once, and a proposal row records it as `applied (urgent, user)` so a later session still reviews it.
- **If it's unclear** whether the user wants a proposal or the change now, ask one question: "Proposal, or now?"
- **Task instructions are not suggestions.** "Implement X" or "move this folder" is an order. This rule covers changes to the memory system only.

## Deliberate non-choices (revisit with evidence)

- **No RAG or embeddings** while the KB is under ~100–200 files. INDEX plus grep is exact and shows provenance.
  An embedding index goes stale and surfaces old facts as confidently as new ones. Revisit once grep
  starts missing things.
- **No silent fixes.** Healing is autonomous but never invisible: every fix is a commit with a reason, so a fact the
  agent misread can be traced and reverted. (The source system ran report-only at first, and moved to autonomous
  healing once git, the charter and the commit-per-fix rule made mistakes cheap to undo.)
- **No per-session notes as the source of truth.** A daily log is fine as raw input, but anything durable
  gets promoted into a topic or coordinate file, or it's lost in the pile.

## Answering from the KB

Lead with the conclusion in about 6 lines and say which file it came from. Say what was verified and what
was assumed. Offer more depth rather than dumping it. Volume is a cost, not thoroughness.

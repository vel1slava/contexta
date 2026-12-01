"""Health check of a memory KB and (optionally) the agent's native memory that points into it.

Usage: python -I kb_health.py --kb PATH [--memory PATH] [--memory-index MEMORY.md]
                              [--accept-oversized REL_PATH ...] [--budget PATH=BYTES ...]
                              [--only KEY,KEY] [--today YYYY-MM-DD]
--kb and --memory default to the env vars MEMORY_KB and MEMORY_POINTERS. Without --memory the drift check is skipped.
Exit code is always 0; the output is a list of findings grouped by check.
"""
import argparse
import datetime as dt
import os
import pathlib
import re
import sys

KB_DEFAULT = os.environ.get("MEMORY_KB")
MEMORY_DEFAULT = os.environ.get("MEMORY_POINTERS")

STALE_THREAD_DAYS = 14
STALE_MARKER_DAYS = 14
STALE_VERIFIED_DAYS = 60
PROPOSAL_RIPE_DAYS = 2
PROPOSAL_OVERDUE_DAYS = 30
TOPIC_MAX_LINES = 300
INDEX_MAX_LINES = 150
JOURNAL_FOLD_LINES = 30
JOURNAL_FOLD_DAYS = 14

LINK = re.compile(r"\]\(([^)#\s]+\.md)(?:#[^)]*)?\)")
DATE = re.compile(r"20\d\d-\d\d-\d\d")
VERIFIED = re.compile(r"verified (20\d\d-\d\d-\d\d)", re.IGNORECASE)
MARKER = re.compile(r"RESUME HERE|in progress|paused|parked", re.IGNORECASE)
JOURNAL_LINE = re.compile(r"20\d\d-\d\d-\d\d [\w.-]+ (FACT|DECIDED|PROPOSED|OPEN|CORRECTS:[\w-]+) [\w-]+ :: .+ (->|→) .+$")


def md_files(kb):
    return sorted(p for p in kb.rglob("*.md") if ".git" not in p.parts)


def days_since(date_text, today):
    return (today - dt.date.fromisoformat(date_text)).days


def broken_links(kb):
    for path in md_files(kb):
        for target in LINK.findall(path.read_text(encoding="utf-8")):
            if target.startswith("http"):
                continue
            if not (path.parent / target).resolve().exists():
                yield f"{path.relative_to(kb)} -> {target}"


def unindexed_files(kb):
    index = (kb / "INDEX.md").read_text(encoding="utf-8")
    for path in md_files(kb):
        relative = path.relative_to(kb).as_posix()
        if relative not in ("INDEX.md", "README.md") and path.name not in index:
            yield relative


def orphan_tools(kb):
    """Files in tools/ (any type) whose name no .md file outside themselves mentions."""
    tools = kb / "tools"
    if not tools.exists():
        return
    docs = {path: path.read_text(encoding="utf-8") for path in md_files(kb)}
    for tool in sorted(p for p in tools.rglob("*") if p.is_file() and p.name != ".gitkeep"):
        if not any(tool.name in text for path, text in docs.items() if path != tool):
            yield tool.relative_to(kb).as_posix()


def oversized_files(kb, accepted):
    for path in md_files(kb):
        if path.parts[-2] == "history" or path.relative_to(kb).as_posix() in accepted:
            continue
        lines = len(path.read_text(encoding="utf-8").splitlines())
        limit = INDEX_MAX_LINES if path.name == "INDEX.md" else TOPIC_MAX_LINES
        if lines > limit:
            yield f"{path.relative_to(kb)}: {lines} lines (limit {limit})"


def parked_files(kb):
    """Files linked from open-threads.md "## Parked": parked on purpose, so their markers aren't stale."""
    threads = kb / "open-threads.md"
    text = threads.read_text(encoding="utf-8") if threads.exists() else ""
    parked = next((s for s in re.split(r"^## ", text, flags=re.M) if s.startswith("Parked")), "")
    return {(kb / target).resolve() for target in re.findall(r"\]\(([^)#]+\.md)", parked)}


def stale_markers(kb, today):
    """Headings that say the work is open, with a date older than the threshold."""
    parked = parked_files(kb)
    for path in md_files(kb):
        if path.parts[-2] == "history" or path.name in ("open-threads.md", "decisions.md", "INDEX.md"):
            continue
        if path.resolve() in parked:
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.startswith("#") or not MARKER.search(line):
                continue
            dates = DATE.findall(line)
            if not dates:
                yield f"{path.relative_to(kb)}: undated open marker: {line.strip()}"
            elif days_since(max(dates), today) > STALE_MARKER_DAYS:
                yield f"{path.relative_to(kb)}: {days_since(max(dates), today)} days: {line.strip()}"


def stale_threads(kb, today):
    threads = kb / "open-threads.md"
    if not threads.exists():
        yield "open-threads.md is missing"
        return
    open_part = re.split(r"^## ", threads.read_text(encoding="utf-8"), flags=re.M)[0]  # rows above the first ## (Parked, Closed are skipped)
    for row in open_part.splitlines():
        cells = [cell.strip() for cell in row.strip("|").split("|")]
        if len(cells) < 6 or not DATE.fullmatch(cells[3]):
            continue
        age = days_since(cells[3], today)
        if age > STALE_THREAD_DAYS:
            yield f"{age} days untouched: {cells[0]} (waiting on {cells[2]})"


def proposals(kb, today):
    """Open proposals (rows above the first ##) ripe for a fresh-mind review, or overdue for a decision."""
    path = kb / "proposals.md"
    if not path.exists():
        return
    open_part = re.split(r"^## ", path.read_text(encoding="utf-8"), flags=re.M)[0]
    for row in open_part.splitlines():
        cells = [cell.strip() for cell in row.strip("|").split("|")]
        if len(cells) < 2 or not DATE.fullmatch(cells[0]):
            continue
        age = days_since(cells[0], today)
        if age > PROPOSAL_OVERDUE_DAYS:
            yield f"overdue ({age} days), decide it: {cells[1]}"
        elif age >= PROPOSAL_RIPE_DAYS:
            yield f"ripe ({age} days), review it cold: {cells[1]}"


def stale_verified(kb, today):
    for path in md_files(kb):
        for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for date_text in VERIFIED.findall(line):
                age = days_since(date_text, today)
                if age > STALE_VERIFIED_DAYS:
                    yield f"{path.relative_to(kb)}:{line_number}: verified {age} days ago"


def journal(kb, today):
    """JOURNAL.md: lines that break the grammar, and whether a fold is due (too many lines, or the oldest too old)."""
    path = kb / "JOURNAL.md"
    if not path.exists():
        return
    entries = [line for line in path.read_text(encoding="utf-8").splitlines() if DATE.match(line)]
    for line in entries:
        if not JOURNAL_LINE.match(line):
            yield f"breaks the grammar: {line[:100]}"
    if not entries:
        return
    oldest = days_since(min(DATE.match(line).group() for line in entries), today)
    if len(entries) > JOURNAL_FOLD_LINES or oldest > JOURNAL_FOLD_DAYS:
        yield (f"fold due: {len(entries)} lines (limit {JOURNAL_FOLD_LINES}), oldest {oldest} days "
               f"(limit {JOURNAL_FOLD_DAYS}); METHOD.md \"Capture now, fold later\"")


def budgets(kb, limits):
    """Files with a byte budget (`--budget PATH=BYTES`, PATH relative to the KB or absolute) that exceed it."""
    for spec in limits:
        name, _, limit = spec.rpartition("=")
        path = pathlib.Path(name) if pathlib.Path(name).is_absolute() else kb / name
        if not path.exists():
            yield f"{name}: missing"
            continue
        size = len(path.read_bytes())
        if size > int(limit):
            yield f"{name}: {size} B (budget {limit} B)"


def memory_drift(kb, memory, index_name):
    if memory is None or not memory.exists():
        return
    index = (memory / index_name).read_text(encoding="utf-8") if (memory / index_name).exists() else ""
    # Pointers name the KB by its folder ("kb/topics/x.md" by default, or whatever folder the user chose).
    kb_path = re.compile(re.escape(kb.resolve().name) + r"[\\/]([\w./\\-]+\.md)")
    for path in sorted(memory.glob("*.md")):
        if path.name == index_name:
            continue
        if path.name not in index:
            yield f"memory/{path.name} has no line in {index_name}"
        for target in kb_path.findall(path.read_text(encoding="utf-8")):
            relative = re.sub(r"/+", "/", target.replace("\\", "/")).lstrip("/")
            if not (kb / relative).exists():
                yield f"memory/{path.name} points to missing {kb.resolve().name}/{target}"
    for target in re.findall(r"\]\(([^)]+\.md)\)", index):
        if not (memory / target).exists():
            yield f"{index_name} points to missing memory/{target}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--kb", type=pathlib.Path, default=KB_DEFAULT, required=KB_DEFAULT is None)
    parser.add_argument("--memory", type=pathlib.Path, default=MEMORY_DEFAULT)
    parser.add_argument("--memory-index", default="MEMORY.md")
    parser.add_argument("--accept-oversized", action="append", default=[])
    parser.add_argument("--budget", action="append", default=[], metavar="PATH=BYTES",
                        help="byte budget for an always-loaded file; repeat per file")
    parser.add_argument("--only", help="comma-separated check keys, e.g. journal,budgets (cheap enough for every session)")
    parser.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today())
    args = parser.parse_args()
    args.kb = pathlib.Path(args.kb)
    args.memory = pathlib.Path(args.memory) if args.memory else None
    sys.stdout.reconfigure(encoding="utf-8")

    kb, today = args.kb, args.today
    checks = {  # key: (title, generator factory); generators are lazy, so --only skips the work too
        "links": ("Broken links", lambda: broken_links(kb)),
        "index": ("Files not mentioned in INDEX.md", lambda: unindexed_files(kb)),
        "tools": ("Tool files nothing links to", lambda: orphan_tools(kb)),
        "oversized": ("Oversized files (move detail down a tier)", lambda: oversized_files(kb, set(args.accept_oversized))),
        "budgets": ("Byte budgets exceeded (always-loaded files)", lambda: budgets(kb, args.budget)),
        "journal": ("Journal: grammar and fold", lambda: journal(kb, today)),
        "threads": (f"Open-thread rows untouched > {STALE_THREAD_DAYS} days", lambda: stale_threads(kb, today)),
        "markers": (f"Open/RESUME markers older than {STALE_MARKER_DAYS} days or undated", lambda: stale_markers(kb, today)),
        "proposals": (f"Proposals ripe (>= {PROPOSAL_RIPE_DAYS} days) or overdue (> {PROPOSAL_OVERDUE_DAYS} days)",
                      lambda: proposals(kb, today)),
        "verified": (f"'verified' stamps older than {STALE_VERIFIED_DAYS} days", lambda: stale_verified(kb, today)),
        "drift": ("Memory ↔ KB drift", lambda: memory_drift(kb, args.memory, args.memory_index)),
    }
    if args.only:
        unknown = set(args.only.split(",")) - checks.keys()
        if unknown:
            parser.error(f"unknown --only keys {sorted(unknown)}; known: {sorted(checks)}")
        checks = {key: checks[key] for key in args.only.split(",")}
    total = 0
    for title, factory in checks.values():
        findings = list(factory())
        total += len(findings)
        print(f"\n## {title}: {len(findings)}")
        for finding in findings:
            print(f"- {finding}")
    print(f"\nTotal findings: {total}")


if __name__ == "__main__":
    main()

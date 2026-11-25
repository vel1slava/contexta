"""Append one row of measured stats about a memory KB to <KB>/stats.csv (METHOD.md "Stats").

Every column is counted by this script, never self-reported by an agent, so the numbers can be trusted and compared.
One row per date: running it twice on the same day replaces that day's row. The file is cold (never auto-loaded)
and local; sharing rows upstream needs the user's yes (CHARTER.md boundary 5).

Usage: python -I kb_stats.py --kb PATH [--budget PATH=BYTES ...] [--today YYYY-MM-DD] [other kb_health args ...]
--budget takes the same specs as kb_health.py; here only the paths matter: their sizes sum to hot_bytes.
Unknown args are passed through to kb_health.py, which runs once to count findings by kind (--budget is not
forwarded: hot_bytes already measures it, and a fork of the checker may not know the flag).

Columns (counts marked * are cumulative over the KB's whole life; diff two rows for a period):
  date, hot_bytes, kb_files, journal_open, journal_frozen*, rediscovered*, heal_commits*,
  proposals_accepted*, proposals_rejected*, findings_total, findings (kind=n for each kind with findings)
"""
import argparse
import csv
import datetime as dt
import os
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
COLUMNS = ["date", "hot_bytes", "kb_files", "journal_open", "journal_frozen", "rediscovered", "heal_commits",
           "proposals_accepted", "proposals_rejected", "findings_total", "findings"]
ENTRY = re.compile(r"^20\d\d-\d\d-\d\d ")
REDISCOVERED = re.compile(r" rediscovered-[\w-]+ ::")
HEADING = re.compile(r"^## (.+): (\d+)$")


def lines_of(path):
    return path.read_text(encoding="utf-8").splitlines() if path.exists() else []


def journal_entries(kb):
    """Dated lines in the live journal, and in every frozen journal (history files with 'journal' in the name)."""
    live = [line for line in lines_of(kb / "JOURNAL.md") if ENTRY.match(line)]
    frozen = [line for path in sorted((kb / "history").glob("*")) if "journal" in path.name.lower() and path.suffix == ".md"
              for line in lines_of(path) if ENTRY.match(line)]
    return live, frozen


def heal_commits(kb):
    try:
        out = subprocess.run(["git", "-C", str(kb), "log", "--oneline", "--grep=kb: heal"], capture_output=True,
                             text=True, encoding="utf-8", timeout=30, check=True).stdout
    except (OSError, subprocess.SubprocessError):
        return ""  # not a git repo, or no git: leave the cell empty rather than guess 0
    return len(out.splitlines())


def proposal_verdicts(kb):
    """Rows under '## Decided' in proposals.md, by the verdict word in the row."""
    text = "\n".join(lines_of(kb / "proposals.md"))
    decided = text.split("## Decided", 1)[1] if "## Decided" in text else ""
    rows = [row.lower() for row in decided.splitlines() if re.match(r"\|\s*20\d\d-", row)]
    return sum("accepted" in row for row in rows), sum("rejected" in row for row in rows)


def findings(kb, passthrough):
    out = subprocess.run([sys.executable, "-I", str(HERE / "kb_health.py"), "--kb", str(kb), *passthrough],
                         capture_output=True, text=True, encoding="utf-8", timeout=60, check=True).stdout
    by_kind = {}
    for line in out.splitlines():
        match = HEADING.match(line)
        if match and int(match.group(2)):
            kind = "-".join(re.sub(r"[^\w\s]", "", match.group(1)).lower().split()[:2])
            by_kind[kind] = int(match.group(2))
    return sum(by_kind.values()), ";".join(f"{kind}={n}" for kind, n in by_kind.items())


def main():
    parser = argparse.ArgumentParser()
    kb_default = os.environ.get("MEMORY_KB")
    parser.add_argument("--kb", type=pathlib.Path, default=kb_default, required=kb_default is None)
    parser.add_argument("--budget", action="append", default=[], metavar="PATH=BYTES")
    parser.add_argument("--today", default=dt.date.today().isoformat())
    args, passthrough = parser.parse_known_args()
    kb = pathlib.Path(args.kb)

    hot = 0
    for spec in args.budget:
        path = pathlib.Path(spec.rpartition("=")[0])
        path = path if path.is_absolute() else kb / path
        hot += len(path.read_bytes()) if path.exists() else 0
    live, frozen = journal_entries(kb)
    accepted, rejected = proposal_verdicts(kb)
    total, by_kind = findings(kb, passthrough)
    row = {
        "date": args.today,
        "hot_bytes": hot if args.budget else "",
        "kb_files": sum(1 for p in kb.rglob("*.md") if ".git" not in p.parts),
        "journal_open": len(live),
        "journal_frozen": len(frozen),
        "rediscovered": sum(bool(REDISCOVERED.search(line)) for line in live + frozen),
        "heal_commits": heal_commits(kb),
        "proposals_accepted": accepted,
        "proposals_rejected": rejected,
        "findings_total": total,
        "findings": by_kind,
    }

    path = kb / "stats.csv"
    rows = list(csv.DictReader(path.open(encoding="utf-8", newline=""))) if path.exists() else []
    rows = [r for r in rows if r.get("date") != row["date"]] + [row]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"stats.csv: {row}")


if __name__ == "__main__":
    main()

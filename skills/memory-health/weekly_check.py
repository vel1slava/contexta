"""At most once every N days, run kb_health.py and print its summary for the agent to heal.

Wire it to a session-start hook or a scheduler. Extra args are passed through to kb_health.py.
Usage: python -I weekly_check.py [--format text|claude-hook] [--every DAYS] [kb_health args...]
"""
import argparse
import datetime
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STAMP = HERE / ".last_weekly_run"
NOTE = ("If there are findings, run the memory-health skill: heal what CHARTER.md allows, commit each fix with its "
        "reason, then tell the user in one or two lines.")


def due(today, every):
    try:
        last = datetime.date.fromisoformat(STAMP.read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        return True
    return (today - last).days >= every


def summary(passthrough):
    out = subprocess.run([sys.executable, "-I", str(HERE / "kb_health.py"), *passthrough], capture_output=True,
                         text=True, encoding="utf-8", timeout=60, check=True).stdout
    return [line for line in out.splitlines() if line.startswith("## ") or line.startswith("Total")]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--format", choices=["text", "claude-hook"], default="text")
    parser.add_argument("--every", type=int, default=7)
    args, passthrough = parser.parse_known_args()
    sys.stdout.reconfigure(encoding="utf-8")
    today = datetime.date.today()
    if not due(today, args.every):
        return
    context = f"Weekly KB health check (ran {today}):\n" + "\n".join(summary(passthrough)) + "\n" + NOTE
    STAMP.write_text(today.isoformat(), encoding="utf-8")
    try:  # one measured row per weekly run (METHOD.md "Stats"); a stats failure never blocks the health summary
        subprocess.run([sys.executable, "-I", str(HERE / "kb_stats.py"), *passthrough], capture_output=True,
                       timeout=90, check=True)
    except (OSError, subprocess.SubprocessError):
        context += "\n(kb_stats.py failed: run it by hand to see why.)"
    if args.format == "claude-hook":
        context = json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": context}})
    print(context)


if __name__ == "__main__":
    main()

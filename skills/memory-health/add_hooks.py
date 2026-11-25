"""Merge the memory's SessionStart hooks into a Claude Code settings.json, safely (adapters/claude-code.md).

Backs the file up first, keeps every key already there, and adds the commands as one SessionStart entry. Running it
again with the same commands changes nothing. Creates the file if it doesn't exist.

Usage: python -I add_hooks.py --settings <path to settings.json> --hook "<command>" [--hook "<command>" ...]
Each --hook may end with "@<timeout seconds>" (default 60).
"""
import argparse
import datetime as dt
import json
import pathlib
import shutil
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--settings", type=pathlib.Path, required=True)
    parser.add_argument("--hook", action="append", required=True)
    args = parser.parse_args()
    path = args.settings

    settings = {}
    if path.exists():
        backup = path.with_name(f"{path.name}.bak-{dt.date.today().isoformat()}")
        if not backup.exists():
            shutil.copy2(path, backup)
            print(f"backed up to {backup}")
        text = path.read_text(encoding="utf-8").strip()
        settings = json.loads(text) if text else {}  # invalid JSON stops here, before anything is written

    entries = settings.setdefault("hooks", {}).setdefault("SessionStart", [])
    existing = {hook.get("command") for entry in entries for hook in entry.get("hooks", [])}
    new = []
    for spec in args.hook:
        command, _, timeout = spec.rpartition("@") if spec.rpartition("@")[2].isdigit() else (spec, "", "60")
        if command not in existing:
            new.append({"type": "command", "timeout": int(timeout), "command": command})
    if new:
        entries.append({"hooks": new})
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"{len(new)} hook(s) added, {len(args.hook) - len(new)} already present: {path}")


if __name__ == "__main__":
    main()

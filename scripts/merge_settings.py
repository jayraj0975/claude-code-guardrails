#!/usr/bin/env python3
"""Non-destructively append example hook entries to a project settings file."""
import argparse
import json
import shutil
import sys
from pathlib import Path

def merge(existing, incoming):
    out = dict(existing)
    for key, value in incoming.items():
        if key != "hooks":
            out.setdefault(key, value)
            continue
        hooks = dict(out.get("hooks", {}))
        for event, entries in value.items():
            current = list(hooks.get(event, []))
            seen = {json.dumps(entry, sort_keys=True) for entry in current}
            current.extend(entry for entry in entries if json.dumps(entry, sort_keys=True) not in seen)
            hooks[event] = current
        out["hooks"] = hooks
    return out

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--target", required=True, type=Path)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    incoming = json.loads(args.source.read_text(encoding="utf-8"))
    try: existing = json.loads(args.target.read_text(encoding="utf-8")) if args.target.exists() else {}
    except json.JSONDecodeError as exc:
        print("Refusing to replace invalid JSON: %s" % exc, file=sys.stderr); return 2
    merged = merge(existing, incoming)
    if args.dry_run:
        print("Would merge %s hook event(s) into %s." % (len(incoming.get("hooks", {})), args.target)); return 0
    args.target.parent.mkdir(parents=True, exist_ok=True)
    if args.target.exists():
        backup = args.target.with_suffix(args.target.suffix + ".guardrails-backup")
        shutil.copy2(args.target, backup)
        print("Backup: %s" % backup)
    args.target.write_text(json.dumps(merged, indent=2) + "\n", encoding="utf-8")
    print("Merged settings: %s" % args.target)
    return 0

if __name__ == "__main__": raise SystemExit(main())

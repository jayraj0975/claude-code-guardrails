#!/usr/bin/env python3
"""Save non-sensitive repository state before Claude Code compacts context."""
from datetime import datetime, timezone
import subprocess
from common import payload, project_root, state_dir

def run(root, *args):
    try: return subprocess.check_output(args, cwd=root, text=True, stderr=subprocess.DEVNULL, timeout=3).strip()
    except (OSError, subprocess.SubprocessError): return "unavailable"

def main() -> None:
    root = project_root(payload()); now = datetime.now(timezone.utc)
    text = "# Pre-compact repository checkpoint\n\n- UTC: %s\n- Branch: %s\n- Status:\n```\n%s\n```\n- Diff stat:\n```\n%s\n```\n" % (now.isoformat(), run(root, "git", "branch", "--show-current"), run(root, "git", "status", "--short") or "clean", run(root, "git", "diff", "--stat") or "none")
    try: (state_dir(root) / "PRECOMPACT_NOTE.md").write_text(text, encoding="utf-8")
    except OSError: pass

if __name__ == "__main__": main()

#!/usr/bin/env python3
"""Print compact repository context for Claude at session start or resume."""
import subprocess
from common import payload, project_root

def run(root, *args):
    try: return subprocess.check_output(args, cwd=root, text=True, stderr=subprocess.DEVNULL, timeout=3).strip()
    except (OSError, subprocess.SubprocessError): return "unavailable"

def main() -> None:
    root = project_root(payload())
    print("Guardrails context: branch=%s | status=%s | recent=%s" % (run(root, "git", "branch", "--show-current"), run(root, "git", "status", "--short", "--untracked-files=no")[:240] or "clean", run(root, "git", "log", "-1", "--oneline")))

if __name__ == "__main__": main()

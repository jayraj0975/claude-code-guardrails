#!/usr/bin/env python3
"""Prevent incidental lockfile churn unless the developer deliberately opts in."""
import os
import re
from common import block, payload, tool_input

LOCKFILE = re.compile(r"(?:package-lock\.json|npm-shrinkwrap\.json|pnpm-lock\.yaml|yarn\.lock|bun\.lockb|poetry\.lock|Pipfile\.lock|uv\.lock|Cargo\.lock|composer\.lock)$", re.I)

def main() -> None:
    if os.environ.get("GUARDRAILS_ALLOW_LOCKFILE") == "1": return
    inp = tool_input(payload()); file_path = str(inp.get("file_path", "")); command = str(inp.get("command", ""))
    if LOCKFILE.search(file_path):
        block("LOCKFILE CHANGE", "Lockfiles change only with an intentional dependency update. Re-run with GUARDRAILS_ALLOW_LOCKFILE=1 after review.")
    if command and LOCKFILE.search(command) and re.search(r"(?:>|tee|sed\s+-i|rm\s|mv\s)", command):
        block("LOCKFILE CHANGE", "A command appears to change a lockfile. Review the dependency delta and opt in explicitly.")

if __name__ == "__main__": main()

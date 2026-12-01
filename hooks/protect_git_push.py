#!/usr/bin/env python3
"""Block history-rewriting and direct protected-branch pushes."""
import re
from common import block, payload, tool_input


def main() -> None:
    command = str(tool_input(payload()).get("command", ""))
    if not re.search(r"\bgit\s+push\b", command):
        return
    if re.search(r"(?:--force(?:-with-lease)?|\s-f(?:\s|$))", command):
        block("FORCE PUSH", "Force-push can destroy shared history. Open a reviewed PR or ask a human to do it.")
    if re.search(r"\bgit\s+push(?:\s+\S+)?\s+(?:HEAD:)?(?:main|master)\b", command):
        block("PROTECTED BRANCH PUSH", "Direct pushes to main/master are blocked. Push a feature branch and use review.")


if __name__ == "__main__": main()

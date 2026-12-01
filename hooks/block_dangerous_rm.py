#!/usr/bin/env python3
"""Block recursive deletes that target outside the current project."""
import re
from common import block, payload, project_root, safe_rel, tool_input


def main() -> None:
    data = payload(); command = str(tool_input(data).get("command", "")); root = project_root(data)
    if not command:
        return
    # Only inspect explicit destructive forms; this is a guardrail, not a shell parser.
    match = re.search(r"\brm\s+(?:-[A-Za-z]*[rR][A-Za-z]*\s+|--recursive\s+)(?:-[A-Za-z]*[fF][A-Za-z]*\s+|--force\s+)?([^;&|\n]+)", command)
    if match:
        targets = [item.strip("'\" ") for item in match.group(1).split() if not item.startswith("-")]
        if any(target in {"/", "~", ".."} or not safe_rel(target, root) for target in targets):
            block("OUTSIDE-REPO DELETE", "Recursive delete escapes this repository. Use a project-relative, reviewed target.")
    if re.search(r"\bfind\s+/(?:\s|$).*?-delete\b", command):
        block("OUTSIDE-REPO DELETE", "find / ... -delete is not allowed from Claude Code.")


if __name__ == "__main__": main()

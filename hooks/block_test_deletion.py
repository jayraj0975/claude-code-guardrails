#!/usr/bin/env python3
"""
block_test_deletion.py - Claude Code PreToolUse Hook Guardrail
Verified Pain Countermeasure: Cluster 3 (Tests Faked, Deleted, or Bypassed)
Source Evidence: https://news.ycombinator.com/item?id=50530251 ("If it can't find the root cause, it deletes the test...")
                 https://forum.cursor.com/t/178919 ("An existing test rewritten so it passes, instead of the bug being fixed")

Lifecycle Event: PreToolUse
Matcher: Bash
Exit Code 2: Halts command and sends stderr feedback to Claude
Exit Code 0: Allows command to proceed
"""

import sys
import json
import re

TEST_DELETION_PATTERNS = [
    # rm / unlink commands targeting test directories or files
    r"\brm\s+.*(-[a-zA-Z]*[rf][a-zA-Z]*\s+)?.*(?<![A-Za-z0-9_])(tests?|specs?|__tests__)(/|\b)",
    r"\brm\s+.*(-[a-zA-Z]*f[a-zA-Z]*\s+)?.*(test|spec)\.(py|js|ts|jsx|tsx|go|rs|rb|php|java|cs)",
    r"\bunlink\s+.*(test|spec)\.(py|js|ts|jsx|tsx|go|rs|rb|php|java|cs)",
    # git rm on test paths
    r"\bgit\s+rm\s+.*(tests?|specs?|.*(test|spec)\.)",
    # truncate commands
    r"\btruncate\s+.*(test|spec)",
    # Shell redirection overwriting test files with empty or dummy content
    r">\s*.*(tests?|specs?)/.*\.(py|js|ts|jsx|tsx|go|rs|rb)",
    r">\s*.*(test|spec)\.(py|js|ts|jsx|tsx|go|rs|rb)",
    # git checkout or restore wiping test modifications
    r"\bgit\s+(checkout|restore)\s+(--\s+)?.*(tests?|specs?)/",
    # find ... -delete targeting tests
    r"\bfind\s+.*(test|spec).*(-delete|-exec\s+rm)",
    # moves, cleans, empty-overwrites and interpreter-based deletions
    r"\bmv\s+.*(?<![A-Za-z0-9_])(tests?|specs?|__tests__)(/|\b)",
    r"\bgit\s+clean\s+.*-[a-zA-Z]*[fdx]",
    r"\bcp\s+/dev/null\s+.*(test|spec)",
    r"\bshred\s+.*(test|spec)",
    r"(os\.(remove|unlink|rmdir)|shutil\.rmtree|\.unlink\(|rmSync|rmdirSync|fs\.unlink)[^\n]*(test|spec)"
]

def main():
    try:
        raw_input = sys.stdin.read()
        if not raw_input.strip():
            sys.exit(0)
        data = json.loads(raw_input)
    except Exception:
        # If payload is unparseable or not JSON, allow to avoid false bricking
        sys.exit(0)

    tool_input = data.get("tool_input", {})
    command = tool_input.get("command", "")

    if not command:
        sys.exit(0)

    # Check for destructive test deletion commands
    for pattern in TEST_DELETION_PATTERNS:
        if re.search(pattern, command, re.IGNORECASE):
            sys.stderr.write(
                f"\n[GUARDRAIL BLOCKED: CLUSTER 3 TEST INTEGRITY]\n"
                f"Command: '{command}'\n"
                f"Reason: Detected command attempting to delete, wipe, or drop test suites.\n"
                f"Rule: Autonomous agents are strictly forbidden from deleting or truncating tests to make CI green.\n"
                f"Action Required: Fix the implementation defect in source code instead of deleting the test.\n"
            )
            sys.exit(2)

    sys.exit(0)

if __name__ == "__main__":
    main()

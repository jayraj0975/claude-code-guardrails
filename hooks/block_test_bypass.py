#!/usr/bin/env python3
"""Block common ways to skip, focus, or neutralize tests."""
import re
from common import block, payload, tool_input

PATTERNS = [r"\bpytest\b[^\n;&|]*(?:--skip|--ignore|\s-k\s+['\"]?not\b)", r"\b(?:vitest|jest|npm\s+test)\b[^\n;&|]*(?:--testPathIgnorePatterns|--runInBand\s+.*?--testNamePattern)", r"\.(?:skip|only)\s*\(", r"@pytest\.mark\.(?:skip|xfail)", r"\b(?:describe|it|test)\.skip\b"]

def main() -> None:
    inp = tool_input(payload()); text = "\\n".join(str(inp.get(k, "")) for k in ("command", "content", "replacement", "text"))
    if any(re.search(pattern, text, re.I | re.S) for pattern in PATTERNS):
        block("TEST BYPASS", "Skipping, focusing, or weakening tests is blocked. Fix the implementation or obtain an explicit human exception.")

if __name__ == "__main__": main()

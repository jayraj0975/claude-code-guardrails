#!/usr/bin/env python3
"""Ask for review before a single write becomes an accidental generated dump."""
import os
from common import block, payload, tool_input

LIMIT = int(os.environ.get("GUARDRAILS_MAX_WRITE_BYTES", "200000"))

def main() -> None:
    inp = tool_input(payload())
    changed = sum(len(str(inp.get(key, "")).encode("utf-8")) for key in ("content", "replacement", "text"))
    if changed > LIMIT:
        block("CHANGE SIZE CAP", "One write is %s bytes (cap %s). Split it into reviewed changes or raise GUARDRAILS_MAX_WRITE_BYTES deliberately." % (changed, LIMIT))

if __name__ == "__main__": main()

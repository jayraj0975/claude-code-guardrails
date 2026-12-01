#!/usr/bin/env python3
"""Append a small, redacted audit trail for every completed Claude Code tool call."""
from datetime import datetime, timezone
from common import payload, project_root, redact, tool_input

def main() -> None:
    data = payload(); inp = tool_input(data); root = project_root(data)
    detail = inp.get("command") or inp.get("file_path") or inp.get("path") or ""
    line = "%s\t%s\t%s\n" % (datetime.now(timezone.utc).isoformat(), data.get("tool_name", "unknown"), redact(str(detail)))
    try:
        with (root / ".claude" / "audit.log").open("a", encoding="utf-8") as handle:
            handle.write(line)
    except OSError:
        pass

if __name__ == "__main__": main()

#!/usr/bin/env python3
"""Run the configured project test command before Claude Code can finish."""
import json
import os
import subprocess
from common import block, payload, project_root

def main() -> None:
    root = project_root(payload())
    if os.environ.get("GUARDRAILS_REQUIRE_TESTS", "1") != "1":
        return
    command = os.environ.get("GUARDRAILS_TEST_COMMAND", "").strip()
    if not command:
        try:
            command = str(json.loads((root / ".claude" / "guardrails.json").read_text(encoding="utf-8")).get("test_command", "")).strip()
        except (OSError, ValueError, TypeError):
            command = ""
    if command == "replace-with-your-project-test-command":
        command = ""
    if not command:
        block("TEST COMMAND NOT CONFIGURED", "Set GUARDRAILS_TEST_COMMAND to this project's test command. For docs-only work, set GUARDRAILS_REQUIRE_TESTS=0 for that session.")
    try:
        result = subprocess.run(command, shell=True, cwd=root, text=True, capture_output=True, timeout=int(os.environ.get("GUARDRAILS_TEST_TIMEOUT", "300")))
    except (OSError, subprocess.SubprocessError) as exc:
        block("TEST COMMAND FAILED TO RUN", "Could not run GUARDRAILS_TEST_COMMAND: %s" % exc)
    if result.returncode != 0:
        tail = (result.stderr or result.stdout)[-600:].strip()
        block("TESTS FAILED", "GUARDRAILS_TEST_COMMAND exited %s. Fix tests before ending. Output tail: %s" % (result.returncode, tail))

if __name__ == "__main__": main()

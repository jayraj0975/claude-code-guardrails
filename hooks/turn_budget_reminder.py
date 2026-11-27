#!/usr/bin/env python3
"""
turn_budget_reminder.py - Claude Code PreToolUse / UserPromptSubmit Hook Guardrail
Verified Pain Countermeasure: Cluster 5 (Runaway Tokens & Infinite Loops)
Source Evidence: https://github.com/anthropics/claude-code/issues/112582 ("Infinite loop consuming 80% of account quota...")
                 https://forum.cursor.com/t/179284 ("Agent starts a run and spends tokens without any input from me")

Lifecycle Event: PreToolUse (to count & block runaway tool calls) or UserPromptSubmit (with --reset)
Matcher: *
Exit Code 2: Halts autonomous loop when budget cap is exceeded (circuit breaker)
Exit Code 0: Allows tool call to proceed (emits budget reminder at threshold)
"""

import sys
import os
import json
import time
from pathlib import Path

DEFAULT_WARN_TURNS = 10
DEFAULT_MAX_TURNS = 20

def get_state_file() -> Path:
    repo_root = Path(os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd()))
    state_dir = repo_root / ".claude" / "state"
    try:
        state_dir.mkdir(parents=True, exist_ok=True)
        return state_dir / "turn_budget.json"
    except Exception:
        # Fallback to temp directory if project dir is read-only
        return Path("/tmp") / f"claude_turn_budget_{os.getuid()}.json"

def load_state(path: Path) -> dict:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"consecutive_turns": 0, "session_start": time.time(), "last_update": time.time()}

def save_state(path: Path, state: dict) -> None:
    try:
        path.write_text(json.dumps(state, indent=2), encoding="utf-8")
    except Exception:
        pass

def main():
    state_path = get_state_file()
    state = load_state(state_path)

    # If called with --reset (e.g. from UserPromptSubmit hook when user enters a prompt)
    if "--reset" in sys.argv:
        state["consecutive_turns"] = 0
        state["last_update"] = time.time()
        save_state(state_path, state)
        sys.exit(0)

    # Read stdin payload if available
    tool_name = "Unknown"
    try:
        raw = sys.stdin.read()
        if raw.strip():
            payload = json.loads(raw)
            tool_name = payload.get("tool_name", "Unknown")
    except Exception:
        pass

    # Increment consecutive autonomous turn count
    state["consecutive_turns"] = state.get("consecutive_turns", 0) + 1
    state["last_tool"] = tool_name
    state["last_update"] = time.time()
    turns = state["consecutive_turns"]
    save_state(state_path, state)

    warn_threshold = DEFAULT_WARN_TURNS
    max_threshold = DEFAULT_MAX_TURNS

    # Circuit Breaker: Hard stop when runaway loops occur
    if turns >= max_threshold:
        sys.stderr.write(
            f"\n[GUARDRAIL CIRCUIT BREAKER: CLUSTER 5 RUNAWAY TOKEN / INFINITE LOOP PREVENTION]\n"
            f"Autonomous Turn Count: {turns} consecutive tool calls without developer prompt.\n"
            f"Reason: Prevented unattended token burn exhausting subscription quotas.\n"
            f"Action Required: Agent loop paused. Summarize current progress, passing tests, and wait for developer confirmation.\n"
        )
        sys.exit(2)

    # Early reminder threshold
    elif turns == warn_threshold:
        sys.stderr.write(
            f"\n[BUDGET REMINDER: CLUSTER 5]\n"
            f"Notice: Agent has executed {turns} consecutive autonomous tool calls.\n"
            f"Guideline: Ensure you are making smallest-diff changes and verifying results to avoid burning token budget.\n"
        )
        sys.exit(0)

    sys.exit(0)

if __name__ == "__main__":
    main()

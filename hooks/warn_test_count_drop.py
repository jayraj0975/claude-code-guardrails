#!/usr/bin/env python3
"""
warn_test_count_drop.py - Claude Code PostToolUse/PreToolUse Hook Guardrail
Verified Pain Countermeasure: Cluster 3 (Tests Faked, Deleted, or Bypassed)
Source Evidence: https://news.ycombinator.com/item?id=50521698 ("The tests an agent writes in my repo pass and protect nothing...")
                 https://forum.cursor.com/t/178919 ("An existing test rewritten so it passes, instead of the bug being fixed")

Lifecycle Event: PostToolUse (or PreToolUse)
Matcher: Bash|Edit|Write
Options: --strict (exits with code 2 to block if test count dropped)
Standard: exits 0 with high-visibility warning to stderr
"""

import sys
import os
import re
from pathlib import Path

# Directories to ignore
IGNORE_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", ".next", "coverage"}

# File extensions for tests
TEST_EXTENSIONS = {".py", ".js", ".ts", ".jsx", ".tsx", ".go", ".rs", ".rb", ".php"}

def count_tests_in_repo(repo_root: Path) -> int:
    count = 0
    py_pattern = re.compile(r"^\s*def\s+test_\w+", re.MULTILINE)
    js_pattern = re.compile(r"\b(it|test)\s*\(\s*['\"`]", re.MULTILINE)
    go_pattern = re.compile(r"^\s*func\s+Test\w+", re.MULTILINE)

    for root, dirs, files in os.walk(repo_root):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS and not d.startswith(".")]
        for file in files:
            path = Path(root) / file
            if path.suffix.lower() not in TEST_EXTENSIONS:
                continue
            
            # Check if file is in test dir or has test/spec in filename
            is_test_file = (
                "test" in path.name.lower() or 
                "spec" in path.name.lower() or 
                "tests" in path.parts or 
                "test" in path.parts or 
                "__tests__" in path.parts
            )
            if not is_test_file:
                continue

            try:
                content = path.read_text(encoding="utf-8", errors="ignore")
                if path.suffix == ".py":
                    count += len(py_pattern.findall(content))
                elif path.suffix in {".js", ".ts", ".jsx", ".tsx"}:
                    count += len(js_pattern.findall(content))
                elif path.suffix == ".go":
                    count += len(go_pattern.findall(content))
                else:
                    # Generic fallback: lines starting with test
                    count += len(re.findall(r"\btest\w+\b", content, re.IGNORECASE))
            except Exception:
                continue

    return count

def main():
    strict_mode = "--strict" in sys.argv
    repo_root = Path(os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd()))
    state_dir = repo_root / ".claude" / "state"
    state_dir.mkdir(parents=True, exist_ok=True)
    baseline_file = state_dir / "test_count_baseline.txt"

    current_count = count_tests_in_repo(repo_root)

    if not baseline_file.exists():
        # Initialize baseline
        baseline_file.write_text(str(current_count), encoding="utf-8")
        sys.exit(0)

    try:
        baseline_count = int(baseline_file.read_text(encoding="utf-8").strip())
    except Exception:
        baseline_file.write_text(str(current_count), encoding="utf-8")
        sys.exit(0)

    if current_count < baseline_count:
        dropped = baseline_count - current_count
        msg = (
            f"\n[GUARDRAIL WARNING: CLUSTER 3 TEST COUNT DROP DETECTED]\n"
            f"Baseline test count: {baseline_count}\n"
            f"Current test count:  {current_count} (DROPPED by {dropped} tests!)\n"
            f"Alert: An agent action reduced the total number of test cases.\n"
            f"Verify that tests were not commented out or deleted to bypass test failures.\n"
        )
        sys.stderr.write(msg)
        if strict_mode:
            sys.exit(2)
    elif current_count > baseline_count:
        # Update baseline upwards as new legitimate tests are added
        baseline_file.write_text(str(current_count), encoding="utf-8")

    sys.exit(0)

if __name__ == "__main__":
    main()

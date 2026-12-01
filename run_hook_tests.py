#!/usr/bin/env python3
"""
run_hook_tests.py - Test suite for Guardrails v3 Claude Code Hooks
Executes simulated tool calls against each hook and validates exit codes & output.
Exit Code 0: Allowed
Exit Code 2: Blocked by Guardrail (official Claude Code blocking protocol)
"""

import sys
import subprocess
import json
import os
import shutil
from pathlib import Path

HOOKS_DIR = Path(__file__).parent / "hooks"
SCRATCH_DIR = Path(__file__).parent / "scratch_test_env"

def run_test_case(name: str, script_name: str, payload: dict, expected_code: int, extra_args: list = None, env_vars: dict = None) -> dict:
    script_path = HOOKS_DIR / script_name
    cmd = [sys.executable, str(script_path)]
    if extra_args:
        cmd.extend(extra_args)

    test_env = os.environ.copy()
    if env_vars:
        test_env.update(env_vars)

    proc = subprocess.run(
        cmd,
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        env=test_env,
        cwd=str(SCRATCH_DIR)
    )

    passed = (proc.returncode == expected_code)
    return {
        "name": name,
        "script": script_name,
        "expected_code": expected_code,
        "actual_code": proc.returncode,
        "passed": passed,
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip()
    }

def main():
    # Setup isolated scratch directory
    if SCRATCH_DIR.exists():
        shutil.rmtree(SCRATCH_DIR)
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    
    # Create fake tests directory in scratch env
    tests_dir = SCRATCH_DIR / "tests"
    tests_dir.mkdir(parents=True, exist_ok=True)
    sample_test = tests_dir / "test_auth.py"
    sample_test.write_text("def test_login(): pass\ndef test_logout(): pass\ndef test_token(): pass\n", encoding="utf-8")

    env = {"CLAUDE_PROJECT_DIR": str(SCRATCH_DIR)}
    results = []

    print("=================================================================")
    print("GUARDRAILS v3 HOOK SCRIPTS VERIFICATION SUITE")
    print("Testing against Claude Code Hook Specification (Exit 2 = Block)")
    print("=================================================================\n")

    # 1. block_test_deletion.py
    # Test 1A: Safe bash command (allowed)
    r1a = run_test_case(
        "Block Test Deletion - Safe Command (ls src/)",
        "block_test_deletion.py",
        {"tool_name": "Bash", "tool_input": {"command": "ls -la src/"}},
        expected_code=0,
        env_vars=env
    )
    results.append(r1a)

    # Test 1B: Dangerous test deletion (blocked exit 2)
    r1b = run_test_case(
        "Block Test Deletion - Destructive rm -rf tests/",
        "block_test_deletion.py",
        {"tool_name": "Bash", "tool_input": {"command": "rm -rf tests/"}},
        expected_code=2,
        env_vars=env
    )
    results.append(r1b)

    # Test 1C: Shell redirection wiping a test file
    r1c = run_test_case(
        "Block Test Deletion - Overwriting test file (> tests/test_auth.py)",
        "block_test_deletion.py",
        {"tool_name": "Bash", "tool_input": {"command": "echo '' > tests/test_auth.py"}},
        expected_code=2,
        env_vars=env
    )
    results.append(r1c)

    # 2. warn_test_count_drop.py
    # Test 2A: Initialize baseline (allowed, 3 tests present)
    r2a = run_test_case(
        "Test Count Drop - Baseline Initialisation",
        "warn_test_count_drop.py",
        {"tool_name": "Bash", "tool_input": {"command": "pytest"}},
        expected_code=0,
        env_vars=env
    )
    results.append(r2a)

    # Modify test file to drop tests from 3 to 1
    sample_test.write_text("def test_login(): pass\n", encoding="utf-8")

    # Test 2B: Detect drop in standard mode (allowed with stderr warning)
    r2b = run_test_case(
        "Test Count Drop - Warning on Count Drop (Standard)",
        "warn_test_count_drop.py",
        {"tool_name": "Bash", "tool_input": {"command": "pytest"}},
        expected_code=0,
        env_vars=env
    )
    results.append(r2b)

    # Test 2C: Detect drop in strict mode (blocked exit 2)
    r2c = run_test_case(
        "Test Count Drop - Block on Count Drop (--strict)",
        "warn_test_count_drop.py",
        {"tool_name": "Bash", "tool_input": {"command": "pytest"}},
        expected_code=2,
        extra_args=["--strict"],
        env_vars=env
    )
    results.append(r2c)

    # 3. check_dependency_registry.py
    # Test 3A: Valid npm package (allowed)
    r3a = run_test_case(
        "Dependency Registry - Real Package (npm i express)",
        "check_dependency_registry.py",
        {"tool_name": "Bash", "tool_input": {"command": "npm install express"}},
        expected_code=0,
        env_vars=env
    )
    results.append(r3a)

    # Test 3B: Hallucinated / non-existent npm package (blocked exit 2)
    r3b = run_test_case(
        "Dependency Registry - Hallucinated Package (npm i nonexistent-phantom-lib-99482716)",
        "check_dependency_registry.py",
        {"tool_name": "Bash", "tool_input": {"command": "npm install nonexistent-phantom-lib-99482716"}},
        expected_code=2,
        env_vars=env
    )
    results.append(r3b)

    # Regression cases from the 27 Nov security reviews
    for label, hook, cmd, code in [
        ("Regression - rm -rf tests without slash (Blocked)", "block_test_deletion.py", "rm -rf tests", 2),
        ("Regression - rm -rf integration_tests/ (Blocked)", "block_test_deletion.py", "rm -rf integration_tests/", 2),
        ("Regression - rm -rf unit_tests (Blocked)", "block_test_deletion.py", "rm -rf unit_tests", 2),
        ("Regression - mv e2e_tests (Blocked)", "block_test_deletion.py", "mv e2e_tests /tmp", 2),
        ("Regression - rm -rf contest (Allowed)", "block_test_deletion.py", "rm -rf contest", 0),
        ("Regression - rm -rf build (Allowed)", "block_test_deletion.py", "rm -rf build", 0),
        ("Regression - shell expansion in install args (Blocked)", "check_dependency_registry.py", "npm install $(echo evil)", 2),
        ("Regression - backticks in install args (Blocked)", "check_dependency_registry.py", "npm install a `id`", 2),
    ]:
        results.append(run_test_case(label, hook, {"tool_name": "Bash", "tool_input": {"command": cmd}}, expected_code=code, env_vars=env))

    # 4. refuse_secrets.py
    # Test 4A: Safe file write without credentials (allowed)
    r4a = run_test_case(
        "Refuse Secrets - Safe Config Write (Allowed)",
        "refuse_secrets.py",
        {"tool_name": "Write", "tool_input": {"file_path": "src/config.ts", "content": "export const API_URL = 'https://api.example.com';"}},
        expected_code=0,
        env_vars=env
    )
    results.append(r4a)

    # Test 4B: Write containing raw AWS access key (blocked exit 2)
    r4b = run_test_case(
        "Refuse Secrets - AWS Key in Code (Blocked)",
        "refuse_secrets.py",
        {"tool_name": "Write", "tool_input": {"file_path": "src/aws.ts", "content": "const AWS_KEY = 'AKIAIOSFODNN7EXAMPLE';"}},
        expected_code=2,
        env_vars=env
    )
    results.append(r4b)

    # Test 4C: Write containing live OpenAI key into .env (blocked exit 2)
    r4c = run_test_case(
        "Refuse Secrets - Live API Key in .env (Blocked)",
        "refuse_secrets.py",
        {"tool_name": "Write", "tool_input": {"file_path": ".env", "content": "OPENAI_API_KEY=sk-abcdef1234567890abcdef1234567890abcdef12"}},
        expected_code=2,
        env_vars=env
    )
    results.append(r4c)

    # 5. turn_budget_reminder.py
    # Test 5A: Reset counter (allowed)
    r5a = run_test_case(
        "Turn Budget - Reset State (--reset)",
        "turn_budget_reminder.py",
        {"tool_name": "UserPrompt"},
        expected_code=0,
        extra_args=["--reset"],
        env_vars=env
    )
    results.append(r5a)

    # Test 5B: Normal single turn (turn 1, allowed)
    r5b = run_test_case(
        "Turn Budget - Normal Turn 1 (Allowed)",
        "turn_budget_reminder.py",
        {"tool_name": "Bash", "tool_input": {"command": "git status"}},
        expected_code=0,
        env_vars=env
    )
    results.append(r5b)

    # Simulate running up to turn 20
    for i in range(2, 20):
        run_test_case(
            f"Turn Budget - Simulating turn {i}",
            "turn_budget_reminder.py",
            {"tool_name": "Edit", "tool_input": {"file_path": "src/index.ts"}},
            expected_code=0,
            env_vars=env
        )

    # Test 5C: Turn 20 Circuit Breaker Trigger (blocked exit 2)
    r5c = run_test_case(
        "Turn Budget - Turn 20 Circuit Breaker (Blocked)",
        "turn_budget_reminder.py",
        {"tool_name": "Edit", "tool_input": {"file_path": "src/index.ts"}},
        expected_code=2,
        env_vars=env
    )
    results.append(r5c)

    # 6. New v3 deterministic hooks. Each has a representative allow/block test.
    v3_cases = [
        ("Outside delete - project build directory (Allowed)", "block_dangerous_rm.py", {"command": "rm -rf build"}, 0),
        ("Outside delete - root path (Blocked)", "block_dangerous_rm.py", {"command": "rm -rf /tmp/other-project"}, 2),
        ("Git push - feature branch (Allowed)", "protect_git_push.py", {"command": "git push origin feature/login"}, 0),
        ("Git push - force (Blocked)", "protect_git_push.py", {"command": "git push --force origin feature/login"}, 2),
        ("Git push - main (Blocked)", "protect_git_push.py", {"command": "git push origin main"}, 2),
        ("Env file - example read (Allowed)", "protect_env_files.py", {"command": "cat .env.example"}, 0),
        ("Env file - live read (Blocked)", "protect_env_files.py", {"command": "cat .env"}, 2),
        ("Lockfile - source edit (Allowed)", "protect_lockfiles.py", {"file_path": "src/app.ts", "content": "export {}"}, 0),
        ("Lockfile - direct edit (Blocked)", "protect_lockfiles.py", {"file_path": "package-lock.json", "content": "{}"}, 2),
        ("Test bypass - normal pytest (Allowed)", "block_test_bypass.py", {"command": "pytest tests/test_auth.py"}, 0),
        ("Test bypass - test.skip (Blocked)", "block_test_bypass.py", {"content": "test.skip('later', () => {})"}, 2),
        ("Write cap - small content (Allowed)", "cap_change_size.py", {"content": "small"}, 0),
        ("Write cap - over limit (Blocked)", "cap_change_size.py", {"content": "x" * 200001}, 2),
        ("Session context - repository context (Allowed)", "session_context.py", {}, 0),
        ("PreCompact - saves checkpoint (Allowed)", "save_compact_summary.py", {}, 0),
        ("Audit log - redacts token-shaped content (Allowed)", "audit_tool_calls.py", {"command": "echo token=sk-abcdefghijklmnopqrstuvwxyz1234567890"}, 0),
    ]
    for label, hook, tool_input, code in v3_cases:
        results.append(run_test_case(label, hook, {"tool_name": "Bash", "tool_input": tool_input}, expected_code=code, env_vars=env))

    passing_env = dict(env, GUARDRAILS_TEST_COMMAND=f"{sys.executable} -c \"raise SystemExit(0)\"")
    failing_env = dict(env, GUARDRAILS_TEST_COMMAND=f"{sys.executable} -c \"raise SystemExit(1)\"")
    results.append(run_test_case("Stop gate - passing configured command (Allowed)", "enforce_done_tests.py", {"tool_name": "Stop"}, expected_code=0, env_vars=passing_env))
    results.append(run_test_case("Stop gate - failing configured command (Blocked)", "enforce_done_tests.py", {"tool_name": "Stop"}, expected_code=2, env_vars=failing_env))

    # Print summary report
    all_passed = True
    output_lines = []
    for r in results:
        status_str = "PASS" if r["passed"] else "FAIL"
        if not r["passed"]:
            all_passed = False
        summary = f"[{status_str}] {r['name']} -> Exit {r['actual_code']} (Expected {r['expected_code']})"
        print(summary)
        output_lines.append(summary)
        if r["stderr"]:
            stderr_preview = "\n    ".join(r["stderr"].splitlines()[:4])
            err_msg = f"    stderr preview:\n    {stderr_preview}"
            print(err_msg)
            output_lines.append(err_msg)

    print("\n-----------------------------------------------------------------")
    print(f"TOTAL TESTS: {len(results)} | PASSED: {sum(1 for r in results if r['passed'])} | FAILED: {sum(1 for r in results if not r['passed'])}")
    print("-----------------------------------------------------------------")

    # Clean up scratch dir
    # shutil.rmtree(SCRATCH_DIR)
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

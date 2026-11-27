# GUARDRAILS v2 — Deterministic Safety for Claude Code

> **Small, tested guards for the most common AI coding mistakes.**  
> Built from an empirical audit of 30 verified developer incidents across Hacker News, Cursor Community, and GitHub Issues.  
> Official Claude Code Hook Specification Reference: [code.claude.com/docs/en/hooks](https://code.claude.com/docs/en/hooks) *(Verified 2026-11-27)*.

---

## Why Text Instructions in CLAUDE.md Are Not Enough

Most AI rule packs sell you a 50-file collection of Markdown files. But as real developers documented:
- *"It simply ignored all rules in CLAUDE.md time after time. Went right when instructed left"* (HN #50643429)
- *"Each time, the bot apologises, promises to follow the rule... and breaks it anyway"* (Cursor #178995)

LLMs suffer from context saturation and attention degradation. Under cognitive load, models ignore markdown instructions. 

**Guardrails v2** pairs a rewritten, cluster-aligned `CLAUDE.md` with **5 deterministic lifecycle hooks**. While `CLAUDE.md` provides prompt context, hooks run real code via `settings.json`. When an agent attempts a forbidden action (deleting tests, leaking secrets, installing hallucinated libraries), the hook script exits with **code 2**, halting the tool call in its tracks.

---

## 5-Minute Quickstart

### Step 1: Copy CLAUDE.md to Your Project Root
```bash
cp CLAUDE_MD_TEMPLATE.md /path/to/your/repo/CLAUDE.md
```
Open `CLAUDE.md` and fill in your project name and verification commands (test, typecheck, lint).

### Step 2: Install the 5 Enforcement Hooks
Create the `.claude/hooks` directory in your repository:
```bash
mkdir -p /path/to/your/repo/.claude/hooks
cp hooks/*.py /path/to/your/repo/.claude/hooks/
chmod +x /path/to/your/repo/.claude/hooks/*.py
```

### Step 3: Configure Settings
Copy `settings.json.example` into your repository:
```bash
cp settings.json.example /path/to/your/repo/.claude/settings.json
```
*(If you already have a `.claude/settings.json`, merge the `"hooks"` key into your existing file.)*

### Step 4: Verify Loaded Hooks
Launch Claude Code in your project directory and run:
```text
/hooks
```
You should see all 5 hooks registered across `PreToolUse`, `PostToolUse`, and `UserPromptSubmit`.

### Step 5: Run Self-Tests
Verify your environment and hook handlers:
```bash
python3 run_hook_tests.py
```
All 14 test cases should output `[PASS]` with 0 failures.

---

## The 5 Enforcement Hooks Included

| Hook Script | Lifecycle Event | Matcher | Failure Mode Prevented (Verified Cluster) |
| :--- | :--- | :--- | :--- |
| **`block_test_deletion.py`** | `PreToolUse` | `Bash` | Blocks commands that delete, truncate, or wipe test directories to fake a passing build (Cluster 3). |
| **`warn_test_count_drop.py`** | `PostToolUse` | `Bash\|Edit\|Write` | Detects when total test counts drop against repository baseline; alerts on silent test deletions (Cluster 3). |
| **`check_dependency_registry.py`** | `PreToolUse` | `Bash` | Checks npm & PyPI registries live; blocks installation of hallucinated packages (Cluster 4). |
| **`refuse_secrets.py`** | `PreToolUse` | `Edit\|Write\|Bash` | Scans payloads for API keys (AWS, GitHub, OpenAI, Claude) and prevents committing plaintext secrets (Cluster 7). |
| **`turn_budget_reminder.py`** | `PreToolUse` | `*` | Circuit breaker that halts autonomous agent loops after 20 unattended tool turns, preventing runaway token drains (Cluster 5). |

---

## Honest Assessment of Limits (What Hooks Can & Cannot Do)

### What Deterministic Hooks CAN Do:
1. **Deterministic Execution Halting**: When a hook exits with **Exit Code 2**, Claude Code halts the tool call immediately and passes the stderr message back to Claude as feedback.
2. **Hard Supply-Chain Security**: Queries live package registries to reject non-existent package names before `npm install` or `pip install` executes.
3. **Secret Leak Prevention**: Blocks writes containing high-entropy tokens or keys before files touch git staging.
4. **Runaway Loop Protection**: Stops circular retry loops before they burn hundreds of thousands of tokens.

### What Deterministic Hooks CANNOT Do:
1. **Model Reasoning Errors**: If Claude writes poor business logic that passes syntax checks and doesn't trigger a tool guard, hooks cannot catch semantic flaws.
2. **Exit Code 1 Trap**: In Claude Code, exiting with `exit 1` is treated as a **non-blocking warning**; only `exit 2` halts execution. All Guardrails v2 hooks strictly follow the exit code 2 contract.
3. **External Shell Commands**: Hooks only intercept commands dispatched inside Claude Code. Commands executed in your independent terminal window bypass `.claude/hooks`.
4. **Network Offline Fallback**: If your machine is completely offline, `check_dependency_registry.py` gracefully allows package installation with a warning rather than blocking offline development.

---

## Reference & Specifications
- Official Anthropic Hooks Documentation: [https://code.claude.com/docs/en/hooks](https://code.claude.com/docs/en/hooks)
- Verified Evidence Catalog: `ops/research/CLAUDE_PAIN_MINING_STRICT_26Nov.md` (30 verified public incidents).

## Known limits (read this)
These hooks are guardrails against honest mistakes by an AI agent, not a security sandbox. A determined or creative command can get around a pattern list (for example a script that deletes files indirectly). Treat them as a speed bump plus an alarm, and keep your real protection in version control: review the diff, protect your main branch, and run your tests in CI. The package check queries the public npm and PyPI registries and allows the install if the network is down; it does not know about private registries. Package names are checked against each registry's naming rules and unusual names are blocked instead of guessed.

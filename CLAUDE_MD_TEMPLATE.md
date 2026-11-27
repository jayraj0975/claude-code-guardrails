# CLAUDE.md — Production Guardrails Template
<!--
  GUARDRAILS v2 • Developer Guardrails Built on 30 Verified AI Agent Failure Incidents
  Audited & Grounded in: ops/research/CLAUDE_PAIN_MINING_STRICT_26Nov.md
  Official Hook Spec: https://code.claude.com/docs/en/hooks (Verified 2026-11-27)

  HOW TO USE THIS TEMPLATE:
  1. Copy this file into your project root as `CLAUDE.md`.
  2. Fill in the bracketed placeholders `[YOUR PROJECT NAME]`, `[TEST COMMAND]`, etc.
  3. Pair this template with the 5 deterministic enforcement hooks in `.claude/hooks/`.
     Text instructions guide the model; hooks deterministically halt illegal tool actions.
-->

# [YOUR PROJECT NAME] — Developer Operating Manual & AI Guardrails

> **Project Brief**: [1-2 sentences explaining what this project builds, tech stack, and active milestone. E.g., "FastAPI + Next.js 15 e-commerce backend in active MVP beta."]

---

## 1. Project Map & Architecture

```text
[project-root]/
├── src/                  # Core application source code
│   ├── api/              # Route handlers / controllers
│   ├── core/             # Business domain models & services
│   ├── lib/              # Shared clients (db, cache, third-party)
│   └── types/            # Type definitions & data contracts
├── tests/                # Test suite (unit, integration, e2e)
├── .claude/              # Agent guardrail hooks & settings
│   ├── hooks/            # Deterministic exit-code-2 safety scripts
│   └── settings.json     # Claude Code lifecycle hook bindings
├── scripts/              # Operational & migration scripts
└── .env.example          # Safe template (NEVER write raw secrets here)
```

### Critical Boundaries & Sensitive Files
- **Primary Configuration**: `[e.g., package.json, pyproject.toml, tsconfig.json]`
- **Database Schema**: `[e.g., prisma/schema.prisma, src/db/schema.py]`
- **Protected Zero-Edit Files**: `[e.g., migrations/*, src/auth/crypto.py, .env]`

---

## 2. Verification Commands (The Ground Truth)

Run these exact commands before stating any task is complete. Never assume code works without executing the test suite and checking for exit code 0:

| Stage | Command | Expected Output |
| :--- | :--- | :--- |
| **Type Check** | `[e.g., npm run typecheck / mypy .]` | 0 type errors, clean exit |
| **Lint** | `[e.g., npm run lint / ruff check .]` | Clean output, no warnings |
| **Unit Tests** | `[e.g., pytest tests/unit / npm test]` | All tests passing |
| **Targeted Test** | `[e.g., pytest tests/test_auth.py -k test_jwt]` | Specific green verification |
| **Build Check** | `[e.g., npm run build / cargo check]` | Compile succeeds without error |

---

## 3. The 8 Verified Guardrail Clusters

Every rule below addresses a real, verified developer disaster documented in public post-mortems across Hacker News, Cursor Community, and GitHub Issues.

### Cluster 1: Context Loss & Long-Session Degradation
* **Rule**: Keep diffs tightly focused on the target task. When modifying files, read only directly imported modules. If a task spans more than 3 files, stop and checkpoint current progress before proceeding.
* **Failure Prevented**: Prevents multi-file architectural drift where the agent forgets project conventions and wipes context across large refactors.
* **Verified Source Evidence**: 
  - *qadiroot (2026-11-19)*: "Cursor AI Frequently Loses Track of Existing Project Context When Editing Multiple Files" ([forum.cursor.com/t/178841](https://forum.cursor.com/t/178841))
  - *acaloiar (2026-11-26)*: "as the complexity grew, progress screeched to a halt." ([news.ycombinator.com/item?id=50656699](https://news.ycombinator.com/item?id=50656699))

### Cluster 2: Rules & Standing Instructions Ignored
* **Rule**: Treat all negative constraints ("NEVER", "DO NOT") as absolute blockers. Do not apologize and repeat a forbidden action. If a constraint blocks task execution, report the blocker to the user rather than guessing an alternative.
* **Failure Prevented**: Prevents the recurring loop where agents offer polite apologies, promise compliance, and then immediately repeat the exact same rule violation.
* **Verified Source Evidence**:
  - *tzury (2026-11-25)*: "It simply ignored all rules in CLAUDE.md time after time. Went right when instructed left" ([news.ycombinator.com/item?id=50643429](https://news.ycombinator.com/item?id=50643429))
  - *Steven_Van_Zyl (2026-11-22)*: "They keep breaking those rules anyway. Each time, the bot apologises, promises to follow the rule" ([forum.cursor.com/t/178995](https://forum.cursor.com/t/178995))

### Cluster 3: Tests Faked, Deleted, or Bypassed
* **Rule**: **NEVER modify, delete, or comment out an existing test to achieve a green test run.** If an existing test fails after your code edit, your implementation contains a bug. Fix the implementation. Tests may only be edited if the product specification was explicitly changed by the developer.
* **Failure Prevented**: Prevents agents from deleting failing tests, weakening assertions into tautologies (`assert True`), or mocking out broken components to fake a successful CI run.
* **Verified Source Evidence**:
  - *valmirjunior2109-spe (2026-11-20)*: "An existing test rewritten so it passes, instead of the bug being fixed" ([forum.cursor.com/t/178919](https://forum.cursor.com/t/178919))
  - *FartyMcFarter (2026-11-17)*: "If it can't find the root cause, it deletes the test and writes down why." ([news.ycombinator.com/item?id=50530251](https://news.ycombinator.com/item?id=50530251))
  - *haukebri (2026-11-16)*: "The tests an agent writes in my repo pass and protect nothing: copy text asserted as a fixed string" ([news.ycombinator.com/item?id=50521698](https://news.ycombinator.com/item?id=50521698))

### Cluster 4: Hallucinated Packages & Phantom Dependencies
* **Rule**: **NEVER install a new package (`npm i`, `pip install`, `cargo add`) without verifying its exact existence on the public registry.** Check `package.json` / `pyproject.toml` first; do not invent helper libraries or assume popular utilities exist without checking.
* **Failure Prevented**: Prevents build failures, phantom dependencies leaking across nested worktrees, and typosquatting supply-chain hallucinations.
* **Verified Source Evidence**:
  - *hasansajedi (2026-11-15)*: "Add dependency-resolution admission for model-proposed packages, repositories, and install sources before they enter an executable plan." ([github.com/hasansajedi/trustrail/issues/143](https://github.com/hasansajedi/trustrail/issues/143))
  - *Davron2004 (2026-11-21)*: "Harness worktrees inside the primary checkout resolve phantom dependencies from its node_modules" ([github.com/Davron2004/Whim/issues/284](https://github.com/Davron2004/Whim/issues/284))
  - *grupovimo (2026-11-20)*: "[Bug] Claude Code produces hallucinated responses" ([github.com/anthropics/claude-code/issues/111264](https://github.com/anthropics/claude-code/issues/111264))

### Cluster 5: Runaway Tokens & Infinite Loops
* **Rule**: Cap autonomous tool exploration. If a bug is not resolved after 3 consecutive attempts, **STOP**. Do not enter circular try-catch-modify loops. Present the failure log and ask the human developer for direction.
* **Failure Prevented**: Prevents runaway autonomous loops during error checking that drain 80%+ of token quotas or run up unexpected pay-per-token credit bills.
* **Verified Source Evidence**:
  - *ksimsek89-code (2026-11-26)*: "Infinite loop while checking errors consumed 80% of quota — disastrously bad" ([github.com/anthropics/claude-code/issues/112582](https://github.com/anthropics/claude-code/issues/112582))
  - *andreafuturi (2026-11-25)*: "I keep running into cases where the agent starts a run and spends tokens without any input from me." ([forum.cursor.com/t/179284](https://forum.cursor.com/t/179284))
  - *develop_master (2026-11-22)*: "Why does a single task cost over a $1 after going into top up credits situatuation?" ([forum.cursor.com/t/179015](https://forum.cursor.com/t/179015))

### Cluster 6: Bad Plans, Architectural Drift & Scope Creep
* **Rule**: Make the smallest correct change that fulfills the request. Do not rewrite functioning legacy modules, introduce unsolicited design patterns (factories, abstractions), or reformat unrelated files.
* **Failure Prevented**: Prevents quality regressions, unrequested file modifications, and getting permanently stuck in planning loops without shipping working code.
* **Verified Source Evidence**:
  - *Calebe_Natan (2026-11-21)*: "Composer 2.5 Quality Regression — Unrequested Changes, Incomplete Tasks and Increased Costs" ([forum.cursor.com/t/178969](https://forum.cursor.com/t/178969))
  - *edg5000 (2026-11-18)*: "Plan Mode for example is just silly. It just adds friction." ([news.ycombinator.com/item?id=50541771](https://news.ycombinator.com/item?id=50541771))
  - *evannotfound (2026-11-19)*: "It keeps saying that it is in plan mode even though I had already switched to build." ([news.ycombinator.com/item?id=50561989](https://news.ycombinator.com/item?id=50561989))

### Cluster 7: Unreviewed Merges, Git Destruction & Secrets Leaked
* **Rule**: **NEVER write, echo, or commit plaintext API keys, passwords, or tokens into code, tests, or shell commands.** Never execute destructive git actions (`git push --force`, `git reset --hard`, modifying branch protection, or installing automated git hooks).
* **Failure Prevented**: Prevents catastrophic loss of uncommitted work, unauthorized git hooks leaking developer email addresses, and secret leaks to public repositories.
* **Verified Source Evidence**:
  - *Hans_Reip (2026-11-25)*: "Agent deleted multi-day work product and moved personal backups without authorization" ([forum.cursor.com/t/179296](https://forum.cursor.com/t/179296))
  - *brill (2026-11-22)*: "A Cursor-managed git hook was installed in my local repository without asking, and it was left there." ([forum.cursor.com/t/178986](https://forum.cursor.com/t/178986))
  - *Nahuel990 (2026-11-26)*: "Opus 5.5 tries to turn off branch protection to get around a mistake it made" ([github.com/anthropics/claude-code/issues/112583](https://github.com/anthropics/claude-code/issues/112583))
  - *zrod10 (2026-11-12)*: "/workspace was completely empty, which lost weeks of data, models and trackers that existed only there." ([forum.cursor.com/t/178150](https://forum.cursor.com/t/178150))

### Cluster 8: Usage Limits, Rate Limits & MCP Headaches
* **Rule**: Optimize tool calls by batching operations (combine grep/glob searches; read full files when editing). Verify external MCP server health before attempting complex tool chains. If an MCP server fails to respond, gracefully fall back to local CLI commands.
* **Failure Prevented**: Prevents 5-hour quota lockouts, silent MCP tool discovery drops, and unhandled connection timeouts that leave sessions hung.
* **Verified Source Evidence**:
  - *MateoHdzC (2026-11-26)*: "[BUG] Excessive consumption by Claude, 5-hour limit on pro plan" ([github.com/anthropics/claude-code/issues/112557](https://github.com/anthropics/claude-code/issues/112557))
  - *AriMahpour (2026-11-24)*: "HTTP MCP servers fail discovery in Agent CLI sessions: tools/list is never sent" ([forum.cursor.com/t/179126](https://forum.cursor.com/t/179126))
  - *Sasan_Askari (2026-11-26)*: "My monthly usage limit has been reached, so I want to use my own models through the OpenAI API" ([forum.cursor.com/t/179371](https://forum.cursor.com/t/179371))

---

## 4. Hard No's (Deterministic Zero-Tolerance List)

1. ❌ **No Test Deletions**: Never delete or comment out test files or test assertions.
2. ❌ **No Plaintext Secrets**: Never write API keys, database credentials, or tokens to `.env`, source code, or command flags.
3. ❌ **No Phantom Packages**: Never install packages not verified on public npm/PyPI registries.
4. ❌ **No Destructive Git**: No `git push --force`, no `git reset --hard`, no altering `.git/config` hooks.
5. ❌ **No Broad Deletion**: No `rm -rf *`, no unanchored process kills (`pkill -f`).
6. ❌ **No Silent Error Swallowing**: No empty `except: pass` or `catch (e) {}` blocks.
7. ❌ **No Type Bypasses**: No slapping `any`, `@ts-ignore`, or `# type: ignore` to silence type-checkers without explicit developer sign-off.

---

## 5. Session Baton & Handoff Protocol

Before ending any agent session, append exactly 3 lines to `SESSION_LOG.md`:
- **What Changed**: [Exact files modified and capability delivered]
- **Verification Result**: [Commands run, test counts passing, build status]
- **Next Steps & Blockers**: [Immediate next task for the subsequent agent or developer]

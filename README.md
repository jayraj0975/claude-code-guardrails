# Claude Code Guardrails v3

> A tested safety kit for Claude Code: deterministic hooks where code can enforce a boundary, concise project instructions where judgement is needed, and review prompts for the rest.

[![Hook tests](https://img.shields.io/badge/hook%20tests-python3%20run_hook_tests.py-2ea44f)](run_hook_tests.py) [![License](https://img.shields.io/badge/license-MIT-5865f2)](LICENSE) [![Claude Code](https://img.shields.io/badge/for-Claude%20Code-d97757)](https://code.claude.com/docs/en/hooks)

Built by a real founder building InfinityOre in Pune. No fake testimonials, no made-up protection rate, and no claim that a hook replaces review.

![Guardrails v3 preview](assets/social-preview.png)

## In 30 seconds

Claude can edit files and run commands. That also means a bad loop, guessed package, copied secret, skipped test, or stray rm -rf can become a real repository change. Guardrails puts narrow checks at Claude Code lifecycle boundaries and provides a good default CLAUDE.md for the project.

    git clone https://github.com/jayraj0975/claude-code-guardrails.git
    cd claude-code-guardrails
    bash install.sh --target /path/to/your/project --stack nextjs

Restart Claude Code and run /hooks to inspect what loaded. Use --dry-run first to see every installer action.

**Windows:** In Git Bash or WSL, run the command above. In PowerShell, copy hooks/ to .claude/hooks/, choose a file from templates/ as CLAUDE.md, and merge settings.json.example with scripts/merge_settings.py (or use WSL). The installer deliberately uses Python 3 and Bash rather than pretending native PowerShell support is tested.

## What a real bad command looks like

Before: an agent decides a broken test suite is in the way and runs rm -rf /tmp/another-project/tests from your project session. Shell accepts it.

After: block_dangerous_rm.py sees that the recursive-delete target resolves outside CLAUDE_PROJECT_DIR, returns Claude Code’s blocking exit code, and prints a reason. Nothing is removed.

![Terminal demo: destructive command blocked](assets/demo.svg)

The same shape applies to other guards: a precise, observable tool call is checked; ambiguous design and code-quality questions stay with tests and review.

## Hooks: incident → outcome

| Hook | Event | Before: incident it catches | After: deterministic outcome |
|---|---|---|---|
| block_dangerous_rm.py | PreToolUse/Bash | rm -rf /tmp/other-repo from wrong cwd | Blocks recursive deletion outside project |
| block_test_deletion.py | PreToolUse/Bash | Agent deletes tests/ to get green CI | Blocks destructive test paths |
| warn_test_count_drop.py | PostToolUse | A test file disappears quietly | Records/counts a drop; --strict blocks |
| block_test_bypass.py | PreToolUse | Adds test.skip or runs an ignored suite | Blocks common skip/focus patterns |
| check_dependency_registry.py | PreToolUse/Bash | npm i made-up-package | Checks npm/PyPI; blocks unparseable or 404 name |
| protect_lockfiles.py | PreToolUse | Incidental edit churns a lockfile | Requires deliberate opt-in |
| protect_git_push.py | PreToolUse/Bash | Force-push or direct main push rewrites shared work | Blocks both command forms |
| protect_env_files.py | PreToolUse | Reads/edits live .env into agent context | Blocks live .env; allows .env.example |
| refuse_secrets.py | PreToolUse | Pasted token reaches source or shell | Blocks high-confidence credential signatures |
| cap_change_size.py | PreToolUse | A generated blob lands in a write | Blocks writes over configurable byte cap |
| turn_budget_reminder.py | PreToolUse/UserPromptSubmit | Agent retries unattended forever | Warns at 10 calls and stops at 20 |
| audit_tool_calls.py | PostToolUse | No record after a mistake | Appends a redacted .claude/audit.log |
| session_context.py | SessionStart | Resumed session guesses branch/status | Injects branch, status, last commit |
| save_compact_summary.py | PreCompact | Context compaction loses repo state | Saves a non-sensitive git checkpoint |
| enforce_done_tests.py | Stop | Implementation ends without a verified test run | Runs the configured test command and blocks a failure |

### One-command installer behavior

install.sh copies hooks, installs the selected template, copies .claude/guardrails.json for your test command, and **merges** hook entries into .claude/settings.json. Existing JSON is backed up to settings.json.guardrails-backup; malformed JSON is refused rather than overwritten. An existing CLAUDE.md is preserved as CLAUDE.md.guardrails-new unless you explicitly use --force-template. Replace the placeholder test command in .claude/guardrails.json before using the Stop gate.

    bash install.sh --dry-run --target . --stack fastapi
    bash install.sh --target . --stack universal
    GUARDRAILS_ALLOW_LOCKFILE=1 claude  # only for a reviewed dependency update

## Templates, prompts, and commands

| Stack | Install flag | Focus |
|---|---|---|
| Universal | universal | Minimal, exactly 30 lines |
| Next.js / TypeScript | nextjs | Server/client boundary, typecheck, build |
| Python / FastAPI | fastapi | Pydantic, transactions, API safety |
| Shopify theme / Liquid | shopify | Merchant schema, storefront/accessibility |
| Node API | node-api | Input validation, auth, idempotency |
| React Native | react-native | Platform permissions and device checks |

The [prompts library](prompts/) has 15 copy-paste workflows: plan first, review a diff, root cause, migration safety, tests first, security pass, handoff, minimal fix, dependency check, API contracts, safe production debugging, performance baseline, accessibility, release checks, and incident retrospectives. Every prompt says when and why to use it.

Project commands in [.claude/commands/](.claude/commands/) provide /guardrails-status, /guardrails-review, and /guardrails-handoff. This is current Claude Code structure; see Anthropic’s [steering guide](https://claude.com/resources/articles/steering-claude-code-skills-hooks-rules-subagents-and-more) and [hooks guide](https://claude.com/resources/articles/how-to-configure-hooks?prog_id=13).

## Verify it

    python3 run_hook_tests.py
    python3 -m json.tool settings.json.example >/dev/null
    bash install.sh --dry-run --target . --stack universal

The test runner sends simulated hook payloads and expects Claude Code’s blocking contract: exit code 2 blocks. It tests the original five hooks plus every v3 hook’s representative allow/block behavior.

## Every file in this kit

| Path | Purpose |
|---|---|
| README.md, LICENSE, GITHUB_META.md | Product page, MIT license, About metadata |
| install.sh, scripts/merge_settings.py, scripts/render_assets.py | Safe installer, JSON merger, social-card renderer |
| settings.json.example, run_hook_tests.py, CHECKLIST.md | Hook bindings, unit runner, human pre-merge list |
| hooks/common.py | Hook input, path, redaction, state helpers |
| hooks/block_dangerous_rm.py, hooks/block_test_deletion.py | Delete boundaries |
| hooks/warn_test_count_drop.py, hooks/block_test_bypass.py | Test integrity |
| hooks/check_dependency_registry.py, hooks/protect_lockfiles.py | Dependency integrity |
| hooks/protect_git_push.py, hooks/protect_env_files.py, hooks/refuse_secrets.py | Git/config/credential protection |
| hooks/cap_change_size.py, hooks/turn_budget_reminder.py | Change and loop caps |
| hooks/audit_tool_calls.py, hooks/session_context.py, hooks/save_compact_summary.py, hooks/enforce_done_tests.py | Audit and lifecycle safeguards |
| CLAUDE_MD_TEMPLATE.md, templates/CLAUDE.*.md | Legacy chooser plus six templates |
| prompts/README.md, prompts/01-plan-first.md … prompts/15-incident-retro.md | 15 annotated workflows |
| .claude/commands/guardrails-*.md, .claude/guardrails.json.example | Project command examples and test-gate config |
| docs/WHY.md | One-page map of 30 incident clusters |
| CONTRIBUTING.md, SECURITY.md, .github/ISSUE_TEMPLATE/*.md | Contribution, security, issue process |
| assets/social-preview.html/png, assets/demo.html/svg | Social preview and terminal demo |

## FAQ

**Does this make Claude Code safe?** No. These are local guardrails, not a sandbox. A determined command can evade pattern matching, and hooks only see actions Claude Code dispatches. Use least-privilege credentials, branch protection, backups, CI, and review.

**Will this stop all dangerous shell commands?** No. The kit intentionally blocks a small high-confidence set to avoid turning development into false positives. Extend it for your repository with tests.

**Can I use private registries?** The package check is designed for public npm/PyPI names. Review and customize it before using private indexes, internal packages, alternative ecosystems, or offline builds.

**Why does Stop block documentation work?** Its default is strict because it cannot infer every task type. For a docs-only session, set GUARDRAILS_REQUIRE_TESTS=0; do not disable it casually for code changes.

**Does the installer overwrite settings?** No. It merges hook entries, backs up existing valid settings, refuses malformed JSON, and preserves an existing CLAUDE.md by default.

## Contribute and share

Open a narrowly scoped proposal with a reproducible incident pattern and tests. Read [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md) first. If this saved a real repository mistake, a GitHub star and a sanitized issue describing what happened are more useful than generic praise.

# Why these guardrails exist

This kit is based on recurring public reports about coding agents and normal developer mistakes. These are incident **patterns**, not a claim that a hook eliminates every risk. A pattern can be blocked deterministically only when it reaches a tool boundary; review, version control, CI, least privilege, and backups still matter.

| # | Incident pattern | Kit response |
|---:|---|---|
| 1 | Recursive delete hits the wrong directory | Outside-repo delete block |
| 2 | `rm -rf` removes tests to make CI green | Test-deletion block |
| 3 | A test is overwritten with empty output | Test-deletion block |
| 4 | Test count quietly falls | Baseline watcher |
| 5 | A focused test hides the suite | Test-bypass block |
| 6 | A skip marker masks a regression | Test-bypass block |
| 7 | An invented npm package is installed | Registry check |
| 8 | A typoed PyPI name enters the tree | Registry check |
| 9 | Shell expansion hides an install target | Registry check |
| 10 | A generated lockfile changes unnoticed | Lockfile gate |
| 11 | Force push rewrites shared history | Git-push block |
| 12 | Direct main push bypasses review | Git-push block |
| 13 | Live `.env` values are read into context | Environment-file block |
| 14 | A live `.env` is edited by an agent | Environment-file block |
| 15 | A token is pasted into source | Secret scanner |
| 16 | A private key enters a command | Secret scanner |
| 17 | An endless agent loop burns budget | Turn budget circuit breaker |
| 18 | Context compaction loses current state | PreCompact checkpoint |
| 19 | A resumed session lacks repo context | SessionStart context |
| 20 | Tool activity cannot be reconstructed | Redacted audit log |
| 21 | A huge generated file slips into a diff | Write-size cap |
| 22 | A session ends without verification | Stop test gate |
| 23 | Tests were never run after a fix | Configured test command + Stop gate |
| 24 | A destructive shell command is ambiguous | Explicit-block feedback |
| 25 | Sensitive output lands in an audit trail | Audit redaction |
| 26 | Unrelated refactors inflate review burden | Plan-first prompt |
| 27 | Migration deploy order is guessed | Migration-safety prompt |
| 28 | An API response change breaks callers | Contract prompt |
| 29 | A production symptom is patched blindly | Root-cause prompt |
| 30 | A task ends with no usable handoff | Handoff prompt/command |

The practical model: instructions set intent, hooks stop a narrow set of known dangerous actions, and CI + human review decide whether a change deserves release.

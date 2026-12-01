---
description: Review the current diff against Guardrails before a merge.
---

Review `git diff` only. Look for test weakening, credentials, live `.env` usage, unsafe shell commands, dependency/lockfile drift, migrations, auth or public API changes, and missing tests. Cite exact file and line. Do not edit. Classify findings as must-fix, should-fix, or question.

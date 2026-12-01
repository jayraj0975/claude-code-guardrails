# [PROJECT] — operating notes

## Goal
Build [one sentence] for [users]. Current milestone: [milestone].
## Map
- App: [path]
- Tests: [path]
- Docs: [path]
- Sensitive files: [.env, migrations, production config]

## Commands
- Install: [command]
- Test: [command]
- Typecheck: [command]
- Lint: [command]
- Build: [command]

## Working agreement
1. Read the nearest code and relevant tests before editing.
2. Make the smallest change that satisfies the request.
3. Plan first when a change crosses three files or changes data.
4. Never read/write live `.env` files or commit credentials.
5. Do not delete, skip, weaken, or rewrite a test just to pass.
6. Treat migrations, auth, payments, and public APIs as review points.
7. Explain any new dependency and inspect its lockfile diff.
8. Run the commands above before saying work is done.
9. Report files changed, verification run, and known limits.

## Definition of done
Tests pass, diff is scoped, user-visible behavior is stated, and rollback is clear.

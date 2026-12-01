# API contract check
**When:** Changing a public endpoint, webhook, or SDK behavior. **Why:** Finds breaking changes.

```text
Analyze the API contract for [endpoint/change]. Compare request validation, auth, response shape, errors, pagination/idempotency, and compatibility with current callers/tests. Propose a backwards-compatible change and contract tests. Flag any unavoidable breaking change clearly.
```

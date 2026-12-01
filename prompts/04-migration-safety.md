# Migration safety
**When:** Changing a schema or persisted data. **Why:** Forces compatibility and rollback planning.

```text
Plan a safe migration for [change]. Identify affected reads/writes, existing-data behavior, backwards/forwards compatibility, deployment order, backup/rollback, and verification queries. Write the migration only after the plan; never apply it to production.
```

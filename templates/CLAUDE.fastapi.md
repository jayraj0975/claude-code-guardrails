# [PROJECT] — Python / FastAPI

## Map
- Routes: `app/api/`; domain/service logic: `app/services/`; schemas: `app/schemas/`; tests: `tests/`.
- Database migrations are reviewed artifacts. Never generate or apply production migrations silently.

## Verify before done
```bash
ruff check .
mypy app
pytest
```

## Rules
1. Keep route handlers thin; put business rules in services with tests.
2. Validate external input with Pydantic; use explicit response models.
3. Use dependency injection for database/auth clients. Do not create global network clients in request paths.
4. Do not expose exception details, tokens, or customer data in responses or logs.
5. Treat auth, payments, migrations, background jobs, and rate limits as explicit review points.
6. Use transactions for multi-write changes and add a failure-path test.
7. State API compatibility and migration/rollback implications in the handoff.

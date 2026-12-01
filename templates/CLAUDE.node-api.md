# [PROJECT] — Node API

## Map
- Endpoints: `src/routes/`; business logic: `src/services/`; persistence: `src/db/`; tests: `test/`.
- Configuration uses validated environment variables; `.env.example` documents names only.

## Verify before done
```bash
npm run lint
npm run typecheck
npm test
```

## Rules
1. Validate request shape at the boundary and return stable error codes.
2. Keep authentication and authorization checks close to protected resource access.
3. Never log credentials, raw tokens, or unnecessary personal data.
4. Treat database migrations, background workers, webhooks, idempotency, and rate limits as explicit review points.
5. Prefer parameterized queries and transactional writes.
6. Test successful and denied/error cases for a changed endpoint.
7. Before completion, report API compatibility, commands run, and deployment/migration needs.

# [PROJECT] — Next.js / TypeScript

## Stack and map
- App Router routes: `app/`; components: `components/`; server actions: `app/**/actions.ts`.
- Shared code: `lib/`; tests: `__tests__/` and `*.test.ts(x)`.
- Configuration or secrets belong in `.env.example`, never live `.env*` files.

## Verify before done
```bash
npm run lint
npm run typecheck
npm test
npm run build
```

## Rules
1. Preserve server/client boundaries: add `'use client'` only where browser APIs or client state need it.
2. Validate request data at the route/action boundary. Return safe errors, never stack traces or secrets.
3. Keep data fetching on the server unless interactivity requires a client component.
4. Do not change `next.config.*`, middleware, auth, migrations, or environment variables without explaining impact.
5. Add or update a focused test for changed behavior; do not delete or skip tests.
6. Keep accessibility semantics, keyboard behavior, loading, empty, and error states intact.
7. Report changed routes/components, commands run, and any manual browser check still needed.

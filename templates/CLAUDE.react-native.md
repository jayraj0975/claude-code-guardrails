# [PROJECT] — React Native

## Map
- Screens: `src/screens/`; shared UI: `src/components/`; state/data: `src/`; tests: `__tests__/`.
- Native configuration, permissions, and build signing are sensitive review areas.

## Verify before done
```bash
npm run lint
npm run typecheck
npm test
```

## Rules
1. Keep platform behavior explicit. Test iOS and Android implications for changed native-facing code.
2. Request the minimum permission and explain why it is needed.
3. Do not edit signing, provisioning, release channels, bundle identifiers, or store metadata without approval.
4. Keep loading, offline, error, and accessibility behavior usable.
5. Avoid secrets in app bundles; use the project’s secure config mechanism.
6. Test changed state flows and navigation, including a small-screen check.
7. Report device/emulator coverage and anything a human must validate on hardware.

# Security pass
**When:** A change touches inputs, auth, files, dependencies, or network calls. **Why:** Surfaces abuse paths before release.

```text
Threat-model the current diff for [feature]. Identify trust boundaries, attacker-controlled inputs, authorization checks, secrets exposure, injection paths, dependency changes, and logging/privacy issues. Cite code evidence. Give prioritized fixes; do not claim compliance or security guarantees.
```

# Contributing

Thanks for making the kit safer and clearer.

1. Open an issue describing the incident pattern, expected behavior, and false-positive trade-off.
2. Keep hooks standard-library Python and deterministic. A hook must fail closed only when its signal is high confidence.
3. Add an allow and a block case to `run_hook_tests.py` for every hook change.
4. Run `python3 run_hook_tests.py`, `bash install.sh --dry-run`, and `python3 -m json.tool settings.json.example`.
5. Keep claims modest: link primary evidence, never add made-up incident counts, testimonials, or protection guarantees.

Do not contribute credentials, customer data, malware, or hooks that exfiltrate files/network data without explicit, documented opt-in.

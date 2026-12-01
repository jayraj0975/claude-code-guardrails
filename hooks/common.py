#!/usr/bin/env python3
"""Small, dependency-free helpers shared by Guardrails hooks."""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path


def payload() -> dict:
    try:
        return json.loads(sys.stdin.read() or "{}")
    except (json.JSONDecodeError, TypeError):
        return {}


def project_root(data: dict | None = None) -> Path:
    candidate = os.environ.get("CLAUDE_PROJECT_DIR") or (data or {}).get("cwd") or os.getcwd()
    return Path(candidate).resolve()


def tool_input(data: dict) -> dict:
    value = data.get("tool_input", {})
    return value if isinstance(value, dict) else {}


def block(title: str, reason: str) -> None:
    sys.stderr.write("\n[GUARDRAILS BLOCKED: %s]\n%s\n" % (title, reason))
    raise SystemExit(2)


def safe_rel(path_text: str, root: Path) -> bool:
    """True only if a path resolves inside the project root."""
    try:
        candidate = Path(path_text)
        if not candidate.is_absolute():
            candidate = root / candidate
        candidate.resolve().relative_to(root)
        return True
    except (ValueError, OSError):
        return False


def redact(text: str) -> str:
    """Keep audit records useful without retaining likely credentials."""
    text = re.sub(r"(?i)(api[_-]?key|token|secret|password)\s*[=:]\s*[^\s'\"]+", r"\1=[REDACTED]", text)
    text = re.sub(r"\b(?:ghp_[A-Za-z0-9]+|sk-[A-Za-z0-9_-]+|AKIA[0-9A-Z]+)\b", "[REDACTED]", text)
    return text[:800]


def state_dir(root: Path) -> Path:
    path = root / ".claude" / "state"
    path.mkdir(parents=True, exist_ok=True)
    return path

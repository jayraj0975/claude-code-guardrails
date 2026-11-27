#!/usr/bin/env python3
"""
check_dependency_registry.py - Claude Code PreToolUse Hook Guardrail
Verified Pain Countermeasure: Cluster 4 (Hallucinated Packages & Phantom Dependencies)
Source Evidence: https://github.com/hasansajedi/trustrail/issues/143 ("Add dependency-resolution admission for model-proposed packages...")
                 https://github.com/anthropics/claude-code/issues/111264 ("[Bug] Claude Code produces hallucinated responses")

Lifecycle Event: PreToolUse
Matcher: Bash
Exit Code 2: Halts installation of hallucinated/non-existent package
Exit Code 0: Allows installation to proceed
"""

import sys
import json
import re
import urllib.parse
import urllib.request
import urllib.error

# Regex to detect package manager install commands
ARGS = r"([^;&|\n]+)"
INSTALL_PATTERNS = [
    (r"\b(?:npm\s+(?:install|i|add))\s+" + ARGS, "npm"),
    (r"\b(?:pnpm\s+(?:add|i|install))\s+" + ARGS, "npm"),
    (r"\b(?:yarn\s+add)\s+" + ARGS, "npm"),
    (r"\b(?:bun\s+(?:add|install|i))\s+" + ARGS, "npm"),
    (r"\b(?:npx|bunx)\s+(?:--yes\s+|-y\s+)?" + ARGS, "npm"),
    (r"\b(?:pip3?\s+install|python3?\s+-m\s+pip\s+install|uv\s+(?:add|pip\s+install)|poetry\s+add)\s+" + ARGS, "pypi"),
]
NPM_NAME = re.compile(r"^(@[a-z0-9-~][a-z0-9-._~]*/)?[a-z0-9-~][a-z0-9-._~]*$")
PYPI_NAME = re.compile(r"^[A-Za-z0-9]([A-Za-z0-9._-]*[A-Za-z0-9])?$")

FLAGS_TO_IGNORE = {
    "-D", "--save-dev", "-S", "--save", "-g", "--global", "-E", "--save-exact",
    "-U", "--upgrade", "--pre", "--no-cache-dir", "-r", "--requirement",
    "-e", "--editable", "--force", "--silent", "-w", "--workspace"
}

def clean_package_name(raw_token: str, ecosystem: str) -> str:
    # Strip quotes
    token = raw_token.strip("'\" \t\r\n")
    if not token or token.startswith("-"):
        return ""
    
    # Strip trailing flags or options
    if token in FLAGS_TO_IGNORE:
        return ""

    if ecosystem == "npm":
        # Handle scoped package: @scope/pkg@1.0.0
        if token.startswith("@"):
            parts = token.split("@")
            # parts will be ['', 'scope/pkg', 'version']
            if len(parts) >= 2:
                name = "@" + parts[1]
                return name
        else:
            # un-scoped package: pkg@1.0.0
            return token.split("@")[0]
    elif ecosystem == "pypi":
        # Handle python versions: pkg==1.0, pkg>=2.0, pkg[extra]
        clean = re.split(r"[><=~!;\[]", token)[0]
        return clean.strip()

    return token

def verify_npm_package(pkg: str) -> bool:
    url = "https://registry.npmjs.org/" + urllib.parse.quote(pkg, safe="@")
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Guardrails-Hook-Verification/2.0"},
        method="HEAD"
    )
    try:
        with urllib.request.urlopen(req, timeout=3.5) as resp:
            return resp.status in (200, 301, 302)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False
        return True # Other HTTP codes (e.g. 401/403 private) assumed existing
    except Exception:
        # Network timeout or offline: allow with warning
        return True

def verify_pypi_package(pkg: str) -> bool:
    url = "https://pypi.org/pypi/" + urllib.parse.quote(pkg, safe="") + "/json"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Guardrails-Hook-Verification/2.0"}
    )
    try:
        with urllib.request.urlopen(req, timeout=3.5) as resp:
            return resp.status in (200, 301, 302)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False
        return True
    except Exception:
        return True

def main():
    try:
        raw_input = sys.stdin.read()
        if not raw_input.strip():
            sys.exit(0)
        data = json.loads(raw_input)
    except Exception:
        sys.exit(0)

    tool_input = data.get("tool_input", {})
    command = tool_input.get("command", "")
    if not command:
        sys.exit(0)

    for pattern, ecosystem in INSTALL_PATTERNS:
        for match in re.finditer(pattern, command):
            arg_text = match.group(1)
            if any(ch in arg_text for ch in "$`()"):
                sys.stderr.write(
                    "\n[GUARDRAIL BLOCKED: UNPARSEABLE INSTALL COMMAND]\n"
                    "The install arguments contain shell expansion ($, backticks or parentheses), "
                    "so the package names cannot be verified. Write the package names out plainly.\n"
                )
                sys.exit(2)
            raw_args = arg_text.split()
            for token in raw_args:
                if token in FLAGS_TO_IGNORE or token.startswith("-"):
                    continue
                pkg = clean_package_name(token, ecosystem)
                if not pkg or pkg in {".", "./", "requirements.txt"}:
                    continue
                if pkg.startswith((".", "/", "git+", "http://", "https://")) or "://" in pkg:
                    continue  # local paths and URLs are not registry names
                grammar = NPM_NAME if ecosystem == "npm" else PYPI_NAME
                if not grammar.match(pkg):
                    sys.stderr.write(
                        f"\n[GUARDRAIL BLOCKED: UNPARSEABLE PACKAGE NAME]\n"
                        f"Package token '{pkg}' is not a valid {ecosystem} package name; "
                        f"refusing to guess. Check the command.\n"
                    )
                    sys.exit(2)
                exists = verify_npm_package(pkg) if ecosystem == "npm" else verify_pypi_package(pkg)
                if not exists:
                    registry_name = "npm Registry" if ecosystem == "npm" else "PyPI"
                    sys.stderr.write(
                        f"\n[GUARDRAIL BLOCKED: CLUSTER 4 PHANTOM DEPENDENCY]\n"
                        f"Command: '{command}'\n"
                        f"Hallucinated Package: '{pkg}'\n"
                        f"Registry: {registry_name} returned HTTP 404 (Not Found).\n"
                        f"Reason: AI coding agents frequently invent or hallucinate non-existent libraries.\n"
                        f"Action Required: Verify the library name in official documentation before installing.\n"
                    )
                    sys.exit(2)

    sys.exit(0)

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
refuse_secrets.py - Claude Code PreToolUse Hook Guardrail
Verified Pain Countermeasure: Cluster 7 (Unreviewed Merges, Git Destruction & Secrets Leaked)
Source Evidence: https://forum.cursor.com/t/178986 ("A Cursor-managed git hook was installed in my local repository without asking...")
                 https://forum.cursor.com/t/179296 ("Agent deleted multi-day work product and moved personal backups without authorization")

Lifecycle Event: PreToolUse
Matcher: Edit|Write|Bash
Exit Code 2: Blocks the tool call if hardcoded credentials or API tokens are detected
Exit Code 0: Allows the tool call to proceed
"""

import sys
import json
import re

# High-confidence credential and API key regex patterns
SECRET_PATTERNS = [
    (r"\bAKIA[0-9A-Z]{16}\b", "AWS Access Key ID"),
    (r"\bghp_[A-Za-z0-9]{36}\b", "GitHub Personal Access Token"),
    (r"\bgithub_pat_[A-Za-z0-9_]{82}\b", "GitHub Fine-Grained Token"),
    (r"\bsk-[a-zA-Z0-9_-]{32,}\b", "OpenAI / Claude API Secret Key"),
    (r"\bsk-ant-[a-zA-Z0-9_-]{32,}\b", "Anthropic Claude API Secret Key"),
    (r"\bxox[baprs]-[0-9a-zA-Z]{10,48}\b", "Slack API Token"),
    (r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----", "Private Cryptographic Key"),
]

# Check for plaintext password / secret variable assignment with long strings
GENERIC_SECRET_ASSIGNMENT = re.compile(
    r"\b(?:API_KEY|SECRET_KEY|AUTH_TOKEN|PRIVATE_KEY|PASSWORD|CLIENT_SECRET)\s*[:=]\s*['\"]([A-Za-z0-9+/=_-]{24,})['\"]",
    re.IGNORECASE
)

# Common placeholder markers to avoid false positives on dummy config files
PLACEHOLDER_MARKERS = {
    "your_api_key_here", "your-api-key-here", "xxx", "placeholder", "changeme",
    "todo", "my_secret_token", "insert_key_here"
}

def scan_text_for_secrets(text: str) -> tuple[bool, str]:
    if not text:
        return False, ""

    # Check exact high-entropy patterns
    for pattern, name in SECRET_PATTERNS:
        match = re.search(pattern, text)
        if match:
            matched_str = match.group(0).lower()
            if not any(marker == matched_str for marker in PLACEHOLDER_MARKERS):
                return True, name

    # Check generic high-entropy secret assignment
    for match in GENERIC_SECRET_ASSIGNMENT.finditer(text):
        val = match.group(1).lower()
        if not any(marker in val for marker in PLACEHOLDER_MARKERS):
            return True, "Plaintext API Secret Assignment"

    return False, ""

def main():
    try:
        raw_input = sys.stdin.read()
        if not raw_input.strip():
            sys.exit(0)
        data = json.loads(raw_input)
    except Exception:
        sys.exit(0)

    tool_name = data.get("tool_name", "")
    tool_input = data.get("tool_input", {})

    content_to_scan = []
    file_path = tool_input.get("file_path", "")

    # For Write / Edit tools
    if "content" in tool_input:
        content_to_scan.append(str(tool_input["content"]))
    if "replacement" in tool_input:
        content_to_scan.append(str(tool_input["replacement"]))
    if "text" in tool_input:
        content_to_scan.append(str(tool_input["text"]))

    # For Bash tool
    if "command" in tool_input:
        content_to_scan.append(str(tool_input["command"]))

    # Check target file path: prevent direct editing of sensitive live environment files
    if file_path:
        base_name = file_path.replace("\\", "/").split("/")[-1].lower()
        if base_name in {".env", ".env.local", ".env.production", ".env.staging"}:
            # Scan if someone is writing real keys to .env
            full_content = " ".join(content_to_scan)
            has_secret, secret_name = scan_text_for_secrets(full_content)
            if has_secret:
                sys.stderr.write(
                    f"\n[GUARDRAIL BLOCKED: CLUSTER 7 SECRET LEAK PROTECTION]\n"
                    f"Target File: '{file_path}'\n"
                    f"Detected: {secret_name}\n"
                    f"Reason: Attempted to write plaintext credentials directly into live environment files.\n"
                    f"Action Required: Use .env.example with placeholders. Never let AI agents write raw credentials.\n"
                )
                sys.exit(2)

    # General text scan across all payloads
    for text in content_to_scan:
        has_secret, secret_name = scan_text_for_secrets(text)
        if has_secret:
            sys.stderr.write(
                f"\n[GUARDRAIL BLOCKED: CLUSTER 7 SECRET LEAK PROTECTION]\n"
                f"Detected: {secret_name}\n"
                f"Reason: Autonomous tool call contained a high-entropy API key or plaintext credential.\n"
                f"Action Required: Remove secrets before committing or sending commands. Use environment variables.\n"
            )
            sys.exit(2)

    sys.exit(0)

if __name__ == "__main__":
    main()

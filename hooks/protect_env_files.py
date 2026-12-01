#!/usr/bin/env python3
"""Keep live environment files out of agent reads and writes."""
import re
from common import block, payload, tool_input

LIVE_ENV = re.compile(r"(?<![\w.-])\.env(?:\.(?!example\b)[\w.-]+)?(?![\w.-])", re.I)

def main() -> None:
    data = payload(); inp = tool_input(data)
    file_path = str(inp.get("file_path", ""))
    command = str(inp.get("command", ""))
    if file_path and LIVE_ENV.search(file_path):
        block("LIVE ENVIRONMENT FILE", "Claude Code may not edit a live .env file. Use .env.example and let the developer set values.")
    if command and LIVE_ENV.search(command) and re.search(r"\b(?:cat|less|more|head|tail|sed|awk|grep|cp|mv|rm|tee|source|\.)\b", command):
        block("LIVE ENVIRONMENT FILE", "Reading or changing live .env files is blocked. Use documented variable names or .env.example.")

if __name__ == "__main__": main()

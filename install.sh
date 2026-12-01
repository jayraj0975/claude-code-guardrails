#!/usr/bin/env bash
# Guardrails v3 installer. It never overwrites CLAUDE.md or settings without a backup.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="$PWD"; STACK="universal"; DRY_RUN=0; FORCE_TEMPLATE=0
usage() { echo "Usage: bash install.sh [--target PATH] [--stack universal|nextjs|fastapi|shopify|node-api|react-native] [--dry-run] [--force-template]"; }
while [[ $# -gt 0 ]]; do
  case "$1" in
    --target) TARGET="$2"; shift 2;; --stack) STACK="$2"; shift 2;;
    --dry-run) DRY_RUN=1; shift;; --force-template) FORCE_TEMPLATE=1; shift;;
    -h|--help) usage; exit 0;; *) echo "Unknown option: $1" >&2; usage >&2; exit 2;;
  esac
done
case "$STACK" in universal|nextjs|fastapi|shopify|node-api|react-native) ;; *) echo "Invalid stack: $STACK" >&2; exit 2;; esac
TARGET="$(cd "$TARGET" && pwd)"
run() { if (( DRY_RUN )); then printf 'Would: '; printf '%q ' "$@"; printf '\n'; else "$@"; fi; }
if [[ -e "$TARGET/CLAUDE.md" && $FORCE_TEMPLATE -eq 0 ]]; then TEMPLATE_DEST="$TARGET/CLAUDE.md.guardrails-new"; else TEMPLATE_DEST="$TARGET/CLAUDE.md"; fi
run mkdir -p "$TARGET/.claude/hooks"
run cp "$ROOT/templates/CLAUDE.${STACK}.md" "$TEMPLATE_DEST"
run cp "$ROOT/hooks/"*.py "$TARGET/.claude/hooks/"
if [[ ! -e "$TARGET/.claude/guardrails.json" ]]; then
  run cp "$ROOT/.claude/guardrails.json.example" "$TARGET/.claude/guardrails.json"
fi
if (( ! DRY_RUN )); then chmod +x "$TARGET/.claude/hooks/"*.py; fi
args=(python3 "$ROOT/scripts/merge_settings.py" --source "$ROOT/settings.json.example" --target "$TARGET/.claude/settings.json")
if (( DRY_RUN )); then args+=(--dry-run); fi
"${args[@]}"
echo "Installed Guardrails v3 into $TARGET"
[[ "$TEMPLATE_DEST" == "$TARGET/CLAUDE.md" ]] || echo "Existing CLAUDE.md preserved; review $TEMPLATE_DEST then merge the project-specific lines."

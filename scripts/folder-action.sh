#!/usr/bin/env bash
set -euo pipefail
BASE="$HOME/sagistic config"
action="${1:-}"
"$BASE/scripts/toggle-controls-folder.sh" close >/dev/null 2>&1 || true
case "$action" in
  wifi)  setsid -f better-control -w >/dev/null 2>&1 || setsid -f nm-connection-editor >/dev/null 2>&1 ;;
  sound) setsid -f pavucontrol >/dev/null 2>&1 ;;
  power) setsid -f wlogout -b 5 >/dev/null 2>&1 ;;
esac

#!/usr/bin/env bash
set -u
n="${1:-1}"
meta="/tmp/sagistic-tray-${n}.meta"
if [ -f "$meta" ]; then
  IFS='|' read -r svc path < "$meta"
  gdbus call --session --dest "$svc" --object-path "$path" \
    --method org.kde.StatusNotifierItem.Activate 0 0 >/dev/null 2>&1 || \
  gdbus call --session --dest "$svc" --object-path "$path" \
    --method org.kde.StatusNotifierItem.SecondaryActivate 0 0 >/dev/null 2>&1 || true
fi
"$HOME/sagistic config/scripts/toggle-controls-folder.sh" close >/dev/null 2>&1 || true

#!/usr/bin/env bash
set -u
n="${1:-1}"
mode="${2:-icon}"
if [ "$mode" = "icon" ]; then
  cat "/tmp/sagistic-tray-${n}.icon" 2>/dev/null || echo "$HOME/.cache/sagistic-tray/empty.png"
else
  cat "/tmp/sagistic-tray-${n}.cls" 2>/dev/null || echo "tray-slot empty"
fi

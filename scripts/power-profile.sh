#!/usr/bin/env bash
set -euo pipefail
cur=$(powerprofilesctl get 2>/dev/null || echo unknown)
choice=$(printf "power-saver\nbalanced\nperformance\n" | rofi -dmenu -i -p "Power Profile (current: $cur)" </dev/null || true)
[ -z "$choice" ] && exit 0
powerprofilesctl set "$choice" 2>/dev/null || true

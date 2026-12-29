#!/usr/bin/env bash
set -euo pipefail
dir="$HOME/Pictures/Screenshots"
mkdir -p "$dir"
file="$dir/$(date +%Y-%m-%d_%H-%M-%S).png"
grim -g "$(slurp)" "$file"
wl-copy < "$file"
command -v notify-send >/dev/null 2>&1 && notify-send "Screenshot saved" "$file" || true

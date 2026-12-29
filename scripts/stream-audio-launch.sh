#!/usr/bin/env bash
set -euo pipefail
url="${1:-}"
if [ -z "$url" ] && command -v wl-paste >/dev/null 2>&1; then
  url=$(wl-paste --no-newline 2>/dev/null || true)
fi
if [[ ! "$url" =~ ^https?:// ]]; then
  url=$(rofi -dmenu -i -p "Stream audio URL" </dev/null || true)
fi
[ -z "$url" ] && exit 0
printf '%s\n' "$url" > /tmp/sagistic_stream_url
hyprctl dispatch exec "[workspace 4 silent] kitty --class music-win --title 'Stream Audio' -e bash /home/sage/.config/hypr/scripts/stream-audio.sh"

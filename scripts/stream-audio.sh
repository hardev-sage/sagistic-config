#!/usr/bin/env bash
set -euo pipefail
url="${1:-}"
if [ -z "$url" ] && [ -f /tmp/sagistic_stream_url ]; then
  url=$(cat /tmp/sagistic_stream_url)
fi
if [ -z "$url" ] && command -v wl-paste >/dev/null 2>&1; then
  url=$(wl-paste --no-newline 2>/dev/null || true)
fi
if [ -z "$url" ]; then
  read -rp "URL: " url
fi
[ -z "$url" ] && exit 1
rm -f /tmp/sagistic_stream_url
exec mpv --no-video --vo=null --ytdl-format="bestaudio[ext=m4a]/bestaudio" --really-quiet "$url"

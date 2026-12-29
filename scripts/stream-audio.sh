#!/usr/bin/env bash
set -euo pipefail
SOCK="/tmp/mpv_sagistic.sock"
args=("$@")

if [ ${#args[@]} -eq 0 ] && [ -f /tmp/sagistic_stream_url ]; then
  mapfile -t args < /tmp/sagistic_stream_url
  rm -f /tmp/sagistic_stream_url
fi

if [ ${#args[@]} -eq 0 ] && command -v wl-paste >/dev/null 2>&1; then
  clip=$(wl-paste --no-newline 2>/dev/null || true)
  if [ -n "$clip" ] && [[ "$clip" =~ ^https?:// ]]; then
    args=("$clip")
  fi
fi

if [ ${#args[@]} -eq 0 ]; then
  read -rp "URL or search query: " q
  [ -n "$q" ] && args=("$q")
fi

[ ${#args[@]} -eq 0 ] && exit 1

rm -f "$SOCK"
exec mpv \
  --no-video --vo=null \
  --input-ipc-server="$SOCK" \
  --ytdl-format="bestaudio[ext=m4a]/bestaudio" \
  --really-quiet \
  "${args[@]}"

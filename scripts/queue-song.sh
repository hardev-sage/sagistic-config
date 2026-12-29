#!/usr/bin/env bash
set -euo pipefail
SOCK="/tmp/mpv_sagistic.sock"
query="${1:-}"
[ -z "$query" ] && { echo "Usage: mq <song name or URL>"; exit 1; }

if [[ ! "$query" =~ ^https?:// ]]; then
  if command -v yt-dlp >/dev/null 2>&1; then
    id=$(yt-dlp "ytsearch1:${query}" --get-id --no-playlist --quiet 2>/dev/null | head -n1 || true)
    if [ -n "$id" ]; then
      query="https://www.youtube.com/watch?v=${id}"
    fi
  fi
fi

if [ ! -S "$SOCK" ]; then
  echo "No active mpv IPC socket at $SOCK (start music/stream-audio first)."
  exit 1
fi

python3 -c 'import socket,json,sys; s=socket.socket(socket.AF_UNIX); s.connect(sys.argv[1]); s.sendall((json.dumps({"command":["loadfile",sys.argv[2],"append-play"]})+"\n").encode()); s.close()' "$SOCK" "$query"
echo "Queued: $query"

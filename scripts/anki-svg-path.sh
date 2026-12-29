#!/usr/bin/env bash
pfile="$HOME/.cache/sagistic-anki-heatmap.path"
if [ -f "$pfile" ]; then
  p=$(cat "$pfile" 2>/dev/null)
  if [ -n "$p" ] && [ -f "$p" ]; then
    echo "$p"
    exit 0
  fi
fi
p=$(/home/sage/.config/hypr/scripts/anki-heatmap.py --force 2>/dev/null | tail -n1)
if [ -n "$p" ] && [ -f "$p" ]; then
  echo "$p"
else
  echo "$HOME/.cache/sagistic-anki-heatmap-fallback.svg"
fi

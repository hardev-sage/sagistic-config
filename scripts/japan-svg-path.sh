#!/usr/bin/env bash
pfile="$HOME/.cache/sagistic-japan-cal.path"
if [ -f "$pfile" ]; then
  p=$(cat "$pfile" 2>/dev/null)
  if [ -n "$p" ] && [ -f "$p" ]; then
    echo "$p"
    exit 0
  fi
fi
echo "/home/sage/.cache/sagistic-japan-cal.svg"

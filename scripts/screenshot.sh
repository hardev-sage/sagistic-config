#!/usr/bin/env bash
set -euo pipefail

mode="${1:-full}"
case "$mode" in
  region) grim -g "$(slurp)" - | wl-copy ;;
  full) grim - | wl-copy ;;
  *) echo "Usage: $0 [full|region]"; exit 1 ;;
esac

#!/usr/bin/env bash
set -euo pipefail
pkill -x cava 2>/dev/null || true
pkill -f "cava-win" 2>/dev/null || true
sleep 0.2
hyprctl dispatch exec "[workspace 4 silent] kitty --class cava-win --title 'Cava' -o background_opacity=0.72 -o dynamic_background_opacity=yes -o window_padding_width=6 -o font_size=10 -e cava -p /home/sage/sagistic config/cava/config"

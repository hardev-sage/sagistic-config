#!/usr/bin/env bash
LOG=/tmp/sagistic-autostart.log
exec >>"$LOG" 2>&1
echo "=== autostart start $(date +%T.%3N) ==="

BASE="$HOME/sagistic config"
EWW_CFG="$BASE/eww"
WB_CFG="$BASE/waybar/config.jsonc"
WB_STYLE="$BASE/waybar/style.css"
WALL_STATE="$HOME/.cache/wal/current_wallpaper.txt"
WP_INI="$HOME/.config/waypaper/config.ini"

# Start daemons in parallel (only if not running)
pgrep -x awww-daemon >/dev/null 2>&1 || setsid -f awww-daemon >/dev/null 2>&1
pgrep -x waybar      >/dev/null 2>&1 || setsid -f waybar -c "$WB_CFG" -s "$WB_STYLE" >/dev/null 2>&1
pgrep -x eww         >/dev/null 2>&1 || setsid -f eww --config "$EWW_CFG" daemon >/dev/null 2>&1

# Session daemons
for bin in hyprpolkitagent /usr/lib/hyprpolkitagent/hyprpolkitagent /usr/lib/polkit-kde-authentication-agent-1; do
  if command -v "$bin" >/dev/null 2>&1 || [ -x "$bin" ]; then
    pgrep -f "$(basename "$bin")" >/dev/null 2>&1 || setsid -f "$bin" >/dev/null 2>&1
    break
  fi
done
command -v dunst    >/dev/null 2>&1 && { pgrep -x dunst    >/dev/null 2>&1 || setsid -f dunst    >/dev/null 2>&1; }
command -v hypridle >/dev/null 2>&1 && { pgrep -x hypridle >/dev/null 2>&1 || setsid -f hypridle >/dev/null 2>&1; }

# Resolve wallpaper
WALL=""
[ -f "$WALL_STATE" ] && WALL=$(cat "$WALL_STATE" 2>/dev/null)
if [ -z "$WALL" ] || [ ! -f "$WALL" ]; then
  if [ -f "$WP_INI" ]; then
    WALL=$(grep -E '^wallpaper\s*=' "$WP_INI" 2>/dev/null | head -n1 | cut -d'=' -f2- | xargs || true)
    WALL="${WALL/#\~/$HOME}"
  fi
fi
if [ -z "$WALL" ] || [ ! -f "$WALL" ]; then
  WALL=$(find "$HOME/Pictures/Wallpapers" -maxdepth 1 -type f \( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' -o -iname '*.webp' \) 2>/dev/null | sort | tail -n1)
fi

# Apply wallpaper once awww socket is ready
for i in $(seq 1 100); do
  awww query >/dev/null 2>&1 && break
  sleep 0.03
done
if [ -n "$WALL" ] && [ -f "$WALL" ]; then
  awww img "$WALL" --transition-type none >/dev/null 2>&1 || awww img "$WALL" >/dev/null 2>&1 || true
  mkdir -p "$(dirname "$WALL_STATE")"
  printf '%s\n' "$WALL" > "$WALL_STATE"
fi

# Pre-generate today's SVGs (japan-counter.sh is python3; call directly via python3)
python3 "$BASE/scripts/japan-counter.sh" --force >/dev/null 2>&1 || true
python3 "$BASE/scripts/anki-heatmap.py" --force >/dev/null 2>&1 || true

# Wait for Eww IPC up to ~10s
eww_ready=0
for i in $(seq 1 200); do
  if eww --config "$EWW_CFG" ping >/dev/null 2>&1; then eww_ready=1; break; fi
  sleep 0.05
done
echo "eww_ready=$eww_ready"

if [ "$eww_ready" = "1" ]; then
  # Force reload config/scss in case daemon started before scss was ready
  eww --config "$EWW_CFG" reload >/dev/null 2>&1 || true
  sleep 0.15
  JP_SVG=$(bash "$BASE/scripts/japan-svg-path.sh" 2>/dev/null || true)
  ANKI_SVG=$(bash "$BASE/scripts/anki-svg-path.sh" 2>/dev/null || true)
  JDAYS=$(python3 "$BASE/scripts/japan-counter.sh" 2>/dev/null || true)
  [ -n "$JP_SVG" ]   && eww --config "$EWW_CFG" update jp_svg "$JP_SVG" >/dev/null 2>&1 || true
  [ -n "$ANKI_SVG" ] && eww --config "$EWW_CFG" update anki_svg "$ANKI_SVG" >/dev/null 2>&1 || true
  [ -n "$JDAYS" ]    && eww --config "$EWW_CFG" update japan_days "$JDAYS" >/dev/null 2>&1 || true

  # Retry open-many until corner_hud appears (max 6 attempts)
  for attempt in 1 2 3 4 5 6; do
    eww --config "$EWW_CFG" open-many corner_hud staircase_menu japan_counter anki_heatmap >/dev/null 2>&1 || true
    sleep 0.25
    wins=$(eww --config "$EWW_CFG" list-windows 2>/dev/null || true)
    if echo "$wins" | grep -q "corner_hud"; then
      echo "open-many ok on attempt $attempt"
      break
    fi
  done
  eww --config "$EWW_CFG" close cal_popup controls_folder controls_backdrop >/dev/null 2>&1 || true
  rm -f /tmp/sagistic_folder_open
fi

# Background services
if ! pgrep -f "cliphist store" >/dev/null 2>&1; then
  setsid -f wl-paste --type text --watch cliphist store >/dev/null 2>&1
  setsid -f wl-paste --type image --watch cliphist store >/dev/null 2>&1
fi
pgrep -x udiskie >/dev/null 2>&1 || { command -v udiskie >/dev/null 2>&1 && setsid -f udiskie -t >/dev/null 2>&1; }
pgrep -f "battery-alert.sh" >/dev/null 2>&1 || [ -x "$BASE/scripts/battery-alert.sh" ] && setsid -f "$BASE/scripts/battery-alert.sh" >/dev/null 2>&1
pgrep -f "workspace-router.py" >/dev/null 2>&1 || setsid -f python3 "$BASE/scripts/workspace-router.py" >/dev/null 2>&1

python3 "$BASE/scripts/tray-sync.py" >/dev/null 2>&1 &

pgrep -x kitty >/dev/null 2>&1 || hyprctl dispatch exec "kitty" >/dev/null 2>&1
pgrep -f "cava-win" >/dev/null 2>&1 || hyprctl dispatch exec "[workspace 4 silent] kitty --class cava-win --title 'Cava' -o background_opacity=0.72 -o dynamic_background_opacity=yes -o window_padding_width=6 -o font_size=10 -e cava -p /home/sage/sagistic config/cava/config" >/dev/null 2>&1

echo "=== autostart done $(date +%T.%3N) ==="

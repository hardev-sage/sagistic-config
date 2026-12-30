#!/usr/bin/env bash
# Fast persistent startup for Sagistic Config
# Restores wallpaper, Waybar, Eww HUD/calendar/heatmap, and services in parallel.
LOG=/tmp/sagistic-autostart.log
exec >>"$LOG" 2>&1
echo "=== autostart start $(date +%T.%3N) ==="

BASE="$HOME/sagistic config"
EWW_CFG="$BASE/eww"
WB_CFG="$BASE/waybar/config.jsonc"
WB_STYLE="$BASE/waybar/style.css"
WALL_STATE="$HOME/.cache/wal/current_wallpaper.txt"
WP_INI="$HOME/.config/waypaper/config.ini"

# ---- 1. Launch daemons in parallel (guarded so manual re-run never duplicates) ----
pgrep -x awww-daemon >/dev/null 2>&1 || setsid -f awww-daemon >/dev/null 2>&1
pgrep -x waybar      >/dev/null 2>&1 || setsid -f waybar -c "$WB_CFG" -s "$WB_STYLE" >/dev/null 2>&1
pgrep -x eww         >/dev/null 2>&1 || setsid -f eww --config "$EWW_CFG" daemon >/dev/null 2>&1

# Session daemons (polkit, notifications, idle)
for bin in hyprpolkitagent /usr/lib/hyprpolkitagent/hyprpolkitagent /usr/lib/polkit-kde-authentication-agent-1; do
  if command -v "$bin" >/dev/null 2>&1 || [ -x "$bin" ]; then
    pgrep -f "$(basename "$bin")" >/dev/null 2>&1 || setsid -f "$bin" >/dev/null 2>&1
    break
  fi
done
command -v dunst    >/dev/null 2>&1 && { pgrep -x dunst    >/dev/null 2>&1 || setsid -f dunst    >/dev/null 2>&1; }
command -v hypridle >/dev/null 2>&1 && { pgrep -x hypridle >/dev/null 2>&1 || setsid -f hypridle >/dev/null 2>&1; }

# ---- 2. Resolve last wallpaper immediately ----
WALL=""
if [ -f "$WALL_STATE" ]; then
  WALL=$(cat "$WALL_STATE" 2>/dev/null)
fi
if [ -z "$WALL" ] || [ ! -f "$WALL" ]; then
  if [ -f "$WP_INI" ]; then
    WALL=$(grep -E '^wallpaper\s*=' "$WP_INI" 2>/dev/null | head -n1 | cut -d'=' -f2- | xargs || true)
    WALL="${WALL/#\~/$HOME}"
  fi
fi
if [ -z "$WALL" ] || [ ! -f "$WALL" ]; then
  WALL=$(find "$HOME/Pictures/Wallpapers" -maxdepth 1 -type f \
    \( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' -o -iname '*.webp' \) \
    2>/dev/null | sort | tail -n1)
fi

# ---- 3. Wait for awww socket (tiny poll) then apply instantly, no transition ----
for i in $(seq 1 80); do
  if awww query >/dev/null 2>&1; then break; fi
  sleep 0.02
done
if [ -n "$WALL" ] && [ -f "$WALL" ]; then
  awww img "$WALL" --transition-type none >/dev/null 2>&1 || awww img "$WALL" >/dev/null 2>&1 || true
  mkdir -p "$(dirname "$WALL_STATE")"
  printf '%s\n' "$WALL" > "$WALL_STATE"
  echo "wallpaper restored: $WALL"
fi

# ---- 4. Pre-generate today's SVGs BEFORE opening Eww (handles date change across shutdown) ----
bash "$BASE/scripts/japan-counter.sh" --force >/dev/null 2>&1 || true
python3 "$BASE/scripts/anki-heatmap.py" --force >/dev/null 2>&1 || true

# ---- 5. Wait for Eww IPC then push data + open HUD windows immediately ----
for i in $(seq 1 100); do
  if eww --config "$EWW_CFG" ping >/dev/null 2>&1; then break; fi
  sleep 0.02
done

JP_SVG=$(bash "$BASE/scripts/japan-svg-path.sh" 2>/dev/null || true)
ANKI_SVG=$(bash "$BASE/scripts/anki-svg-path.sh" 2>/dev/null || true)
JDAYS=$(bash "$BASE/scripts/japan-counter.sh" 2>/dev/null || true)

[ -n "$JP_SVG" ]   && eww --config "$EWW_CFG" update jp_svg "$JP_SVG" >/dev/null 2>&1 || true
[ -n "$ANKI_SVG" ] && eww --config "$EWW_CFG" update anki_svg "$ANKI_SVG" >/dev/null 2>&1 || true
[ -n "$JDAYS" ]    && eww --config "$EWW_CFG" update japan_days "$JDAYS" >/dev/null 2>&1 || true

eww --config "$EWW_CFG" open-many corner_hud staircase_menu japan_counter anki_heatmap >/dev/null 2>&1 || true
eww --config "$EWW_CFG" close cal_popup controls_folder controls_backdrop >/dev/null 2>&1 || true
rm -f /tmp/sagistic_folder_open

# ---- 6. Background services (detached, non-blocking) ----
if ! pgrep -f "cliphist store" >/dev/null 2>&1; then
  setsid -f wl-paste --type text  --watch cliphist store >/dev/null 2>&1
  setsid -f wl-paste --type image --watch cliphist store >/dev/null 2>&1
fi
pgrep -x udiskie >/dev/null 2>&1 || { command -v udiskie >/dev/null 2>&1 && setsid -f udiskie -t >/dev/null 2>&1; }
pgrep -f "battery-alert.sh" >/dev/null 2>&1 || [ -x "$BASE/scripts/battery-alert.sh" ] && setsid -f "$BASE/scripts/battery-alert.sh" >/dev/null 2>&1
pgrep -f "workspace-router.py" >/dev/null 2>&1 || setsid -f python3 "$BASE/scripts/workspace-router.py" >/dev/null 2>&1

# Tray icons cache lives in /tmp (wiped on cold boot) — refresh once in background
python3 "$BASE/scripts/tray-sync.py" >/dev/null 2>&1 &

# Optional default workspace apps (kept light)
pgrep -x kitty >/dev/null 2>&1 || hyprctl dispatch exec "kitty" >/dev/null 2>&1
pgrep -f "cava-win" >/dev/null 2>&1 || hyprctl dispatch exec "[workspace 4 silent] kitty --class cava-win --title 'Cava' -o background_opacity=0.72 -o dynamic_background_opacity=yes -o window_padding_width=6 -o font_size=10 -e cava -p /home/sage/sagistic config/cava/config" >/dev/null 2>&1

echo "=== autostart done $(date +%T.%3N) ==="

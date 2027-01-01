#!/usr/bin/env bash
set -uo pipefail

BASE="$HOME/sagistic config"
WP_INI="$HOME/.config/waypaper/config.ini"
WALL_STATE="$HOME/.cache/wal/current_wallpaper.txt"
WALL="${1:-}"

if [ -z "$WALL" ] && [ -f "$WP_INI" ]; then
  WALL=$(grep -E '^wallpaper\s*=' "$WP_INI" 2>/dev/null | head -n1 | cut -d'=' -f2- | xargs || true)
  WALL="${WALL/#\~/$HOME}"
fi

if [ -z "$WALL" ] && [ -f "$WALL_STATE" ]; then
  WALL=$(cat "$WALL_STATE" 2>/dev/null || true)
fi

if [ -z "$WALL" ] || [ ! -f "$WALL" ]; then
  WALL=$(find "$HOME/Pictures/Wallpapers" -maxdepth 1 -type f \
    \( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' -o -iname '*.webp' \) \
    2>/dev/null | sort | tail -n1)
fi

if [ -z "$WALL" ] || [ ! -f "$WALL" ]; then
  echo "apply-theme: no wallpaper found" >&2
  exit 1
fi

mkdir -p "$(dirname "$WALL_STATE")"
printf '%s\n' "$WALL" > "$WALL_STATE"

if [ -f "$WP_INI" ]; then
  if grep -qE '^wallpaper\s*=' "$WP_INI"; then
    sed -i "s|^wallpaper\s*=.*|wallpaper = $WALL|" "$WP_INI"
  else
    printf '\nwallpaper = %s\n' "$WALL" >> "$WP_INI"
  fi
  if grep -qE '^post_command\s*=' "$WP_INI"; then
    sed -i "s|^post_command\s*=.*|post_command = bash \"$BASE/scripts/apply-theme.sh\"|" "$WP_INI"
  else
    printf 'post_command = bash "%s/scripts/apply-theme.sh"\n' "$BASE" >> "$WP_INI"
  fi
fi

if ! pgrep -x awww-daemon >/dev/null 2>&1; then
  setsid -f awww-daemon >/dev/null 2>&1
fi

for i in $(seq 1 50); do
  if awww query >/dev/null 2>&1; then break; fi
  sleep 0.02
done

awww img "$WALL" --transition-type any --transition-duration 0.6 >/dev/null 2>&1 \
  || awww img "$WALL" >/dev/null 2>&1 || true

BEST_HEX=$("$BASE/scripts/pick-accent.py" "$WALL" 2>/dev/null || true)

if command -v matugen >/dev/null 2>&1; then
  if [[ "$BEST_HEX" =~ ^#[0-9a-fA-F]{6}$ ]]; then
    matugen color hex "$BEST_HEX" -m dark -t scheme-fidelity --contrast 0.35 >/tmp/sagistic-matugen.log 2>&1 \
      || matugen image "$WALL" -m dark -t scheme-fidelity --contrast 0.35 --source-color-index 0 >>/tmp/sagistic-matugen.log 2>&1 \
      || matugen image "$WALL" -m dark >>/tmp/sagistic-matugen.log 2>&1 || true
  else
    matugen image "$WALL" -m dark -t scheme-fidelity --contrast 0.35 --source-color-index 0 >/tmp/sagistic-matugen.log 2>&1 \
      || matugen image "$WALL" -m dark >>/tmp/sagistic-matugen.log 2>&1 || true
  fi
fi

pkill -USR1 -x cava 2>/dev/null || true
if pgrep -x dunst >/dev/null 2>&1; then
  pkill -x dunst 2>/dev/null || true
  setsid -f dunst >/dev/null 2>&1 || true
fi
"$BASE/scripts/japan-counter.sh" --force >/dev/null 2>&1 || true
"$BASE/scripts/anki-heatmap.py" --force >/dev/null 2>&1 || true

"$BASE/scripts/japan-counter.sh" --force >/dev/null 2>&1 || true
python3 "$BASE/scripts/anki-heatmap.py" --force >/dev/null 2>&1 || true
if command -v eww >/dev/null 2>&1 && eww --config "$BASE/eww" ping >/dev/null 2>&1; then
  ANKI_SVG=$(bash "$BASE/scripts/anki-svg-path.sh" 2>/dev/null || true)
  JP_SVG=$(bash "$BASE/scripts/japan-svg-path.sh" 2>/dev/null || true)
  JDAYS=$(python3 "$BASE/scripts/japan-counter.sh" 2>/dev/null || true)
  [ -n "$ANKI_SVG" ] && eww --config "$BASE/eww" update anki_svg "$ANKI_SVG" >/dev/null 2>&1 || true
  [ -n "$JP_SVG" ]   && eww --config "$BASE/eww" update jp_svg "$JP_SVG" >/dev/null 2>&1 || true
  [ -n "$JDAYS" ]    && eww --config "$BASE/eww" update japan_days "$JDAYS" >/dev/null 2>&1 || true
  eww --config "$BASE/eww" reload >/dev/null 2>&1 || true
fi
hyprctl reload >/dev/null 2>&1 || true
pgrep -x waybar >/dev/null 2>&1 && pkill -SIGUSR2 -x waybar >/dev/null 2>&1 || true

if pgrep -x eww >/dev/null 2>&1; then
  eww --config "$BASE/eww" reload >/dev/null 2>&1 || true
fi

pidof kitty >/dev/null 2>&1 && kill -SIGUSR1 "$(pidof kitty)" 2>/dev/null || true

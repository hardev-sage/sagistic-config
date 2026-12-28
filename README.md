# Sagistic Config — Modular Hyprland Rice

Hardware: Intel Core i3-4005U (Haswell) · Intel HD Graphics 4400 (`i915` pinned) · 8 GB DDR3 + zram · eDP-1 1366x768@60 · Hyprland 0.57.2 (Lua config, Aquamarine 0.16.0).

## Design Rules
- Zero feature cutting: blur, shadows, rounding, smooth animations kept, Haswell-tuned.
- 100% dynamic wallpaper colors via Matugen → Hyprland, Waybar, Rofi, Eww HUD + staircase.
- 5 workspaces only (1–5).
- Single source of truth: `~/sagistic config/`; `~/.config/*` are symlinks.
- Safe validation before reload: `Hyprland --verify-config`, `rofi -dump-theme`, Matugen output checks.

## Repository Layout
~/sagistic config/
├── hyprland.lua                 # entry point (loads modules via absolute base path)
├── conf/
│   ├── variables.lua            # mainMod, terminal, menu, browser, keymap vars
│   ├── env.lua                  # AQ_DRM_DEVICES i915 pin, Wayland toolkit env
│   ├── monitors.lua             # eDP-1 1366x768@60 + 5 persistent workspaces
│   ├── input.lua                # keyboard, touchpad, 3-finger swipe
│   ├── theme.lua                # Matugen-generated Hyprland colors
│   ├── appearance.lua           # blur/shadows/rounding/animations
│   ├── keybinds.lua             # requested keymap + media keys
│   ├── windowrules.lua          # workspace + float + layer rules
│   └── autostart.lua            # launches scripts/autostart.sh
├── eww/
│   ├── eww.yuck                 # corner_hud, staircase_menu, cal_popup
│   └── eww.scss                 # Matugen-generated
├── waybar/
│   ├── config.jsonc             # 5 workspaces, clock, media, tray, power
│   ├── style.css                # imports colors.css
│   └── colors.css               # Matugen-generated
├── rofi/
│   ├── config.rasi              # drun+window launcher
│   └── colors.rasi              # Matugen-generated
├── matugen/
│   ├── config.toml              # dark mode, 4 templates
│   └── templates/
│       ├── hyprland.lua.tpl     → conf/theme.lua
│       ├── eww.scss.tpl         → eww/eww.scss
│       ├── waybar.css.tpl       → waybar/colors.css
│       └── rofi.rasi.tpl        → rofi/colors.rasi
└── scripts/
    ├── apply-theme.sh           # wallpaper + matugen + reload everything
    ├── autostart.sh             # boot: awww, waybar, eww, waypaper restore
    ├── hud-launch.sh            # staircase buttons (kitty/zed/music/signal)
    ├── pick-accent.py           # chooses source color for Matugen
    ├── hud-astro.py             # date/day/weather/moon for HUD
    ├── media-status.sh          # Waybar media module
    ├── battery-alert.sh         # low-battery notification
    └── wallpaper-picker.sh      # Rofi wallpaper chooser

## Keymap
| Key | Action |
|---|---|
| Super (tap alone) | Rofi launcher |
| Super + Q | Kitty |
| Super + B | Zen Browser |
| Super + L | Hyprlock |
| Super + C | Close window |
| Print | Flameshot GUI |
| Shift + Print | Flameshot full → ~/Pictures |
| Super + 1..5 | Workspaces 1–5 |
| Super + Shift + 1..5 | Move window to workspace 1–5 |
| Super + Shift + W | Waypaper |
| Super + R | Rofi (backup) |
| Super + E | Dolphin |
| Super + V | Toggle float |
| Super + P | Pseudo |
| Super + J | Togglesplit |
| Super + S | Scratchpad |
| Super + Shift + V | Clipboard history (cliphist + rofi) |
| Alt + Super + F | Wlogout |
| XF86 keys | Volume, mic mute, brightness, media |

## Matugen Pipeline
1. Pick wallpaper with Waypaper (`Super+Shift+W`) or run `scripts/apply-theme.sh /path/to/image`.
2. `apply-theme.sh` sets awww wallpaper, calls `pick-accent.py` → `matugen color hex` / `matugen image`, regenerating:
   - `conf/theme.lua` (Hyprland borders)
   - `eww/eww.scss` (HUD + staircase + calendar)
   - `waybar/colors.css`
   - `rofi/colors.rasi`
3. Reloads Hyprland (`hyprctl reload`), pings Waybar (`SIGUSR2`), reloads Eww, refreshes kitty.
4. All surfaces change together.

## Symlink Cutover
Already applied:
- `~/.config/hypr/hyprland.lua` → `~/sagistic config/hyprland.lua`
- `~/.config/hypr/conf` → `~/sagistic config/conf`
- `~/.config/hypr/scripts` → `~/sagistic config/scripts`
- `~/.config/waybar` → `~/sagistic config/waybar`
- `~/.config/rofi` → `~/sagistic config/rofi`
- `~/.config/eww` → `~/sagistic config/eww`
- `~/.config/matugen` → `~/sagistic config/matugen`

Backups of previous configs live under `~/.config/sagistic-backup-*`.

## Notes
- Eww calendar opens via Waybar clock click using explicit `--config` path and toggles `cal_popup`.
- Waybar `persistent-workspaces` is limited to 1–5.
- Keep `matugen/config.toml` and `matugen/templates/` in sync when adding new targets.

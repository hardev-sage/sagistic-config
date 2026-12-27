# Sagistic Config — Modular Hyprland Lua Rice

Hardware: Intel i3-4005U / Intel HD 4400 (`i915` pinned) / 8 GB RAM / eDP-1 1366x768@60.

## Rules
- Zero feature cutting: blur, shadows, rounding, smooth animations kept, Haswell-tuned.
- Dynamic Matugen colors from wallpaper to Hyprland, Waybar, Rofi, Eww staircase.
- 5 workspaces only.
- Keymap: Super alone = Rofi, Super+Q = kitty, Super+L = hyprlock, Super+B = zen-browser, Super+C = close, Print = screenshot, Super+1..5 workspaces.

## Lua Layout
~/sagistic config/
├── hyprland.lua
├── conf/
│   ├── variables.lua, env.lua, monitors.lua, input.lua
│   ├── theme.lua (Matugen output)
│   ├── appearance.lua, keybinds.lua, windowrules.lua, autostart.lua
├── scripts/ (start-daemons.sh, matugen-reload.sh)
├── matugen/ (config.toml + templates)
├── eww-staircase/ (staircase widget)
├── rofi/ (config.rasi + colors.rasi)
└── waybar/ (config.jsonc + style.css + colors.css)

Symlinks in ~/.config: hypr/hyprland.lua, hypr/conf, hypr/scripts, waybar, rofi, matugen.

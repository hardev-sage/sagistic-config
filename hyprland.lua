-- Sagistic Config — Modular Hyprland Lua Entry Point
-- Hyprland 0.57.2 (Aquamarine 0.16.0)
-- Modules in ~/sagistic config/conf/, live via ~/.config/hypr/conf symlink.
-- Absolute base path means --verify-config works before symlinks are created.

local base = "/home/sage/sagistic config"
local vars  = dofile(base .. "/conf/variables.lua")
local theme = dofile(base .. "/conf/theme.lua")

dofile(base .. "/conf/env.lua")(vars)
dofile(base .. "/conf/monitors.lua")(vars)
dofile(base .. "/conf/input.lua")(vars)
dofile(base .. "/conf/appearance.lua")(vars, theme)
dofile(base .. "/conf/keybinds.lua")(vars)
dofile(base .. "/conf/windowrules.lua")(vars)
dofile(base .. "/conf/autostart.lua")(vars)

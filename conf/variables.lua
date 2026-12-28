return {
  mainMod        = "SUPER",
  terminal       = "kitty",
  fileManager    = "dolphin",
  menu           = "rofi -show drun",
  browser        = "zen-browser",
  lock           = "hyprlock",
  wallpaper      = "waypaper",
  powerMenu      = "wlogout -b 5",
  screenshot     = "flameshot gui",
  clipboard      = "cliphist list | rofi -dmenu | cliphist decode | wl-copy",
  shutdown       = "command -v hyprshutdown >/dev/null 2>&1 && hyprshutdown || hyprctl dispatch 'hl.dsp.exit()'",
  workspaceCount = 5,
}

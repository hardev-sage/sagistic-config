return function(vars)
  local mainMod = vars.mainMod
  local terminal = vars.terminal
  local fileManager = vars.fileManager
  local menu = vars.menu
  local browser = vars.browser
  local lock = vars.lock
  local wallpaper = vars.wallpaper
  local powerMenu = vars.powerMenu
  local screenshot = vars.screenshot
  local clipboard = vars.clipboard
  local shutdown = vars.shutdown

  -- Super alone -> Rofi (release bind)
  hl.bind("SUPER + code:133", hl.dsp.exec_cmd(menu), { release = true })

  -- Core keymap
  hl.bind(mainMod .. " + Q", hl.dsp.exec_cmd(terminal))
  hl.bind(mainMod .. " + B", hl.dsp.exec_cmd(browser))
  hl.bind(mainMod .. " + L", hl.dsp.exec_cmd(lock))
  hl.bind(mainMod .. " + C", hl.dsp.window.close())
  hl.bind("Print", hl.dsp.exec_cmd(screenshot))
  hl.bind("SHIFT + Print", hl.dsp.exec_cmd("flameshot full -p /home/sage/Pictures"))

  -- Ergonomics
  hl.bind(mainMod .. " + E", hl.dsp.exec_cmd(fileManager))
  hl.bind(mainMod .. " + R", hl.dsp.exec_cmd(menu))
  hl.bind(mainMod .. " + M", hl.dsp.exec_cmd(shutdown))
  hl.bind(mainMod .. " + V", hl.dsp.window.float({ action = "toggle" }))
  hl.bind(mainMod .. " + P", hl.dsp.window.pseudo())
  hl.bind(mainMod .. " + J", hl.dsp.layout("togglesplit"))
  hl.bind(mainMod .. " + G", hl.dsp.exec_cmd("hyprctl dispatch layoutmsg togglesplit"))
  hl.bind(mainMod .. " + SHIFT + W", hl.dsp.exec_cmd(wallpaper))
  hl.bind(mainMod .. " + SHIFT + V", hl.dsp.exec_cmd(clipboard))
  hl.bind("ALT + SUPER + F", hl.dsp.exec_cmd(powerMenu))

  -- Focus
  hl.bind(mainMod .. " + left",  hl.dsp.focus({ direction = "left" }))
  hl.bind(mainMod .. " + right", hl.dsp.focus({ direction = "right" }))
  hl.bind(mainMod .. " + up",    hl.dsp.focus({ direction = "up" }))
  hl.bind(mainMod .. " + down",  hl.dsp.focus({ direction = "down" }))

  -- 5 workspaces only
  for i = 1, 5 do
    hl.bind(mainMod .. " + " .. i, hl.dsp.focus({ workspace = i }))
    hl.bind(mainMod .. " + SHIFT + " .. i, hl.dsp.window.move({ workspace = i }))
  end

  -- Secret workspace 6
  hl.bind(mainMod .. " + ALT + SHIFT + 6", hl.dsp.focus({ workspace = 6 }))
  hl.bind(mainMod .. " + ALT + SHIFT + M", hl.dsp.exec_cmd("hyprctl dispatch movetoworkspacesilent 6"))

  -- Scratchpad
  hl.bind(mainMod .. " + S",         hl.dsp.workspace.toggle_special("magic"))
  hl.bind(mainMod .. " + SHIFT + S", hl.dsp.window.move({ workspace = "special:magic" }))

  -- Bounded scroll 1..5
  hl.bind(mainMod .. " + mouse_down", hl.dsp.exec_cmd("bash /home/sage/.config/hypr/scripts/ws-cycle.sh next"))
  hl.bind(mainMod .. " + mouse_up",   hl.dsp.exec_cmd("bash /home/sage/.config/hypr/scripts/ws-cycle.sh prev"))

  -- Drag / resize
  hl.bind(mainMod .. " + mouse:272", hl.dsp.window.drag(),   { mouse = true })
  hl.bind(mainMod .. " + mouse:273", hl.dsp.window.resize(), { mouse = true })

  -- Audio / brightness / media
  hl.bind("XF86AudioRaiseVolume", hl.dsp.exec_cmd("wpctl set-volume -l 1 @DEFAULT_AUDIO_SINK@ 5%+"), { locked = true, repeating = true })
  hl.bind("XF86AudioLowerVolume", hl.dsp.exec_cmd("wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%-"), { locked = true, repeating = true })
  hl.bind("XF86AudioMute", hl.dsp.exec_cmd("wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle"), { locked = true, repeating = true })
  hl.bind("XF86AudioMicMute", hl.dsp.exec_cmd("wpctl set-mute @DEFAULT_AUDIO_SOURCE@ toggle"), { locked = true, repeating = true })
  hl.bind("XF86MonBrightnessUp", hl.dsp.exec_cmd("brightnessctl -e4 -n2 set 5%+"), { locked = true, repeating = true })
  hl.bind("XF86MonBrightnessDown", hl.dsp.exec_cmd("brightnessctl -e4 -n2 set 5%-"), { locked = true, repeating = true })
  hl.bind("XF86AudioNext", hl.dsp.exec_cmd("playerctl next"), { locked = true })
  hl.bind("XF86AudioPause", hl.dsp.exec_cmd("playerctl play-pause"), { locked = true })
  hl.bind("XF86AudioPlay", hl.dsp.exec_cmd("playerctl play-pause"), { locked = true })
  hl.bind("XF86AudioPrev", hl.dsp.exec_cmd("playerctl previous"), { locked = true })

  -- Wave 1
  hl.bind(mainMod .. " + slash", hl.dsp.exec_cmd("bash /home/sage/.config/hypr/scripts/keybinds-help.sh"))
  hl.bind(mainMod .. " + Print", hl.dsp.exec_cmd("bash /home/sage/.config/hypr/scripts/screenshot-region.sh"))
  hl.bind(mainMod .. " + SHIFT + Y", hl.dsp.exec_cmd("bash /home/sage/.config/hypr/scripts/stream-audio-launch.sh"))
  hl.bind(mainMod .. " + TAB", hl.dsp.exec_cmd("rofi -show window"))
  hl.bind(mainMod .. " + SHIFT + C", hl.dsp.exec_cmd("bash /home/sage/.config/hypr/scripts/cava-relaunch.sh"))
  hl.bind("ALT + " .. mainMod .. " + P", hl.dsp.exec_cmd("bash /home/sage/.config/hypr/scripts/power-profile.sh"))
end

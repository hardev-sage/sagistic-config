return function(vars)
  hl.window_rule({ name = "suppress-maximize-events", match = { class = ".*" }, suppress_event = "maximize" })
  hl.window_rule({ name = "fix-xwayland-drags", match = { class = "^$", title = "^$", xwayland = true, float = true, fullscreen = false, pin = false }, no_focus = true })
  hl.window_rule({ name = "move-hyprland-run", match = { class = "hyprland-run" }, move = "20 monitor_h-120", float = true })

  -- WS2: browsers, freetube, rnote, PDF apps
  hl.window_rule({ name = "ws2-browsers", match = { class = "^(zen|zen-alpha|firefox|brave-browser|chromium|google-chrome|freetube|FreeTube)$" }, workspace = "2" })
  hl.window_rule({ name = "ws2-docs-notes", match = { class = "^(org.kde.okular|okular|org.gnome.Evince|evince|org.pwmt.zathura|zathura|com.github.flxzt.rnote|rnote)$" }, workspace = "2" })

  -- WS3: comms, code editors, system apps
  hl.window_rule({ name = "ws3-comm", match = { class = "^(signal|Signal|discord|vesktop|org.telegram.desktop|telegram-desktop|whatsapp|whatsapp-nativefier|org.gnome.Fractal|element)$" }, workspace = "3" })
  hl.window_rule({ name = "ws3-code", match = { class = "^(dev.zed.Zed|zed|Zed|code|Code|vscodium|kate|org.kde.kate|gedit|org.gnome.gedit)$" }, workspace = "3" })
  hl.window_rule({ name = "ws3-system", match = { class = "^(gnome-control-center|org.gnome.Settings|systemsettings|org.kde.systemsettings|org.kde.plasma-systemmonitor|org.gnome.SystemMonitor|missioncenter|org.kde.kinfocenter|org.gnome.baobab|gparted|org.gnome.DiskUtility|pavucontrol|org.pulseaudio.pavucontrol|better-control|better_control|nm-connection-editor)$" }, workspace = "3" })

  -- WS4: music, cava, terminal music
  hl.window_rule({ name = "ws4-media", match = { class = "^(simpmusic|SimpMusic|spotify|Spotify)$" }, workspace = "4" })
  hl.window_rule({ name = "ws4-cava", match = { class = "^(cava-win)$" }, workspace = "4 silent" })
  hl.window_rule({ name = "ws4-music-terminal", match = { class = "^(music-win)$" }, workspace = "4 silent" })

  -- WS5: video players
  hl.window_rule({ name = "ws5-video", match = { class = "^(mpv|vlc|VLC|celluloid|io.github.celluloid_player.Celluloid|totem|org.gnome.Totem|haruna|org.kde.haruna)$" }, workspace = "5" })

  -- Floats
  hl.window_rule({ name = "dolphin-always-float", match = { class = "^(org\\.kde\\.dolphin|dolphin)$" }, float = true, size = "880 560", center = true })
  hl.window_rule({ name = "waypaper-always-float", match = { class = "^(waypaper|Waypaper)$" }, float = true, size = "780 540", center = true })
  hl.window_rule({ name = "float-better-control", match = { class = "^(better-control|better_control)$" }, float = true, size = "760 520", center = true })
  hl.window_rule({ name = "float-pavucontrol", match = { class = "^(org.pulseaudio.pavucontrol|pavucontrol)$" }, float = true, size = "720 480", center = true })
  hl.window_rule({ name = "flameshot-always-float", match = { class = "^(flameshot)$" }, float = true, center = true })

  -- Layers
  hl.layer_rule({ name = "waybar-no-blur", match = { namespace = "^waybar$" }, blur = true, ignore_alpha = 1.0 })
  hl.layer_rule({ name = "rofi-frosted-blur", match = { namespace = "^rofi$" }, blur = true, ignore_alpha = 0.2 })
end

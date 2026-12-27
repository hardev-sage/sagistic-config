return function(vars)
  hl.window_rule({
    name = "suppress-maximize-events",
    match = { class = ".*" },
    suppress_event = "maximize",
  })

  hl.window_rule({
    name = "fix-xwayland-drags",
    match = {
      class = "^$",
      title = "^$",
      xwayland = true,
      float = true,
      fullscreen = false,
      pin = false,
    },
    no_focus = true,
  })

  hl.window_rule({
    name = "move-hyprland-run",
    match = { class = "hyprland-run" },
    move = "20 monitor_h-120",
    float = true,
  })

  -- Workspace 2: browsers & docs
  hl.window_rule({
    name = "ws2-browsers",
    match = { class = "^(zen|zen-alpha|firefox|brave-browser|chromium|google-chrome)$" },
    workspace = "2",
  })
  hl.window_rule({
    name = "ws2-docs-notes",
    match = { class = "^(org.kde.okular|okular|org.gnome.Evince|evince|org.pwmt.zathura|zathura|com.github.flxzt.rnote|rnote)$" },
    workspace = "2",
  })

  -- Workspace 3: comm & Zed
  hl.window_rule({
    name = "ws3-comm",
    match = { class = "^(signal|Signal|discord|vesktop|org.telegram.desktop|telegram-desktop)$" },
    workspace = "3",
  })
  hl.window_rule({
    name = "ws3-zed",
    match = { class = "^(dev.zed.Zed|zed|Zed)$" },
    workspace = "3",
  })

  -- Workspace 4: media & cava
  hl.window_rule({
    name = "ws4-media",
    match = { class = "^(simpmusic|SimpMusic|spotify|Spotify|mpv|vlc)$" },
    workspace = "4",
  })
  hl.window_rule({
    name = "ws4-cava",
    match = { class = "^(cava-win)$" },
    workspace = "4 silent",
  })

  -- Floating utilities
  hl.window_rule({
    name = "dolphin-always-float",
    match = { class = "^(org\\.kde\\.dolphin|dolphin)$" },
    float = true,
    size = "880 560",
    center = true,
  })
  hl.window_rule({
    name = "waypaper-always-float",
    match = { class = "^(waypaper|Waypaper)$" },
    float = true,
    size = "780 540",
    center = true,
  })
  hl.window_rule({
    name = "float-better-control",
    match = { class = "^(better-control|better_control)$" },
    float = true,
    size = "760 520",
    center = true,
  })
  hl.window_rule({
    name = "float-pavucontrol",
    match = { class = "^(org.pulseaudio.pavucontrol|pavucontrol)$" },
    float = true,
    size = "720 480",
    center = true,
  })
  hl.window_rule({
    name = "flameshot-always-float",
    match = { class = "^(flameshot)$" },
    float = true,
    center = true,
  })

  -- Layer rules (Waybar & Rofi blur)
  hl.layer_rule({
    name = "waybar-no-blur",
    match = { namespace = "^waybar$" },
    blur = true,
    ignore_alpha = 1.0,
  })
  hl.layer_rule({
    name = "rofi-frosted-blur",
    match = { namespace = "^rofi$" },
    blur = true,
    ignore_alpha = 0.2,
  })
end

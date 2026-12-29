return function(vars, theme)
  local function rgba(hex, alpha)
    hex = tostring(hex or ""):gsub("#", "")
    if #hex == 6 then hex = hex .. (alpha or "ff") end
    return "rgba(" .. hex .. ")"
  end
  local primary = rgba(theme.primary, "ff")
  local secondary = rgba(theme.secondary, "ff")
  local outline = rgba(theme.outline, "cc")

  hl.config({
    general = {
      gaps_in = 5, gaps_out = 20, border_size = 2,
      col = {
        active_border = { colors = { primary, secondary }, angle = 45 },
        inactive_border = outline,
      },
      resize_on_border = false, allow_tearing = false, layout = "dwindle",
    },
    decoration = {
      rounding = 10, rounding_power = 2,
      active_opacity = 1.0, inactive_opacity = 1.0,
      shadow = { enabled = true, range = 4, render_power = 3, color = 0xee1a1a1a },
      blur = { enabled = true, size = 3, passes = 1, vibrancy = 0.1696 },
    },
    animations = { enabled = true },
    dwindle = { preserve_split = true },
    master = { new_status = "master" },
    scrolling = { fullscreen_on_one_column = true },
    misc = { force_default_wallpaper = -1, disable_hyprland_logo = false },
    layers = { allow_new_top_layers_over_existing_fullscreen = true },
  })
  hl.curve("easeOutQuint",   { type = "bezier", points = { {0.23, 1},    {0.32, 1}    } })
  hl.curve("easeInOutCubic", { type = "bezier", points = { {0.65, 0.05}, {0.36, 1}    } })
  hl.curve("linear",         { type = "bezier", points = { {0, 0},       {1, 1}       } })
  hl.curve("almostLinear",   { type = "bezier", points = { {0.5, 0.5},   {0.75, 1}    } })
  hl.curve("quick",          { type = "bezier", points = { {0.15, 0},    {0.1, 1}     } })
  hl.curve("easy",           { type = "spring", mass = 1, stiffness = 238.1191, damping = 24.21279333 })
  hl.animation({ leaf = "global",        enabled = true, speed = 10,   bezier = "default" })
  hl.animation({ leaf = "border",        enabled = true, speed = 5.39, bezier = "easeOutQuint" })
  hl.animation({ leaf = "windows",       enabled = true, speed = 4.79, spring = "easy" })
  hl.animation({ leaf = "windowsIn",     enabled = true, speed = 4.1,  spring = "easy",         style = "popin 87%" })
  hl.animation({ leaf = "windowsOut",    enabled = true, speed = 1.49, bezier = "linear",       style = "popin 87%" })
  hl.animation({ leaf = "fadeIn",        enabled = true, speed = 1.73, bezier = "almostLinear" })
  hl.animation({ leaf = "fadeOut",       enabled = true, speed = 1.46, bezier = "almostLinear" })
  hl.animation({ leaf = "fade",          enabled = true, speed = 3.03, bezier = "quick" })
  hl.animation({ leaf = "layers",        enabled = true, speed = 3.81, bezier = "easeOutQuint" })
  hl.animation({ leaf = "layersIn",      enabled = true, speed = 4,    bezier = "easeOutQuint", style = "fade" })
  hl.animation({ leaf = "layersOut",     enabled = true, speed = 1.5,  bezier = "linear",       style = "fade" })
  hl.animation({ leaf = "workspaces", enabled = true, speed = 4.0, bezier = "easeOutQuint", style = "slidefade" })
  hl.animation({ leaf = "workspacesIn", enabled = true, speed = 4.0, bezier = "easeOutQuint", style = "slidefade" })
  hl.animation({ leaf = "workspacesOut", enabled = true, speed = 4.0, bezier = "easeOutQuint", style = "slidefade" })
  hl.animation({ leaf = "zoomFactor",    enabled = true, speed = 7,    bezier = "quick" })
  -- Smart gaps: no gaps/borders when single tiled window or fullscreen
  hl.workspace_rule({ workspace = "w[tv1]", gaps_out = 0, gaps_in = 0 })
  hl.workspace_rule({ workspace = "f[1]",   gaps_out = 0, gaps_in = 0 })
  hl.window_rule({
    name  = "no-gaps-wtv1",
    match = { float = false, workspace = "w[tv1]" },
    border_size = 0,
    rounding    = 0,
  })
  hl.window_rule({
    name  = "no-gaps-f1",
    match = { float = false, workspace = "f[1]" },
    border_size = 0,
    rounding    = 0,
  })
end

return function(vars, theme)
  local function to_rgba(s, alpha)
    alpha = alpha or "ff"
    if type(s) ~= "string" then return "rgba(ffffffff)" end
    if s:match("^rgba%(") then return s end
    local hex = s:gsub("#", "")
    if #hex == 8 then return "rgba(" .. hex .. ")" end
    if #hex == 6 then return "rgba(" .. hex .. alpha .. ")" end
    return "rgba(ffffffff)"
  end

  local function to_num(s, alpha)
    alpha = alpha or "ee"
    if type(s) == "number" then return s end
    if type(s) ~= "string" then return 0xee1a1a1a end
    local hex = s:gsub("#", "")
    if #hex == 6 then hex = alpha .. hex end
    return tonumber(hex, 16) or 0xee1a1a1a
  end

  local primary   = to_rgba(theme.primary, "ff")
  local secondary = to_rgba(theme.secondary, "ff")
  local outline   = to_rgba(theme.outline, "cc")
  local shadow    = to_num(theme.shadow, "80")

  hl.config({
    general = {
      gaps_in = 5,
      gaps_out = 15,
      border_size = 2,
      col = {
        active_border = { colors = { primary, secondary }, angle = 45 },
        inactive_border = outline,
      },
      resize_on_border = true,
      allow_tearing = false,
      layout = "dwindle",
    },

    decoration = {
      rounding = 10,
      rounding_power = 2,
      active_opacity = 1.0,
      inactive_opacity = 0.97,
      shadow = {
        enabled = true,
        range = 6,
        render_power = 3,
        color = shadow,
      },
      blur = {
        enabled = true,
        size = 3,
        passes = 1,
        vibrancy = 0.12,
      },
    },

    animations = { enabled = true },

    dwindle = { preserve_split = true },
    master = { new_status = "master" },
    scrolling = { fullscreen_on_one_column = true },

    misc = {
      force_default_wallpaper = -1,
      disable_hyprland_logo = false,
    },

    layers = {
      allow_new_top_layers_over_existing_fullscreen = true,
    },
  })

  hl.curve("sagOut", { type = "bezier", points = { { 0.23, 1 }, { 0.32, 1 } } })
  hl.curve("sagInOut", { type = "bezier", points = { { 0.65, 0.05 }, { 0.36, 1 } } })
  hl.curve("sagLinear", { type = "bezier", points = { { 0, 0 }, { 1, 1 } } })
  hl.curve("sagQuick", { type = "bezier", points = { { 0.15, 0 }, { 0.1, 1 } } })
  hl.curve("sagSpring", { type = "spring", mass = 1, stiffness = 238.1191, damping = 24.21279333 })

  hl.animation({ leaf = "global", enabled = true, speed = 10, bezier = "sagLinear" })
  hl.animation({ leaf = "border", enabled = true, speed = 5.39, bezier = "sagOut" })
  hl.animation({ leaf = "windows", enabled = true, speed = 3.2, spring = "sagSpring", style = "slide" })
  hl.animation({ leaf = "windowsIn", enabled = true, speed = 3.2, spring = "sagSpring", style = "popin 87%" })
  hl.animation({ leaf = "windowsOut", enabled = true, speed = 2.5, bezier = "sagOut", style = "popin 87%" })
  hl.animation({ leaf = "fadeIn", enabled = true, speed = 1.73, bezier = "sagInOut" })
  hl.animation({ leaf = "fadeOut", enabled = true, speed = 1.46, bezier = "sagInOut" })
  hl.animation({ leaf = "fade", enabled = true, speed = 2.8, bezier = "sagOut" })
  hl.animation({ leaf = "layers", enabled = true, speed = 2.5, bezier = "sagOut", style = "popin 88%" })
  hl.animation({ leaf = "layersIn", enabled = true, speed = 3.8, bezier = "sagOut", style = "fade" })
  hl.animation({ leaf = "layersOut", enabled = true, speed = 1.5, bezier = "sagLinear", style = "fade" })
  hl.animation({ leaf = "workspaces", enabled = true, speed = 3.2, spring = "sagSpring", style = "slide" })
  hl.animation({ leaf = "workspacesIn", enabled = true, speed = 1.21, bezier = "sagInOut", style = "fade" })
  hl.animation({ leaf = "workspacesOut", enabled = true, speed = 1.94, bezier = "sagInOut", style = "fade" })
  hl.animation({ leaf = "zoomFactor", enabled = true, speed = 7, bezier = "sagQuick" })
end

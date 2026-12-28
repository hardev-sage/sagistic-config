return function(vars)
  hl.monitor({ output = "eDP-1", mode = "1366x768@60", position = "0x0", scale = 1 })
  for i = 1, vars.workspaceCount do
    hl.workspace_rule({ workspace = tostring(i), persistent = true })
  end
  -- Secret workspace 6: persistent, hidden from Waybar
  hl.workspace_rule({ workspace = "6", persistent = true })
end

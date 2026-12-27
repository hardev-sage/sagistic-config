return function(vars)
  hl.on("hyprland.start", function()
    hl.exec_cmd("/home/sage/.config/hypr/scripts/start-daemons.sh")
  end)
end

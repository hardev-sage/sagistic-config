{
  "$schema": "https://github.com/fastfetch-cli/fastfetch/raw/dev/doc/json_schema.json",
  "logo": {
    "type": "data",
    "source": "/home/sage/sagistic config/fastfetch/logo.txt",
    "padding": { "top": 1, "left": 1, "right": 3 },
    "color": {
      "1": "{{ colors.primary.default.hex }}",
      "2": "{{ colors.secondary.default.hex }}",
      "3": "{{ colors.tertiary.default.hex }}"
    }
  },
  "display": {
    "separator": " │ ",
    "key": { "width": 11 },
    "color": {
      "keys": "{{ colors.primary.default.hex }}",
      "title": "{{ colors.primary.default.hex }}",
      "output": "{{ colors.on_surface.default.hex }}"
    }
  },
  "modules": [
    { "type": "title", "format": "{user-name}@{host-name}" },
    { "type": "custom", "key": "── Software ──", "format": "" },
    { "type": "os", "key": "OS", "format": "{name} {version}" },
    { "type": "kernel", "key": "Kernel", "format": "{release}" },
    { "type": "wm", "key": "WM", "format": "{name}" },
    { "type": "packages", "key": "Pkgs", "format": "{all}" },
    { "type": "shell", "key": "Shell", "format": "{name} {version}" },
    { "type": "terminal", "key": "Term", "format": "{name}" },
    { "type": "terminalfont", "key": "Font", "format": "{name} {size}" },
    { "type": "icons", "key": "Icons", "format": "{theme}" },
    { "type": "custom", "key": "── Hardware ──", "format": "" },
    { "type": "cpu", "key": "CPU", "format": "{name} ({cores}c/{threads}t)" },
    { "type": "gpu", "key": "GPU", "format": "{name}", "hideType": "discrete" },
    { "type": "memory", "key": "RAM", "format": "{used} / {total}" },
    { "type": "swap", "key": "Swap", "format": "{used} / {total}" },
    { "type": "disk", "key": "Disk", "folders": "/", "format": "{size-used} / {size-total}" },
    { "type": "battery", "key": "Bat", "format": "{capacity}% ({status})" },
    { "type": "localip", "key": "IP", "format": "{ipv4}" },
    { "type": "uptime", "key": "Uptime", "format": "{formatted}" }
  ]
}

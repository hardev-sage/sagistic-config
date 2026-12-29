[general]
framerate = 60
sensitivity = 100
bars = 0
bar_delimiter = 0

[input]
method = pulse
source = auto

[output]
method = ncurses
data_format = ascii
ascii_max_range = 7

[color]
background = '{{ colors.surface.default.hex }}'
foreground = '{{ colors.primary.default.hex }}'
gradient = 1
gradient_color_1 = '{{ colors.tertiary.default.hex }}'
gradient_color_2 = '{{ colors.primary.default.hex }}'
gradient_color_3 = '{{ colors.secondary.default.hex }}'
gradient_color_4 = '{{ colors.primary.default.hex }}'

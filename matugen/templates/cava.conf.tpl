[general]
framerate = 45
sensitivity = 130
bars = 0
bar_delimiter = 1

[input]
method = pulse
source = auto

[output]
method = ncurses

[color]
background = '{{ colors.surface.default.hex }}'
foreground = '{{ colors.primary.default.hex }}'
gradient = 1
horizontal_gradient = true
gradient_color_1 = '{{ colors.tertiary.default.hex }}'
gradient_color_2 = '{{ colors.primary.default.hex }}'
gradient_color_3 = '{{ colors.secondary.default.hex }}'
gradient_color_4 = '{{ colors.primary.default.hex }}'

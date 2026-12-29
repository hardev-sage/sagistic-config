[global]
    monitor = 0
    follow = mouse
    width = (280, 360)
    height = (40, 220)
    origin = top-right
    offset = 16x52
    scale = 0
    notification_limit = 6
    progress_bar = true
    progress_bar_height = 6
    progress_bar_frame_width = 1
    progress_bar_min_width = 120
    progress_bar_max_width = 260
    indicate_hidden = yes
    transparency = 12
    separator_height = 0
    padding = 12
    horizontal_padding = 14
    text_icon_padding = 10
    frame_width = 2
    frame_color = "{{ colors.primary.default.hex }}"
    gap_size = 6
    separator_color = frame
    sort = yes
    idle_threshold = 120
    font = Maple Mono NF 10
    line_height = 0
    markup = full
    format = "<b>%s</b>\n%b"
    alignment = left
    vertical_alignment = center
    show_age_threshold = 60
    ellipsize = middle
    ignore_newline = no
    stack_duplicates = true
    hide_duplicate_count = false
    show_indicators = no
    icon_position = left
    min_icon_size = 24
    max_icon_size = 36
    sticky_history = yes
    history_length = 20
    dmenu = /usr/bin/rofi -dmenu -p dunst:
    browser = /usr/bin/xdg-open
    always_run_script = true
    title = Dunst
    class = Dunst
    corner_radius = 14
    ignore_dbusclose = false

[urgency_low]
    background = "{{ colors.surface.default.hex }}"
    foreground = "{{ colors.on_surface.default.hex }}"
    timeout = 5

[urgency_normal]
    background = "{{ colors.surface.default.hex }}"
    foreground = "{{ colors.on_surface.default.hex }}"
    frame_color = "{{ colors.primary.default.hex }}"
    timeout = 8

[urgency_critical]
    background = "{{ colors.surface.default.hex }}"
    foreground = "{{ colors.on_surface.default.hex }}"
    frame_color = "{{ colors.error.default.hex }}"
    timeout = 0

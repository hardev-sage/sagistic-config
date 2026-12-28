$surface: {{ colors.surface.default.hex }};
$primary: {{ colors.primary.default.hex }};
$on_primary: {{ colors.on_primary.default.hex }};
$on_surface: {{ colors.on_surface.default.hex }};
$outline: {{ colors.outline.default.hex }};

* { font-family: "Maple Mono NF", "JetBrainsMono Nerd Font", sans-serif; }
window, .hud-transparent { background-color: transparent; background-image: none; }

.cal-box {
  background-color: rgba($surface, 0.92);
  border: 2px solid $primary;
  border-radius: 18px;
  padding: 16px;
}
.big-clock { color: $primary; font-size: 22px; font-weight: bold; margin-top: 2px; }
.full-date { color: $on_surface; font-size: 11.5px; margin-bottom: 6px; }
calendar.cal-widget { background-color: transparent; color: $on_surface; font-size: 11.5px; padding: 4px; }
calendar.cal-widget:selected { background-color: $primary; color: $on_primary; border-radius: 8px; font-weight: bold; }
calendar.cal-widget.header { background-color: transparent; color: $primary; font-weight: bold; }
calendar.cal-widget.button { background-color: transparent; color: $primary; }
calendar.cal-widget:indeterminate { color: $outline; }

/* --- Structured HUD Header --- */
.hud-header {
  margin-bottom: 0px;
}
.hud-giant-date {
  color: #ffffff;
  font-size: 34px;
  font-weight: 900;
  letter-spacing: -1.0px;
  text-shadow: 0 2px 10px rgba(0, 0, 0, 0.95);
}
.hud-meta-col {
  padding-top: 1px;
}
.hud-chip-row {
  margin-bottom: 0px;
}
.hud-chip {
  background-color: rgba($surface, 0.72);
  border: 1px solid rgba($primary, 0.35);
  border-radius: 6px;
  padding: 1.5px 7px;
  font-size: 9.5px;
  font-weight: 800;
  letter-spacing: 0.8px;
  color: $on_surface;
  text-shadow: 0 1px 4px rgba(0, 0, 0, 0.85);
}
.hud-chip-day {
  color: $primary;
  border-color: rgba($primary, 0.48);
  background-color: rgba($surface, 0.68);
}
.hud-chip-weather {
  color: $on_surface;
  border-color: rgba($on_surface, 0.22);
}
.hud-phase-badge {
  background-color: $primary;
  background-image: none;
  color: $on_primary;
  font-size: 9px;
  font-weight: 900;
  padding: 1.5px 8px;
  border-radius: 6px;
  letter-spacing: 1.0px;
}
.hud-moon-pill {
  background-color: rgba($surface, 0.55);
  border: 1px solid rgba($primary, 0.22);
  border-radius: 6px;
  padding: 1.5px 8px;
}
.hud-moon-line {
  color: rgba($on_surface, 0.92);
  font-size: 9.5px;
  font-weight: 800;
  letter-spacing: 0.7px;
  text-shadow: 0 1px 5px rgba(0, 0, 0, 0.9);
}
.hud-neon-slash {
  background-color: transparent;
  background-image: linear-gradient(to right, transparent 0%, transparent 12%, $primary 72%, $primary 100%);
  min-height: 2px;
  min-width: 310px;
  margin-top: 2px;
  margin-bottom: 4px;
}

/* --- Japan Goal Block (UNTOUCHED) --- */
.hud-goal-card {
  border-radius: 0px 11px 11px 0px;
  background-color: transparent;
  background-image: linear-gradient(to right,
    transparent 0%,
    transparent 10%,
    rgba($surface, 0.32) 48%,
    rgba($surface, 0.88) 100%);
  border: none;
  border-right: 4px solid $primary;
  padding: 7px 14px 7px 64px;
}
.hud-goal-jp {
  color: $primary;
  font-size: 12px;
  font-weight: 900;
  letter-spacing: 0.9px;
}
.hud-goal-en {
  color: $on_surface;
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 0.7px;
}

/* --- Staircase Widget --- */
.hud-player-title {
  min-width: 205px;
  color: #ffffff;
  font-size: 11.5px;
  font-weight: 900;
  letter-spacing: 1.8px;
  margin-bottom: 3px;
  text-shadow: 0 2px 8px rgba(0, 0, 0, 0.95);
}
button.hud-step {
  all: unset;
  border-radius: 11px 0px 0px 11px;
  background-color: transparent;
  background-image: linear-gradient(to right,
    rgba($surface, 0.78) 0%,
    rgba($surface, 0.44) 26%,
    rgba($surface, 0.14) 44%,
    rgba($surface, 0.0) 58%);
  color: #ffffff;
  border: none;
  border-left: 4px solid $primary;
  min-width: 205px;
  padding: 6px 14px 6px 13px;
  font-size: 12px;
  font-weight: 900;
  letter-spacing: 1.5px;
  text-shadow: 0 2px 6px rgba(0, 0, 0, 0.95);
  transition: all 0.22s cubic-bezier(0.22, 1, 0.36, 1);
}
button.hud-step.s1 { margin-left: 0px; }
button.hud-step.s2 { margin-left: 18px; }
button.hud-step.s3 { margin-left: 36px; }
button.hud-step.s4 { margin-left: 54px; }
button.hud-step:hover {
  background-color: transparent;
  background-image: linear-gradient(to right,
    $primary 0%,
    rgba($primary, 0.78) 44%,
    rgba($primary, 0.26) 72%,
    transparent 94%);
  color: $on_primary;
  border-left: 6px solid #ffffff;
  padding-left: 22px;
  text-shadow: none;
}
button.hud-step.s1:hover { margin-left: 14px; }
button.hud-step.s2:hover { margin-left: 32px; }
button.hud-step.s3:hover { margin-left: 50px; }
button.hud-step.s4:hover { margin-left: 68px; }

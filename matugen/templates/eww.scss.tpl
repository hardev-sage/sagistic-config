* { font-family: "Maple Mono NF", "JetBrainsMono Nerd Font", sans-serif; }
window, .hud-transparent { background-color: transparent; background-image: none; }

.cal-box {
  background-color: alpha({{ colors.surface.default.hex }}, 0.92);
  border: 2px solid {{ colors.primary.default.hex }};
  border-radius: 18px;
  padding: 16px;
}
.big-clock { color: {{ colors.primary.default.hex }}; font-size: 22px; font-weight: bold; margin-top: 2px; }
.full-date { color: {{ colors.on_surface.default.hex }}; font-size: 11.5px; margin-bottom: 6px; }
calendar.cal-widget { background-color: transparent; color: {{ colors.on_surface.default.hex }}; font-size: 11.5px; padding: 4px; }
calendar.cal-widget:selected { background-color: {{ colors.primary.default.hex }}; color: {{ colors.on_primary.default.hex }}; border-radius: 8px; font-weight: bold; }
calendar.cal-widget.header { background-color: transparent; color: {{ colors.primary.default.hex }}; font-weight: bold; }
calendar.cal-widget.button { background-color: transparent; color: {{ colors.primary.default.hex }}; }
calendar.cal-widget:indeterminate { color: {{ colors.outline.default.hex }}; }

.hud-giant-date { color: #ffffff; font-size: 52px; font-weight: 900; letter-spacing: -1.5px; text-shadow: 0 3px 14px rgba(0,0,0,0.95); }
.hud-accent-day { color: {{ colors.primary.default.hex }}; font-size: 13.5px; font-weight: 900; letter-spacing: 1.2px; text-shadow: 0 2px 8px rgba(0,0,0,0.95); }
.hud-phase-badge { background-color: {{ colors.primary.default.hex }}; background-image: none; color: {{ colors.on_primary.default.hex }}; font-size: 10px; font-weight: 900; padding: 2px 10px; border-radius: 2px; letter-spacing: 1.2px; }
.hud-moon-line { color: #ffffff; font-size: 11px; font-weight: 800; letter-spacing: 0.9px; text-shadow: 0 2px 8px rgba(0,0,0,0.95); }
.hud-neon-slash { background-color: transparent; background-image: linear-gradient(to right, transparent 0%, transparent 12%, {{ colors.primary.default.hex }} 72%, {{ colors.primary.default.hex }} 100%); min-height: 2px; min-width: 375px; margin-top: 3px; margin-bottom: 5px; }

.hud-goal-card {
  border-radius: 0px 11px 11px 0px; background-color: transparent;
  background-image: linear-gradient(to right, transparent 0%, transparent 10%,
    alpha({{ colors.surface.default.hex }}, 0.32) 48%,
    alpha({{ colors.surface.default.hex }}, 0.88) 100%);
  border: none; border-right: 4px solid {{ colors.primary.default.hex }};
  padding: 7px 14px 7px 64px;
}
.hud-goal-jp { color: {{ colors.primary.default.hex }}; font-size: 12px; font-weight: 900; letter-spacing: 0.9px; }
.hud-goal-en { color: {{ colors.on_surface.default.hex }}; font-size: 10px; font-weight: 800; letter-spacing: 0.7px; }
.hud-player-title { min-width: 205px; color: #ffffff; font-size: 11.5px; font-weight: 900; letter-spacing: 1.8px; margin-bottom: 3px; text-shadow: 0 2px 8px rgba(0,0,0,0.95); }

button.hud-step {
  all: unset; border-radius: 11px 0px 0px 11px; background-color: transparent;
  background-image: linear-gradient(to right,
    alpha({{ colors.surface.default.hex }}, 0.78) 0%,
    alpha({{ colors.surface.default.hex }}, 0.44) 26%,
    alpha({{ colors.surface.default.hex }}, 0.14) 44%,
    alpha({{ colors.surface.default.hex }}, 0.0) 58%);
  color: #ffffff; border: none; border-left: 4px solid {{ colors.primary.default.hex }};
  min-width: 205px; padding: 6px 14px 6px 13px;
  font-size: 12px; font-weight: 900; letter-spacing: 1.5px;
  text-shadow: 0 2px 6px rgba(0,0,0,0.95);
  transition: all 0.22s cubic-bezier(0.22, 1, 0.36, 1);
}
button.hud-step.s1 { margin-left: 0px; }
button.hud-step.s2 { margin-left: 18px; }
button.hud-step.s3 { margin-left: 36px; }
button.hud-step.s4 { margin-left: 54px; }
button.hud-step:hover {
  background-color: transparent;
  background-image: linear-gradient(to right,
    {{ colors.primary.default.hex }} 0%,
    alpha({{ colors.primary.default.hex }}, 0.78) 44%,
    alpha({{ colors.primary.default.hex }}, 0.26) 72%,
    transparent 94%);
  color: {{ colors.on_primary.default.hex }}; border-left: 6px solid #ffffff;
  padding-left: 22px; text-shadow: none;
}
button.hud-step.s1:hover { margin-left: 14px; }
button.hud-step.s2:hover { margin-left: 32px; }
button.hud-step.s3:hover { margin-left: 50px; }
button.hud-step.s4:hover { margin-left: 68px; }

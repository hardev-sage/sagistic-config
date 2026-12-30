$surface: {{ colors.surface.default.hex }};
$primary: {{ colors.primary.default.hex }};
$on_primary: {{ colors.on_primary.default.hex }};
$on_surface: {{ colors.on_surface.default.hex }};
$outline: {{ colors.outline.default.hex }};

* { font-family: "Maple Mono NF", "JetBrainsMono Nerd Font", sans-serif; }
window, .hud-transparent { background-color: transparent; background-image: none; }

/* ---------------- Calendar popup ---------------- */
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

/* ---------------- Corner HUD header ---------------- */
.hud-header {
  margin-bottom: 2px;
}
.hud-giant-date {
  color: #ffffff;
  font-size: 46px;
  font-weight: 900;
  letter-spacing: -1.4px;
  text-shadow: 0 3px 14px rgba(0, 0, 0, 0.95);
}
.hud-meta {
  padding-top: 2px;
}
.hud-meta-line {
  margin-bottom: 0px;
}
.hud-accent-day {
  color: $primary;
  font-size: 12.5px;
  font-weight: 900;
  letter-spacing: 1.1px;
  text-shadow: 0 2px 8px rgba(0, 0, 0, 0.95);
}
.hud-dot {
  color: rgba($on_surface, 0.6);
  font-size: 12px;
  font-weight: 800;
}
.hud-weather {
  color: $on_surface;
  font-size: 12.5px;
  font-weight: 800;
  letter-spacing: 0.8px;
  text-shadow: 0 2px 8px rgba(0, 0, 0, 0.95);
}
.hud-phase-badge {
  background-color: $primary;
  background-image: none;
  color: $on_primary;
  font-size: 9.5px;
  font-weight: 900;
  padding: 2px 9px;
  border-radius: 4px;
  letter-spacing: 1.1px;
}
.hud-moon-line {
  color: rgba($on_surface, 0.88);
  font-size: 10.5px;
  font-weight: 800;
  letter-spacing: 0.8px;
  text-shadow: 0 1px 5px rgba(0, 0, 0, 0.9);
}
.hud-neon-slash {
  background-color: transparent;
  background-image: linear-gradient(to right, transparent 0%, transparent 12%, $primary 72%, $primary 100%);
  min-height: 2px;
  min-width: 420px;
  margin-top: 4px;
  margin-bottom: 6px;
}

/* ---------------- Japan goal block (untouched) ---------------- */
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

/* ---------------- Staircase widget ---------------- */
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

/* --- Japan Day Counter (Translucent Calendar Card via inline SVG background) --- */
.jp-card {
  background-color: transparent;
  padding: 0px;
}
.jp-content {
  padding: 15px 12px 20px 12px;
}
.jp-header {
  min-height: 42px;
  padding-top: 1px;
}
.jp-title {
  color: $surface;
  font-size: 11px;
  font-weight: 900;
  letter-spacing: 1.1px;
}
.jp-subtitle {
  color: $surface;
  font-size: 9.5px;
  font-weight: 800;
  letter-spacing: 0.8px;
  opacity: 0.85;
}
.jp-center {
  min-height: 82px;
}
.jp-days {
  color: #ffffff;
  font-size: 46px;
  font-weight: 900;
  letter-spacing: -1.5px;
  text-shadow: 0 2px 12px rgba(0, 0, 0, 0.95);
}
.jp-days-label {
  color: $primary;
  font-size: 9.5px;
  font-weight: 900;
  letter-spacing: 1.4px;
  text-shadow: 0 1px 4px rgba(0, 0, 0, 0.95);
}
.jp-footer {
  padding-bottom: 2px;
}
.jp-footer-txt {
  background-color: rgba($surface, 0.78);
  border: 1px solid rgba($primary, 0.55);
  border-radius: 6px;
  padding: 2px 10px;
  color: $primary;
  font-size: 9px;
  font-weight: 900;
  letter-spacing: 1.2px;
}




/* --- Anki Review Heatmap (463-day GitHub-style card) --- */
.anki-card {
  background-color: transparent;
  padding: 0px;
  margin: 0px;
}

/* --- Mobile Controls Folder Popup --- */
.folder-backdrop {
  background-color: rgba(0, 0, 0, 0.20);
  border: none;
  border-radius: 0px;
  padding: 0px;
  margin: 0px;
}
.folder-box {
  background-color: rgba($surface, 0.94);
  border: 1.5px solid rgba($primary, 0.65);
  border-radius: 22px;
  padding: 10px 12px 12px 12px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.60);
}
.folder-header {
  min-height: 20px;
  padding-bottom: 2px;
}
.folder-title {
  color: $primary;
  font-size: 10px;
  font-weight: 900;
  letter-spacing: 1.4px;
}
.folder-close {
  background-color: rgba($primary, 0.14);
  border: 1px solid rgba($primary, 0.40);
  border-radius: 999px;
  color: $on_surface;
  font-size: 10px;
  font-weight: 900;
  padding: 1px 7px;
  min-height: 0;
}
.folder-close:hover {
  background-color: rgba($primary, 0.35);
  color: $on_primary;
}
.folder-grid {
  padding-top: 2px;
}
.folder-tile {
  background-color: rgba($primary, 0.10);
  border: 1px solid rgba($primary, 0.28);
  border-radius: 16px;
  padding: 8px 10px;
  min-width: 76px;
  transition: all 0.18s ease;
}
.folder-tile:hover {
  background-color: rgba($primary, 0.26);
  border-color: $primary;
}
.tile-icon {
  color: $primary;
  font-size: 22px;
  font-weight: 900;
}
.tile-label {
  color: $on_surface;
  font-size: 10px;
  font-weight: 900;
  letter-spacing: 0.6px;
}
.tile-sub {
  color: rgba($on_surface, 0.78);
  font-size: 9px;
  font-weight: 800;
}

/* --- Background Apps / Tray Row inside Folder --- */
.apps-header {
  color: rgba($on_surface, 0.72);
  font-size: 8.5px;
  font-weight: 900;
  letter-spacing: 1.2px;
  margin-top: 2px;
  padding-left: 4px;
}
.apps-header.empty {
  font-size: 0px;
  min-height: 0px;
  margin: 0px;
  padding: 0px;
}
.folder-apps-row {
  min-height: 30px;
  padding: 2px 4px 0px 4px;
}
.folder-apps-row.empty {
  min-height: 0px;
  padding: 0px;
  margin: 0px;
}
.tray-slot {
  background-color: rgba($primary, 0.10);
  border: 1px solid rgba($primary, 0.28);
  border-radius: 10px;
  padding: 4px;
  margin: 0px;
  min-width: 24px;
  min-height: 24px;
}
.tray-slot:hover {
  background-color: rgba($primary, 0.28);
  border-color: $primary;
}
.tray-slot.empty {
  background-color: transparent;
  border: none;
  padding: 0px;
  margin: 0px;
  min-width: 0px;
  min-height: 0px;
}
.tray-icon {
  background-color: transparent;
  min-width: 0px;
  min-height: 0px;
}


/* Lightweight interactive hover transitions (GTK3 CSS, no daemon) */
.folder-tile,
.folder-close,
.tray-slot,
button.hud-step {
    transition: background-color 0.20s cubic-bezier(0.22, 1, 0.36, 1),
                border-color 0.20s cubic-bezier(0.22, 1, 0.36, 1),
                color 0.20s cubic-bezier(0.22, 1, 0.36, 1),
                padding 0.22s cubic-bezier(0.22, 1, 0.36, 1),
                margin 0.22s cubic-bezier(0.22, 1, 0.36, 1);
}

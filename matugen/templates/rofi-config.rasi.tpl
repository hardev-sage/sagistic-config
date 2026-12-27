configuration {
  modi: "drun";
  show-icons: true;
  display-drun: "Apps";
  drun-display-format: "{name}";
  font: "VictorMono NF 10";
}

* {
  background-color: {{ colors.background.default.hex }};
  text-color: {{ colors.on_background.default.hex }};
}

window {
  width: 520px;
  border: 2px;
  border-color: {{ colors.outline.default.hex }};
  border-radius: 12px;
  background-color: {{ colors.surface.default.hex }};
  padding: 8px;
}

inputbar {
  background-color: {{ colors.surface.default.hex }};
  text-color: {{ colors.on_surface.default.hex }};
  border-radius: 8px;
  padding: 6px;
}

element selected {
  background-color: {{ colors.primary.default.hex }};
  text-color: {{ colors.on_primary.default.hex }};
}

element-text {
  text-color: inherit;
}

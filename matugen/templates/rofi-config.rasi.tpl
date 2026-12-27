configuration {
  modi: "drun";
  show-icons: true;
  display-drun: "Apps";
  drun-display-format: "{name}";
  font: "VictorMono NF 10";
}

* {
  background-color: {{ colors.surface.default.hex }};
  text-color: {{ colors.on_surface.default.hex }};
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

listview {
  lines: 8;
  columns: 1;
  spacing: 4px;
}

element {
  padding: 6px;
  border-radius: 8px;
  background-color: transparent;
  text-color: {{ colors.on_surface.default.hex }};
}

element selected {
  background-color: {{ colors.primary.default.hex }};
  text-color: {{ colors.surface.default.hex }};
}

element-text {
  text-color: inherit;
}

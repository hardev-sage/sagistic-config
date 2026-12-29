* {
    font-family: "Maple Mono NF", monospace;
    font-size: 16px;
    font-weight: 800;
    color: {{ colors.on_surface.default.hex }};
}
window {
    background-color: rgba(0, 0, 0, 0.65);
}
button {
    background-color: {{ colors.surface.default.hex }};
    border: 2px solid {{ colors.primary.default.hex }};
    border-radius: 0px 16px 0px 16px;
    margin: 12px;
    padding: 16px;
    background-repeat: no-repeat;
    background-position: center;
    background-size: 42px;
    transition: all 0.2s ease-in-out;
}
button:focus, button:active, button:hover {
    background-color: {{ colors.primary.default.hex }};
    color: {{ colors.on_primary.default.hex }};
    border: 2px solid {{ colors.on_primary.default.hex }};
}

#!/bin/bash
pw-play /usr/share/sounds/freedesktop/stereo/button-pressed.oga >/dev/null 2>&1 &
launch_app() {
  for cmd in "$@"; do
    if command -v "$cmd" >/dev/null 2>&1; then
      setsid "$cmd" >/dev/null 2>&1 &
      return 0
    fi
  done
  return 1
}
case "$1" in
  kitty)  launch_app kitty ;;
  zed)
    launch_app zeditor zed || (gtk-launch dev.zed.Zed >/dev/null 2>&1 &)
    ;;
  music)
    launch_app simpmusic SimpMusic || (gtk-launch simpmusic >/dev/null 2>&1 &)
    ;;
  signal)
    launch_app signal-desktop || (gtk-launch signal-desktop >/dev/null 2>&1 &)
    ;;
esac

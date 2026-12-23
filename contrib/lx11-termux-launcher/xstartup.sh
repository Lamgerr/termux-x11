#!/data/data/com.termux/files/usr/bin/bash
# xstartup wrapper for termux-x11: wait for the X display, then for the
# LX11 surface resize to settle, before exec'ing Hyprland.
# The server root starts at 1280x1024; the LX11 app resizes it to the
# surface size shortly after connecting (am start happens ~2s after
# server launch in hypstart-lx11). Hyprland's X11 backend sizes its
# window once at init, so starting too early leaves a clipped window.
D="${DISPLAY:-:1}"
for _i in $(seq 1 30); do
  DISPLAY="$D" xdpyinfo >/dev/null 2>&1 && break
  sleep 1
done
# Cover the am-start + surface-resize window, then confirm stability.
sleep 8
prev=""
for _i in $(seq 1 15); do
  cur="$(DISPLAY="$D" xdpyinfo 2>/dev/null | awk '/dimensions:/{print $2}')"
  if [ -n "$cur" ] && [ "$cur" = "$prev" ]; then
    break
  fi
  prev="$cur"
  sleep 1
done
# Hide the X server's own cursor over Hyprland's window (XFixes):
# Hyprland draws its cursor in software, LX11 would draw a second one.
# The watcher polls and re-hides, so launch it before exec'ing Hyprland.
if [ -x "$PREFIX/bin/hide-x-cursor.py" ]; then
  DISPLAY="$D" nohup "$PREFIX/bin/hide-x-cursor.py" > "$PREFIX/tmp/hide-x-cursor.log" 2>&1 &
fi
exec start-hyprland > "$PREFIX/tmp/hyprland.log" 2>&1

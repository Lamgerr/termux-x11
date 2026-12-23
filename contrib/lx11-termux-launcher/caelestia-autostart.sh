#!/data/data/com.termux/files/usr/bin/bash
# Caelestia autostart supervisor (started from Hyprland hl.exec_cmd).
# Waits for the compositor's graphics stack to settle (launching
# quickshell too early fails its EGL/graphics-pipeline init), then
# keeps quickshell alive, relaunching it if it crashes.
# Stop it with: pkill -f caelestia-autostart
export CAELESTIA_LIB_DIR="${CAELESTIA_LIB_DIR:-$PREFIX/lib/caelestia}"
# QS_DROP_EXPENSIVE_FONTS=1 (Caelestia shell.qml default) drops the variable
# Material Symbols font from Qt's font database -> icons render as literal
# text names. Force it off (DefaultEnv pragma only applies when unset).
export QS_DROP_EXPENSIVE_FONTS=0
# Icon themes: the Hyprland session does not inherit Termux's XDG_DATA_DIRS,
# so system themes in $PREFIX/share/icons (Adwaita, breeze, ...) are
# invisible to quickshell and theme icons (app grid, tray, launcher apps)
# render blank. Prepend $PREFIX/share explicitly.
export XDG_DATA_DIRS="$PREFIX/share${XDG_DATA_DIRS:+:$XDG_DATA_DIRS}"
# Icon theme name: without the gtk3 platformtheme, Qt's QIcon theme stays
# "hicolor" and icons that only exist in the user's GTK theme
# (Pebble-Red: discord, system-file-manager, view-app-grid-symbolic, ...)
# fail to load ("Could not load icon ...?fallback=image-missing").
# gtk3 makes Qt read gtk-icon-theme-name from ~/.config/gtk-3.0/settings.ini.
export QT_QPA_PLATFORMTHEME=gtk3
# NOTE: QSG_RENDER_LOOP=basic and QSG_NO_DISTANCEFIELD=1 were tried for
# lag and REVERTED: measured idle CPU regressed sharply with them
# (quickshell GUI thread spinning on continuous repaints, ~40-80% CPU
# vs ~6% with the default threaded loop). Keep Qt defaults here.
sleep 20
LOG="$HOME/.cache/quickshell/caelestia-autostart.log"
mkdir -p "$(dirname "$LOG")"
while true; do
  echo "[$(date '+%F %T')] launching caelestia" >> "$LOG"
  quickshell -c caelestia >> "$LOG" 2>&1
  echo "[$(date '+%F %T')] quickshell exited rc=$?; relaunching in 10s" >> "$LOG"
  sleep 10
done

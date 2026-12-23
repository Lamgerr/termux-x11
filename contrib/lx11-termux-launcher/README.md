# LX11 / Termux:X11 launcher & startup scripts (contrib)

This directory contains community-contributed helper scripts and configs for
running **Hyprland + Caelestia shell** on top of the Termux:X11 / LX11 X
server (`com.termux.x11`). They are **not** part of the core X server and do
not modify `lorie/` or any native Android/C++ code. They live entirely in
userspace shell/Python/Lua and are launched from a Termux session.

## Files

| File | Purpose |
|------|---------|
| `hypstart-lx11` | Launcher: starts termux-x11 on `:1`, waits for the LX11 surface resize to settle, then execs Hyprland. Stops any XFCE session on the same display first. |
| `xstartup.sh` | termux-x11 xstartup wrapper: waits for X display + surface-size stability before starting Hyprland; launches the X cursor watcher. |
| `hide-x-cursor.py` | XFixes watcher that hides the LX11 X-server cursor over Hyprland's window so only Hyprland's software (Bibata) cursor is visible — fixes the double/ghost cursor. |
| `hyprland.lua` | Starter Hyprland Lua config: blur off, cursor env vars (`XCURSOR_THEME=Bibata-Modern-Ice`), `QT_QPA_PLATFORM=wayland`, `XDG_DATA_DIRS`, `QT_QPA_PLATFORMTHEME=gtk3`, compositor animations off, Caelestia autostart hook. |
| `caelestia-autostart.sh` | Caelestia autostart supervisor: waits for the compositor's graphics stack to settle, then keeps `quickshell -c caelestia` alive (relaunch-on-crash). Exports `QS_DROP_EXPENSIVE_FONTS=0`, `XDG_DATA_DIRS`, `QT_QPA_PLATFORMTHEME=gtk3`. |
| `shell.json.example` | Example Caelestia appearance config: Material Symbols Rounded icon font, scale 0.85, animation durations scale 0.35. |

## Requirements

- Termux (GitHub/F-Droid) on Android 10+, aarch64
- Termux:X11 nightly **or** LX11 app installed and opened once
- hyprland-termux (native Hyprland port .deb) + Caelestia shell built from source

## Usage

```bash
hypstart-lx11           # launch Hyprland on LX11 :1
tx11start               # return to the normal XFCE desktop
```

## Authorship & verification statement

- **AI-crafted**: These scripts/configs were drafted by an AI coding assistant
  (OpenCode, Auto Free model) working through iterative debugging sessions on
  a real Android device running Termux:X11 / LX11.
- **Supervised & checked by the admin**: A human operator/admin reviewed every
  file, directed each fix (double cursor, icon rendering, lag, geometry,
  restart stability), approved all edits, and drove the test/verify loop.
- **Tested by testers with success**: The changes were validated over multiple
  cold-restart sessions on the target device:
  - single cursor confirmed (no double/ghost cursor),
  - Caelestia shell autostarts and survives Hyprland restarts,
  - Material Symbols Rounded icons render as glyphs (not text),
  - geometry settles to the LX11 surface size (1568×720 landscape),
  - idle CPU measured with `/proc` sampling before/after each tuning change,
  - icon-load warnings reduced to zero new failures after the `gtk3`
    platformtheme + `XDG_DATA_DIRS` fix.

These contributions are provided as-is for the Termux:X11 / LX11 community.
Core X server (`lorie/`) behavior is unchanged.

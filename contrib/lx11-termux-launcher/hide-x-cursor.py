#!/data/data/com.termux/files/usr/bin/python3
# Hide the LX11 X server's own cursor over Hyprland's window.
#
# Hyprland's X11 backend composites its Wayland cursor in software into
# its window, while the LX11 app independently draws the X pointer on
# top of the same surface. With both visible you get a double/ghost
# cursor whenever theme, size, hotspot or geometry differ at all.
# XFixesHideCursor suppresses the X-server cursor over a window, so
# only Hyprland's (Bibata) cursor remains. Hyprland may re-show the
# X cursor as the pointer moves, so re-apply continuously.
import ctypes
import os
import sys
import time

DISPLAY = os.environ.get("DISPLAY", ":1").encode()

x11 = ctypes.CDLL("libX11.so.6")
try:
    xf = ctypes.CDLL("libXfixes.so")
except OSError:
    xf = None

x11.XOpenDisplay.restype = ctypes.c_void_p
x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
x11.XDefaultRootWindow.restype = ctypes.c_ulong
x11.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
x11.XQueryTree.argtypes = [
    ctypes.c_void_p, ctypes.c_ulong,
    ctypes.POINTER(ctypes.c_ulong), ctypes.POINTER(ctypes.c_ulong),
    ctypes.POINTER(ctypes.POINTER(ctypes.c_ulong)), ctypes.POINTER(ctypes.c_uint),
]
x11.XGetGeometry.argtypes = [
    ctypes.c_void_p, ctypes.c_ulong, ctypes.POINTER(ctypes.c_ulong),
    ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int),
    ctypes.POINTER(ctypes.c_uint), ctypes.POINTER(ctypes.c_uint),
    ctypes.POINTER(ctypes.c_uint), ctypes.POINTER(ctypes.c_uint),
]
x11.XFlush.argtypes = [ctypes.c_void_p]
x11.XFree.argtypes = [ctypes.c_void_p]
if xf is not None:
    xf.XFixesHideCursor.argtypes = [ctypes.c_void_p, ctypes.c_ulong]


def connect():
    dpy = x11.XOpenDisplay(DISPLAY)
    return dpy or None


def hide_once(dpy):
    root = x11.XDefaultRootWindow(dpy)
    rret = ctypes.c_ulong()
    pret = ctypes.c_ulong()
    children = ctypes.POINTER(ctypes.c_ulong)()
    n = ctypes.c_uint(0)
    if not x11.XQueryTree(dpy, root, ctypes.byref(rret), ctypes.byref(pret),
                          ctypes.byref(children), ctypes.byref(n)):
        return
    best = None
    best_area = 0
    for i in range(n.value):
        w = children[i]
        wr = ctypes.c_ulong()
        x = ctypes.c_int(); y = ctypes.c_int()
        ww = ctypes.c_uint(); hh = ctypes.c_uint()
        bd = ctypes.c_uint(); dep = ctypes.c_uint()
        x11.XGetGeometry(dpy, w, ctypes.byref(wr), ctypes.byref(x),
                         ctypes.byref(y), ctypes.byref(ww), ctypes.byref(hh),
                         ctypes.byref(bd), ctypes.byref(dep))
        area = ww.value * hh.value
        if area > best_area:
            best_area = area
            best = w
    if children:
        x11.XFree(ctypes.cast(children, ctypes.c_void_p))
    if xf is not None:
        if best:
            xf.XFixesHideCursor(dpy, best)
        xf.XFixesHideCursor(dpy, root)
    x11.XFlush(dpy)
    return best


def main():
    if xf is None:
        print("libXfixes not found; cannot hide X cursor", file=sys.stderr, flush=True)
        return 1
    announced = False
    while True:
        dpy = connect()
        if not dpy:
            time.sleep(1)
            continue
        try:
            while True:
                w = hide_once(dpy)
                if w and not announced:
                    print(f"hiding X cursor on Hyprland window {hex(w)}", flush=True)
                    announced = True
                time.sleep(0.2)
        except Exception as e:  # display went away (session restart)
            print(f"connection lost ({e}); reconnecting", flush=True)
            try:
                x11.XCloseDisplay(ctypes.c_void_p(dpy))
            except Exception:
                pass
            announced = False
            time.sleep(1)


if __name__ == "__main__":
    sys.exit(main())

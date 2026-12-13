"""Capture the demo on Windows with no third-party libraries.

The demo is far taller than a CI desktop (about 4266px vs 768px), and Windows
clamps a window to the screen, so the canvas is captured in screen-sized chunks
by scrolling it, then the chunks are stitched into one PNG.

Pixels come from GDI (BitBlt of the client area); the PNG is written with zlib
and struct, so nothing outside the standard library is needed.

    python tools/winshot.py screenshots
"""
import ctypes
import ctypes.wintypes as wt
import os
import struct
import sys
import time
import zlib

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# the GDI path only exists on Windows; X11 uses grab_x11 below
if os.name == "nt":
    user32 = ctypes.windll.user32
    gdi32 = ctypes.windll.gdi32
else:
    user32 = gdi32 = None
SRCCOPY = 0x00CC0020
CHUNK = 600


def _png(path, w, h, rgb):
    """Minimal RGB888 PNG writer (no Pillow)."""
    if len(rgb) != w * h * 3:
        raise ValueError("pixel buffer is %d bytes, expected %d" % (len(rgb), w * h * 3))
    rows = []
    for y in range(h):
        chunk = rgb[y * w * 3:(y + 1) * w * 3]
        if len(chunk) != w * 3:
            raise ValueError("row %d short" % y)
        rows.append(b"\x00" + chunk)
    raw = b"".join(rows)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)))
        f.write(chunk(b"IDAT", zlib.compress(raw, 6)))
        f.write(chunk(b"IEND", b""))


class BMIH(ctypes.Structure):
    _fields_ = [("biSize", wt.DWORD), ("biWidth", wt.LONG),
                ("biHeight", wt.LONG), ("biPlanes", wt.WORD),
                ("biBitCount", wt.WORD), ("biCompression", wt.DWORD),
                ("biSizeImage", wt.DWORD), ("biXPelsPerMeter", wt.LONG),
                ("biYPelsPerMeter", wt.LONG), ("biClrUsed", wt.DWORD),
                ("biClrImportant", wt.DWORD)]


def client_grab(hwnd):
    """Return (w, h, rgb_bytes) for the window client area, or None (Windows)."""
    if user32 is None:
        return None
    rect = wt.RECT()
    if not user32.GetClientRect(hwnd, ctypes.byref(rect)):
        return None
    w, h = rect.right - rect.left, rect.bottom - rect.top
    if w <= 0 or h <= 0:
        return None
    pt = wt.POINT(0, 0)
    user32.ClientToScreen(hwnd, ctypes.byref(pt))

    screen = user32.GetDC(0)
    mem = gdi32.CreateCompatibleDC(screen)
    bmp = gdi32.CreateCompatibleBitmap(screen, w, h)
    gdi32.SelectObject(mem, bmp)
    ok = gdi32.BitBlt(mem, 0, 0, w, h, screen, pt.x, pt.y, SRCCOPY)
    if not ok:
        gdi32.DeleteObject(bmp)
        gdi32.DeleteDC(mem)
        user32.ReleaseDC(0, screen)
        return None

    bi = BMIH()
    bi.biSize = ctypes.sizeof(BMIH)
    bi.biWidth = w
    bi.biHeight = -h
    bi.biPlanes = 1
    bi.biBitCount = 32
    bi.biCompression = 0
    buf = ctypes.create_string_buffer(w * h * 4)
    gdi32.GetDIBits(mem, bmp, 0, h, buf, ctypes.byref(bi), 0)

    gdi32.DeleteObject(bmp)
    gdi32.DeleteDC(mem)
    user32.ReleaseDC(0, screen)

    src = buf.raw
    rgb = bytearray(w * h * 3)
    for i in range(w * h):
        j = i * 4
        k = i * 3
        rgb[k] = src[j + 2]
        rgb[k + 1] = src[j + 1]
        rgb[k + 2] = src[j]
    return w, h, bytes(rgb)


def capture(root, canvas, width, height, path, grabber):
    """Stitch the full canvas out of screen-sized tiles.

    The demo is bigger than a CI desktop in both directions (1640x8532 at 2x vs
    1024x768), and Windows clamps a window to the screen. The window is therefore
    sized to the screen and treated as a viewport: for each tile the placed
    children and the canvas items are shifted, the client area is grabbed, and the
    pixels are copied into the output buffer at the tile origin.
    """
    sw = root.winfo_screenwidth()
    sh = root.winfo_screenheight()
    win_w = max(320, min(width, sw - 16))
    win_h = max(240, min(CHUNK, sh - 120))
    # shrink the canvas first, then the window: otherwise pack keeps the window at
    # the canvas request size and the extra area is grabbed as desktop background
    canvas.configure(width=win_w, height=win_h)
    root.update_idletasks()
    root.geometry("%dx%d+0+0" % (win_w, win_h))
    root.update_idletasks()
    root.update()
    print("  window is %dx%d" % (root.winfo_width(), root.winfo_height()))

    kids = []
    for child in canvas.place_slaves():
        info = child.place_info()
        kids.append((child, int(float(info.get("x", 0))), int(float(info.get("y", 0)))))
    print("  tiles: %dx%d of %dx%d (window %dx%d)" % (
        (width + win_w - 1) // win_w, (height + win_h - 1) // win_h,
        width, height, win_w, win_h))

    hwnd = root.winfo_id()
    big = bytearray(width * height * 3)
    cur_x = cur_y = 0
    for y0 in range(0, height, win_h):
        for x0 in range(0, width, win_w):
            canvas.move("all", cur_x - x0, cur_y - y0)
            for child, ox, oy in kids:
                child.place_configure(x=ox - x0, y=oy - y0)
            cur_x, cur_y = x0, y0
            for _ in range(2):
                root.update()
                time.sleep(0.03)
            if grabber == 'x11':
                shot = grab_x11(root, win_w, win_h)
            else:
                shot = client_grab(hwnd)
            if shot is None:
                print("  grab failed at %d,%d" % (x0, y0))
                return False
            gw, gh, rgb = shot
            sig = sum(rgb[::2009]) % 100000
            print("  tile %d,%d -> %dx%d sig=%d" % (x0, y0, gw, gh, sig))
            rows = min(gh, height - y0, win_h)
            cols = min(gw, width - x0, win_w)
            span = cols * 3
            for r in range(rows):
                src = r * gw * 3
                dst = ((y0 + r) * width + x0) * 3
                big[dst:dst + span] = rgb[src:src + span]
    if len(big) != width * height * 3:
        print("  buffer size mismatch")
        return False
    _png(path, width, height, bytes(big))
    return True


def grab_x11(root, w, h, path="/tmp/_mdtk_grab.rgb"):
    """Grab the window area on X11: ImageMagick writes raw RGB, no header."""
    import subprocess
    root.update_idletasks()
    root.update()
    subprocess.run(["import", "-window", "root", "-crop", "%dx%d+0+0" % (w, h),
                    "+repage", "/tmp/_mdtk_grab.png"], check=True)
    subprocess.run(["convert", "/tmp/_mdtk_grab.png", "-depth", "8", "rgb:" + path],
                   check=True)
    with open(path, "rb") as f:
        data = f.read()
    if len(data) != w * h * 3:
        return None
    return w, h, data


def main():
    import tkinter as tk

    import mdtkinter as mdtk
    import mdtkinter.demo as demo

    scale = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
    mdtk.set_scale(scale)
    out = sys.argv[1] if len(sys.argv) > 1 else "screenshots"
    os.makedirs(out, exist_ok=True)
    for mode in ("light", "dark", "black"):
        root = tk.Tk()
        root.title("mdtkinter - " + mode)
        th = demo.build(root, mode, scale)
        canvas = th.container
        width = int(canvas.cget("width"))
        height = int(canvas.cget("height"))
        path = os.path.join(out, "demo_%s.png" % mode)
        grabber = os.environ.get("MDTK_GRAB") or ("gdi" if os.name == "nt" else "x11")
        ok = capture(root, canvas, width, height, path, grabber)
        print(("saved %s (%dx%d)" % (path, width, height)) if ok else "capture failed: " + mode)
        root.destroy()


if __name__ == "__main__":
    main()
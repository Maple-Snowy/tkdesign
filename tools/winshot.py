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

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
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
    """Return (w, h, rgb_bytes) for the window client area, or None."""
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


def capture(root, canvas, width, height, path):
    """Stitch the tall canvas out of screen-sized bands.

    Child widgets are placed with place(), so they do not follow yview; each
    band therefore shifts the placed children and the canvas items directly.
    """
    root.geometry("%dx%d+0+0" % (width, CHUNK))
    canvas.configure(height=CHUNK)
    root.update_idletasks()
    root.update()
    kids = []
    for w in canvas.place_slaves():
        info = w.place_info()
        kids.append((w, int(float(info.get("y", 0)))))
    hwnd = root.winfo_id()
    big = bytearray(width * height * 3)
    prev = 0
    y = 0
    while y < height:
        if y != prev:
            canvas.move("all", 0, prev - y)
            for widget, oy in kids:
                widget.place_configure(y=oy - y)
            prev = y
            for _ in range(2):
                root.update()
                time.sleep(0.02)
        root.update()
        shot = client_grab(hwnd)
        if shot is None:
            print("  grab failed at y=%d" % y)
            return False
        gw, gh, rgb = shot
        rows = min(gh, height - y, CHUNK)
        # copy row by row: a band can be narrower than the canvas (window borders,
        # DPI rounding), and a raw slice assign would silently resize the buffer
        span = min(gw, width) * 3
        for r in range(rows):
            src = r * gw * 3
            dst = (y + r) * width * 3
            big[dst:dst + span] = rgb[src:src + span]
        y += rows
    if len(big) != width * height * 3:
        print("  buffer size mismatch")
        return False
    _png(path, width, height, bytes(big))
    return True


def main():
    import tkinter as tk

    import mdtkinter as mdtk
    import mdtkinter.demo as demo

    scale = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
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
        ok = capture(root, canvas, width, height, path)
        print(("saved %s (%dx%d)" % (path, width, height)) if ok else "capture failed: " + mode)
        root.destroy()


if __name__ == "__main__":
    main()
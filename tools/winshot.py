"""Capture the demo on Windows with no third-party libraries.

Uses ctypes + GDI (PrintWindow) to read the window pixels and a small zlib-based
PNG encoder to write them out. PrintWindow renders the window itself, so the
capture works even when the window is taller than the desktop resolution.

    python tools/winshot.py screenshots
"""
import ctypes
import ctypes.wintypes as wt
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32


def _png(path, w, h, rgb):
    """Minimal RGB888 PNG writer (no PIL)."""
    raw = b"".join(b"\x00" + rgb[y * w * 3:(y + 1) * w * 3] for y in range(h))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)))
        f.write(chunk(b"IDAT", zlib.compress(raw, 6)))
        f.write(chunk(b"IEND", b""))


def grab(hwnd):
    """Return (w, h, rgb_bytes) for the window handle, or None."""
    rect = wt.RECT()
    if not user32.GetWindowRect(hwnd, ctypes.byref(rect)):
        return None
    w = rect.right - rect.left
    h = rect.bottom - rect.top
    if w <= 0 or h <= 0:
        return None

    hdc = user32.GetWindowDC(hwnd)
    mem = gdi32.CreateCompatibleDC(hdc)
    bmp = gdi32.CreateCompatibleBitmap(hdc, w, h)
    gdi32.SelectObject(mem, bmp)

    # PW_RENDERFULLCONTENT renders DWM-composited content too
    ok = user32.PrintWindow(hwnd, mem, 2)
    if not ok:
        gdi32.BitBlt(mem, 0, 0, w, h, hdc, 0, 0, 0x00CC0020)

    class BMIH(ctypes.Structure):
        _fields_ = [("biSize", wt.DWORD), ("biWidth", wt.LONG),
                    ("biHeight", wt.LONG), ("biPlanes", wt.WORD),
                    ("biBitCount", wt.WORD), ("biCompression", wt.DWORD),
                    ("biSizeImage", wt.DWORD), ("biXPelsPerMeter", wt.LONG),
                    ("biYPelsPerMeter", wt.LONG), ("biClrUsed", wt.DWORD),
                    ("biClrImportant", wt.DWORD)]

    bi = BMIH()
    bi.biSize = ctypes.sizeof(BMIH)
    bi.biWidth = w
    bi.biHeight = -h          # top-down
    bi.biPlanes = 1
    bi.biBitCount = 32
    bi.biCompression = 0      # BI_RGB
    buf = ctypes.create_string_buffer(w * h * 4)
    gdi32.GetDIBits(mem, bmp, 0, h, buf, ctypes.byref(bi), 0)

    gdi32.DeleteObject(bmp)
    gdi32.DeleteDC(mem)
    user32.ReleaseDC(hwnd, hdc)

    src = buf.raw
    rgb = bytearray(w * h * 3)
    for i in range(w * h):
        b, g, r = src[i * 4], src[i * 4 + 1], src[i * 4 + 2]
        rgb[i * 3] = r
        rgb[i * 3 + 1] = g
        rgb[i * 3 + 2] = b
    return w, h, bytes(rgb)


def is_blank(rgb):
    return len(set(rgb[::997])) <= 2


def main():
    import tkinter as tk
    import mdtkinter.demo as demo

    out = sys.argv[1] if len(sys.argv) > 1 else "screenshots"
    os.makedirs(out, exist_ok=True)
    for mode in ("light", "dark", "black"):
        root = tk.Tk()
        root.title("mdtkinter - " + mode)
        root.geometry("+0+0")
        th = demo.build(root, mode)
        root.update_idletasks()
        root.update()
        root.after(120, lambda: None)
        root.update()
        time_ms = 0
        while time_ms < 400:
            root.update()
            time_ms += 40
            root.after(40)
        hwnd = root.winfo_id()
        parent = user32.GetParent(hwnd)
        shot = grab(parent or hwnd)
        if shot is None or is_blank(shot[2]):
            shot = grab(hwnd)
        if shot is None or is_blank(shot[2]):
            print("capture failed for", mode)
            root.destroy()
            continue
        w, h, rgb = shot
        path = os.path.join(out, "demo_%s.png" % mode)
        _png(path, w, h, rgb)
        print("saved %s (%dx%d)" % (path, w, h))
        root.destroy()


if __name__ == "__main__":
    main()

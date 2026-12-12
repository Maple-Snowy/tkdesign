"""Vector (current) vs SDF anti-aliased raster: side-by-side, then 4x magnified.

Tk's canvas has no anti-aliasing on X11, so arcs/ovals are hard-stepped. The
alternative is to bake the shape with a signed distance field into a PhotoImage,
which gives true coverage-based edges.
"""
import math
import subprocess
import sys
import time
import tkinter as tk

BG = "#FEF7FF"
FILL = "#6750A4"
LINE = "#79747E"
ON = "#FFFFFF"


def _sd_round_rect(x, y, w, h, r):
    qx = abs(x - w / 2) - (w / 2 - r)
    qy = abs(y - h / 2) - (h / 2 - r)
    ax = qx if qx > 0 else 0.0
    ay = qy if qy > 0 else 0.0
    m = qx if qx > qy else qy
    return math.sqrt(ax * ax + ay * ay) + (m if m < 0 else 0.0) - r


def _hex(rgb):
    return "#%02x%02x%02x" % rgb


def _rgb(s):
    return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))


def _mix(fg, bg, a):
    return _hex(tuple(int(bg[i] + (fg[i] - bg[i]) * a) for i in range(3)))


def raster(w, h, r, fill=None, outline=None, ow=1.0, bg=BG):
    """Anti-aliased rounded rect (or circle when r = w/2) via SDF coverage."""
    W, H = int(w), int(h)
    fgc = _rgb(fill) if fill else None
    olc = _rgb(outline) if outline else None
    bgc = _rgb(bg)
    img = tk.PhotoImage(width=W, height=H)
    for y in range(H):
        row = []
        for x in range(W):
            d = _sd_round_rect(x + 0.5, y + 0.5, W, H, r)
            a_fill = min(1.0, max(0.0, 0.5 - d)) if fgc else 0.0
            a_line = 0.0
            if olc and ow > 0:
                a_line = min(1.0, max(0.0, 0.5 - (abs(d) - ow / 2.0)))
            if a_line > 0.001:
                col = olc
                a = a_line
            elif a_fill > 0.001:
                col = fgc
                a = a_fill
            else:
                row.append(_hex(bgc))
                continue
            row.append(_mix(col, bgc, a))
        img.put("{" + " ".join(row) + "}", to=(0, y))
    return img


def main():
    root = tk.Tk()
    c = tk.Canvas(root, width=760, height=430, bg=BG, highlightthickness=0)
    c.pack()

    t0 = time.monotonic()
    n = 0
    for _ in range(20):
        raster(18, 18, 4, fill=FILL, bg=BG); n += 1
    per18 = (time.monotonic() - t0) / n * 1000
    t0 = time.monotonic()
    for _ in range(10):
        raster(52, 32, 16, fill=FILL, bg=BG)
    per52 = (time.monotonic() - t0) / 10 * 1000
    print("18x18: %.1f ms   52x32: %.1f ms" % (per18, per52))

    imgs = []
    # --- vector versions (what the library draws today) ---
    c.create_text(30, 20, anchor="w", text="VECTOR (current)", font=("DejaVu Sans", -13, "bold"), fill="#49454F")
    vx, vy = 30, 40
    c.create_oval(vx, vy, vx + 20, vy + 20, outline=LINE, width=2)
    c.create_oval(vx + 5, vy + 5, vx + 15, vy + 15, fill=FILL, outline="")
    c.create_rectangle(vx + 40, vy, vx + 58, vy + 18, fill=FILL, outline="")
    c.create_line(vx + 44, vy + 9, vx + 47, vy + 12, fill=ON, width=2)
    c.create_line(vx + 47, vy + 12, vx + 53, vy + 5, fill=ON, width=2)
    c.create_arc(vx + 80, vy, vx + 132, vy + 32, start=90, extent=180, style="arc",
                 outline=LINE, width=2)
    c.create_rectangle(vx + 106, vy, vx + 132, vy + 32, fill=FILL, outline="")
    c.create_arc(vx + 106, vy, vx + 158, vy + 32, start=270, extent=180, style="arc",
                 outline=FILL, width=0, fill=FILL)

    # --- raster versions ---
    c.create_text(30, 130, anchor="w", text="SDF ANTI-ALIASED", font=("DejaVu Sans", -13, "bold"), fill="#49454F")
    rx, ry = 30, 150
    i1 = raster(20, 20, 10, outline=LINE, ow=2, bg=BG); imgs.append(i1)
    c.create_image(rx, ry, anchor="nw", image=i1)
    i2 = raster(10, 10, 5, fill=FILL, bg=BG); imgs.append(i2)
    c.create_image(rx + 5, ry + 5, anchor="nw", image=i2)

    i3 = raster(18, 18, 2, fill=FILL, bg=BG); imgs.append(i3)
    c.create_image(rx + 40, ry, anchor="nw", image=i3)
    c.create_line(rx + 44, ry + 9, rx + 47, ry + 12, fill=ON, width=2)
    c.create_line(rx + 47, ry + 12, rx + 53, ry + 5, fill=ON, width=2)

    i4 = raster(52, 32, 16, fill=FILL, bg=BG); imgs.append(i4)
    c.create_image(rx + 80, ry, anchor="nw", image=i4)
    i5 = raster(24, 24, 12, fill=ON, bg=FILL); imgs.append(i5)
    c.create_image(rx + 94, ry + 4, anchor="nw", image=i5)

    c.create_text(30, 260, anchor="w",
                  text="magnified 4x ->", font=("DejaVu Sans", -12), fill="#49454F")
    root.update_idletasks()
    root.update()
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/aa.png"
    subprocess.run(["import", "-window", "root", out], check=True)
    print("saved", out)


if __name__ == "__main__":
    main()

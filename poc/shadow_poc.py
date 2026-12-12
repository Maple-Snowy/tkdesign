"""Feasibility PoC: real soft shadows with zero third-party deps.

Tk's PhotoImage supports per-pixel writes, so we can bake a shadow ourselves:
  - signed distance field of a rounded rect
  - erf() soft edge (mathematically a gaussian blur, but O(1) per pixel
    instead of a convolution, so a single pass)
  - pre-multiplied against the known background colour (PhotoImage has no alpha)

Measures build time for several sizes and renders a live comparison.
"""
import math
import subprocess
import sys
import time
import tkinter as tk

BG = (255, 251, 254)      # M3 surface
SHADOW = (0, 0, 0)
ERF_LUT = [math.erf((i - 256) / 64.0) for i in range(513)]   # d/sigma in [-4, 4]
MIX_LUT_N = 256


def _sdf(x, y, w, h, r):
    qx = abs(x - w / 2) - (w / 2 - r)
    qy = abs(y - h / 2) - (h / 2 - r)
    ax = qx if qx > 0 else 0.0
    ay = qy if qy > 0 else 0.0
    m = qx if qx > qy else qy
    return math.sqrt(ax * ax + ay * ay) + (m if m < 0 else 0.0) - r


def _hex(c):
    return "#%02x%02x%02x" % c


def build_shadow(w, h, r, sigma, dy, opacity, bg=BG, color=SHADOW):
    pad = int(math.ceil(sigma * 2.6))
    W, H = w + 2 * pad, h + 2 * pad
    # opacity LUT: mix(color, bg, a)
    mix = []
    for i in range(MIX_LUT_N):
        a = i / (MIX_LUT_N - 1)
        mix.append(_hex(tuple(int(bg[k] + (color[k] - bg[k]) * a) for k in range(3))))
    bghex = _hex(bg)
    inv = 1.0 / (sigma * math.sqrt(2.0))
    img = tk.PhotoImage(width=W, height=H)
    for py in range(H):
        row = []
        yy = py + 0.5 - pad - dy
        for px in range(W):
            d = _sdf(px + 0.5 - pad, yy, w, h, r)
            t = d * inv
            if t >= 4.0:
                row.append(bghex)
                continue
            idx = int((t + 4.0) * 64.0)
            if idx < 0:
                idx = 0
            elif idx > 512:
                idx = 512
            a = 0.5 * (1.0 - ERF_LUT[idx]) * opacity
            if a < 0.004:
                row.append(bghex)
            else:
                row.append(mix[int(a * (MIX_LUT_N - 1))])
        img.put("{" + " ".join(row) + "}", to=(0, py))
    return img, pad, W, H


def main():
    root = tk.Tk()
    root.title("shadow poc")
    c = tk.Canvas(root, width=780, height=420, bg=_hex(BG), highlightthickness=0)
    c.pack()

    levels = [  # (level, sigma, dy, opacity)  - MD3 elevation 1..5
        (1, 3.0, 0.5, 0.16),
        (2, 5.0, 1.0, 0.18),
        (3, 8.0, 2.0, 0.20),
        (4, 10.0, 3.0, 0.22),
        (5, 12.0, 4.0, 0.24),
    ]
    print("%-8s %-10s %-10s %-8s" % ("level", "px", "ms", "size"))
    imgs = []
    x = 40
    for lvl, sigma, dy, op in levels:
        t0 = time.monotonic()
        img, pad, W, H = build_shadow(120, 72, 4, sigma, dy, op)
        ms = (time.monotonic() - t0) * 1000
        print("%-8d %-10d %-10.1f %dx%d" % (lvl, W * H, ms, W, H))
        imgs.append((img, pad, W, H))
        c.create_image(x, 80, anchor="nw", image=img)
        c.create_rectangle(x + pad, 80 + pad, x + pad + 120, 80 + pad + 72,
                           fill=_hex(BG), outline="#cac4d0")
        c.create_text(x + pad + 60, 80 + pad + 36, text="level %d" % lvl,
                      font=("DejaVu Sans", -14, "bold"), fill="#1d1b20")
        x += W + 30

    # big single shadow for quality judgement
    t0 = time.monotonic()
    img, pad, W, H = build_shadow(300, 120, 12, 10.0, 3.0, 0.22)
    ms = (time.monotonic() - t0) * 1000
    print("%-8s %-10d %-10.1f %dx%d" % ("card", W * H, ms, W, H))
    c.create_image(40, 230, anchor="nw", image=img)
    c.create_rectangle(40 + pad, 230 + pad, 40 + pad + 300, 230 + pad + 120,
                       fill=_hex(BG), outline="#cac4d0")
    c.create_text(40 + pad + 24, 230 + pad + 30, anchor="nw", text="Large card, radius 12",
                  font=("DejaVu Sans", -18, "bold"), fill="#1d1b20")
    c.create_text(40 + pad + 24, 230 + pad + 66, anchor="nw",
                  text="erf soft edge, premultiplied on surface",
                  font=("DejaVu Sans", -13), fill="#49454f")
    imgs.append(img)

    root.update_idletasks()
    root.update()
    subprocess.run(["import", "-window", "root", sys.argv[1] if len(sys.argv) > 1 else "/tmp/shadow.png"], check=True)
    print("saved")


if __name__ == "__main__":
    main()

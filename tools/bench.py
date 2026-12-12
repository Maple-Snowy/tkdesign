"""Micro-benchmark for the two expensive paths: shape baking and shadows.

    python tools/bench.py            # needs a display (xvfb-run on Linux)
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkinter as tk

import mdtkinter as m
from mdtkinter import elevation, raster


def bench(label, fn, n=20):
    t0 = time.monotonic()
    for _ in range(n):
        fn()
    ms = (time.monotonic() - t0) / n * 1000
    print("%-34s %7.2f ms" % (label, ms))
    return ms


def main():
    root = tk.Tk()
    root.withdraw()
    th = m.Theme(root, "light")
    c = tk.Canvas(root, width=800, height=600)
    c.pack()
    th.container = c
    bg = th.c("background")

    print("shapes (SDF + PhotoImage)")
    for w, h, r in ((18, 18, 4), (20, 20, 10), (52, 32, 16), (120, 40, 20), (540, 76, 4)):
        raster._CACHE.clear()
        bench("%dx%d r%d" % (w, h, r), lambda w=w, h=h, r=r: raster.rrect(
            w, h, r, fill=th.c("primary"), bg=bg), n=10)

    print("")
    print("count with cache warm")
    raster._CACHE.clear()
    raster.rrect(52, 32, 16, fill=th.c("primary"), bg=bg)
    bench("52x32 cached", lambda: raster.rrect(52, 32, 16, fill=th.c("primary"), bg=bg), n=200)

    print("")
    print("shadows")
    for lvl in (1, 2, 3):
        elevation.clear_cache()
        bench("level %d 240x140" % lvl, lambda lvl=lvl: elevation.build(240, 140, 28, lvl, bg), n=5)

    print("")
    print("full demo build (light)")
    import mdtkinter.demo as demo
    t0 = time.monotonic()
    demo.build(root, "light")
    root.update_idletasks()
    print("%-34s %7.2f ms" % ("build", (time.monotonic() - t0) * 1000))
    root.destroy()


if __name__ == "__main__":
    main()

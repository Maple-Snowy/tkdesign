"""Capture the ripple at five different moments of its 450ms life.

Each button's ripple is started 40ms after the previous one, so the single
frame shows five distinct ripple radii + stipple opacities.
"""
import subprocess
import sys
import time
import tkinter as tk

sys.path.insert(0, "/data/dsh/Material_Tkinter")
import mdtkinter as m
from mdtkinter.ripple import ripple
from mdtkinter.tokens import FAM

root = tk.Tk()
th = m.Theme(root, "light")
c = tk.Canvas(root, width=780, height=200, bg=th.c("background"), highlightthickness=0)
c.pack()
th.container = c
c.create_text(30, 22, anchor="w", text="RIPPLE   450ms | emphasized-decelerate   stipple fade gray75 -> gray12",
              font=(FAM, -12, "bold"), fill=th.c("on_surface_variant"))

btns = []
for i in range(5):
    b = m.MButton(c, th, "Tap %d" % i, variant="filled", width=130)
    b.place(x=30 + i * 145, y=60)
    btns.append(b)

for i, b in enumerate(btns):
    ripple(b, b.W / 2, b.H / 2, th.c("on_primary"), max_r=b.W, duration=450)
    for _ in range(3):
        root.update()
        time.sleep(0.014)

root.update()
subprocess.run(["import", "-window", "root", sys.argv[1] if len(sys.argv) > 1 else "/tmp/ripple.png"], check=True)
print("saved")

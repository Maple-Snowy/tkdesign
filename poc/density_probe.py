"""Same three small controls at 1x and 2x device scale."""
import subprocess
import sys
import tkinter as tk

sys.path.insert(0, "/data/dsh/Material_Tkinter")
import mdtkinter as m


def shot(scale, out):
    m.set_scale(scale)
    root = tk.Tk()
    th = m.Theme(root, "light")
    w, h = int(420 * scale), int(80 * scale)
    c = tk.Canvas(root, width=w, height=h, bg=th.c("background"), highlightthickness=0)
    c.pack()
    th.container = c
    m.MSwitch(c, th, True).place(x=20, y=24)
    m.MCheckbox(c, th, True).place(x=110, y=31)
    m.MRadio(c, th, True).place(x=170, y=30)
    m.MChip(c, th, "Chip", selected=True).place(x=220, y=24)
    root.update_idletasks()
    root.update()
    subprocess.run(["import", "-window", "root", out], check=True)
    root.destroy()


shot(1, sys.argv[1])
shot(2, sys.argv[2])
print("ok")

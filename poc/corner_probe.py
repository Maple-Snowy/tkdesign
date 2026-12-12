"""Isolate the shadow corner: one elevated dialog, magnified."""
import subprocess
import sys
import tkinter as tk

sys.path.insert(0, "/data/dsh/Material_Tkinter")
import mdtkinter as m

root = tk.Tk()
th = m.Theme(root, "light")
c = tk.Canvas(root, width=420, height=320, bg=th.c("background"), highlightthickness=0)
c.pack()
th.container = c

d = m.MDialog(c, th, "Confirm", body="Delete this item?", actions=("Cancel", "Delete"),
              width=240, height=140)
d.place(x=40, y=40)
print("dialog geom: x=%d y=%d w=%d h=%d pad=%d" % (
    d.winfo_x(), d.winfo_y(), d.winfo_width(), d.winfo_height(), d._pad))
root.update_idletasks()
root.update()
subprocess.run(["import", "-window", "root", sys.argv[1]], check=True)
print("saved", sys.argv[1])

"""Deterministic MD3 motion verification (no real-time capture, no timing races).

Each animatable control is rendered at five time-fractions t = 0, .25, .5, .75, 1
through its real easing curve. Because the value shown is EASE[curve](t), the
uneven spacing between frames *is* the easing - a static proof of the curve.

Also plots the four MD3 easing curves and the tabs indicator's sliding track.
"""
import sys
import subprocess
import tkinter as tk

sys.path.insert(0, "/data/dsh/Material_Tkinter")
import mdtkinter as m
from mdtkinter.motion import EASE
from mdtkinter.tokens import FAM

TF = [0.0, 0.25, 0.5, 0.75, 1.0]
CW, CH = 780, 650


def main():
    root = tk.Tk()
    root.title("mdtkinter motion")
    th = m.Theme(root, "light")
    c = tk.Canvas(root, width=CW, height=CH, bg=th.c("background"), highlightthickness=0)
    c.pack()
    th.container = c
    fg = th.c("on_surface_variant")

    def title(y, s):
        c.create_text(30, y, anchor="w", text=s, font=(FAM, -12, "bold"), fill=fg)

    # ---- SWITCH 250ms emphasized ----
    title(30, "SWITCH    medium1 250ms | emphasized(0.2, 0, 0, 1)     thumb 16dp -> 24dp")
    for i, t in enumerate(TF):
        sw = m.MSwitch(c, th, False)
        sw._v = EASE["emphasized"](t)
        sw.redraw()
        sw.place(x=40 + i * 100, y=52)

    # ---- CHECKBOX 200ms standard ----
    title(108, "CHECKBOX    short4 200ms | standard    fill + 2-segment check draw-on")
    for i, t in enumerate(TF):
        cb = m.MCheckbox(c, th, False)
        cb._v = EASE["standard"](t)
        cb.redraw()
        cb.place(x=40 + i * 62, y=130)

    # ---- RADIO 200ms standard ----
    title(166, "RADIO    short4 200ms | standard    inner dot 0 -> 5dp radius")
    for i, t in enumerate(TF):
        rd = m.MRadio(c, th, False)
        rd._v = EASE["standard"](t)
        rd.redraw()
        rd.place(x=40 + i * 56, y=188)

    # ---- CHIP 200ms standard ----
    title(226, "CHIP    short4 200ms | standard    surface -> secondary-container + check")
    for i, t in enumerate(TF):
        ch = m.MChip(c, th, "Filter")
        ch._v = EASE["standard"](t)
        ch.redraw()
        ch.place(x=40 + i * 130, y=248)

    # ---- BUTTON state layer ----
    title(298, "BUTTON    short4 200ms | standard    state layer 0 -> 10% (press)")
    for i, t in enumerate(TF):
        b = m.MButton(c, th, "Fill", variant="tonal", width=100)
        b._amt = 0.10 * EASE["standard"](t)
        b.redraw()
        b.place(x=40 + i * 130, y=320)

    # ---- TABS indicator slide track ----
    title(380, "TABS    medium1 250ms | emphasized    indicator slides tab 0 -> tab 2")
    x0, x1 = 60, 660
    c.create_line(x0, 408, x1, 408, fill=th.c("outline_variant"), width=4, capstyle="round")
    for i, t in enumerate(TF):
        px = x0 + EASE["emphasized"](t) * (x1 - x0)
        c.create_line(px, 400, px, 416, fill=th.c("primary"), width=2)
        c.create_oval(px - 5, 403, px + 5, 413, fill=th.c("primary"), outline="")
        c.create_text(px, 424 + (i % 2) * 15, text="t=%g\u2192%.2f" % (t, EASE["emphasized"](t)),
                      font=(FAM, -10), fill=fg, anchor="n")

    # ---- easing curves ----
    title(462, "MD3 EASING CURVES    (progress on Y, time on X)")
    gx, gy, gw, gh = 60, 480, 240, 120
    c.create_rectangle(gx, gy, gx + gw, gy + gh, outline=th.c("outline_variant"), width=1)
    for frac in (0.5,):
        c.create_line(gx, gy + gh * frac, gx + gw, gy + gh * frac, fill=th.c("outline_variant"), dash=(2, 3))
    legend = [("standard / emphasized", "primary", "standard"),
              ("emphasized-decelerate", "secondary", "emphasized_decelerate"),
              ("emphasized-accelerate", "tertiary", "emphasized_accelerate"),
              ("linear", "outline", "linear")]
    for i, (name, tok, key) in enumerate(legend):
        f = EASE[key]
        pts = []
        for k in range(61):
            p = k / 60
            pts += [gx + p * gw, gy + gh - f(p) * gh]
        c.create_line(*pts, fill=th.c(tok), width=2, smooth=False)
        ly = gy + 12 + i * 22
        c.create_line(gx + gw + 24, ly, gx + gw + 54, ly, fill=th.c(tok), width=3)
        c.create_text(gx + gw + 62, ly, anchor="w", text=name, font=(FAM, -12), fill=fg)

    root.update_idletasks()
    root.update()
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/anim.png"
    subprocess.run(["import", "-window", "root", out], check=True)
    print("saved", out)


if __name__ == "__main__":
    main()

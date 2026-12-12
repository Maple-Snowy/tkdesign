"""Live motion test: run the real Tk event loop and sample animated values.

Verifies the Tween engine actually drives frames (not just the static curve):
monotonic progress, correct end state, plausible duration.
"""
import sys
import time
import tkinter as tk

sys.path.insert(0, "/data/dsh/Material_Tkinter")
import mdtkinter as m
from mdtkinter.motion import EASE, DURATION

root = tk.Tk()
root.withdraw()
th = m.Theme(root, "light")
c = tk.Canvas(root, width=400, height=300)
c.pack()
th.container = c

results = []


def run(name, widget, trigger, attr, ms, expect):
    """Click the widget, then sample attr every frame for ms."""
    trigger()
    samples = []
    t0 = time.monotonic() * 1000.0

    def tick():
        samples.append((time.monotonic() * 1000.0 - t0, getattr(widget, attr)))
        if time.monotonic() * 1000.0 - t0 < ms + 120:
            root.after(8, tick)
        else:
            vals = [v for _, v in samples]
            n = len(vals)
            mono = all(vals[i] <= vals[i + 1] + 1e-6 for i in range(n - 1))
            moving = len(set(round(v, 3) for v in vals)) > 3
            results.append((name, n, round(vals[0], 3), round(vals[-1], 3), mono, moving, round(samples[-1][0]), vals[-1], expect))

    root.after(8, tick)


# chain the tests so each finishes before the next starts
def stage_switch():
    sw = m.MSwitch(c, th, False)
    sw.place(x=10, y=10)
    run("switch -> on", sw, lambda: sw._toggle(None), "_v", DURATION["medium1"], 1.0)
    root.after(DURATION["medium1"] + 250, stage_check)


def stage_check():
    cb = m.MCheckbox(c, th, False)
    cb.place(x=10, y=60)
    run("checkbox -> on", cb, lambda: cb._toggle(None), "_v", DURATION["short4"], 1.0)
    root.after(DURATION["short4"] + 250, stage_button)


def stage_button():
    b = m.MButton(c, th, "Go", variant="filled")
    b.place(x=10, y=120)
    run("button state layer", b, lambda: b._go(0.10), "_amt", DURATION["short4"], 0.10)
    root.after(DURATION["short4"] + 250, stage_tabs)


def stage_tabs():
    tb = m.MTabs(c, th, ["A", "B", "C"], width=300, active=0)
    tb.place(x=10, y=180)
    run("tabs indicator 0->2", tb, lambda: tb._tw.start(
        lambda p: tb._setpos(m.motion.lerp(0.0, 2.0, p)), DURATION["medium1"], EASE["emphasized"]), "_pos",
        DURATION["medium1"], 2.0)
    root.after(DURATION["medium1"] + 250, finish)


def finish():
    print("%-22s %5s %7s %7s %6s %7s %6s" % ("TEST", "frms", "start", "end", "mono", "moving", "ms"))
    ok = True
    for name, n, s, e, mono, moving, ms, raw, expect in results:
        good = mono and moving and abs(raw - expect) < 1e-6
        ok = ok and good
        print("%-22s %5d %7.3f %7.3f %6s %7s %6d  %s" %
              (name, n, s, e, mono, moving, ms, "PASS" if good else "FAIL"))
    print("")
    print("RESULT:", "ALL PASS" if ok else "FAILURES")
    root.destroy()


root.after(60, stage_switch)
root.mainloop()

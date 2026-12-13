"""Runnable demo showing the full mdtkinter component set.

Layout is a strict two-column grid: every compact control sits on the same
baseline with its label in a fixed left column, and every tall component gets a
full-width block. Horizontal rule: LABEL_X=40, CTRL_X=250, right edge=780.

Usage:
    python3 -m mdtkinter                    # interactive
    python3 -m mdtkinter --shot out.png     # render one frame + save (headless)
    python3 -m mdtkinter --mode dark        # light | dark | black
"""
import tkinter as tk

from . import (Theme, MButton, MIconButton, MCard, MTextField, MSwitch, MCheckbox,
               MRadio, MProgress, MCircularProgress, MSlider, MFab, MExtendedFab,
               MChip, MTopAppBar, MTabs, MSegmentedButton, MMenu, MDialog, MTooltip,
               MNavigationBar, MNavigationRail, MList, MDataTable, MBreadcrumbs,
               MSelect, MSearchBar, MBottomSheet, MDatePicker, MTimePicker,
               MDivider, MBadge, snackbar, font)

CW = 820
X0 = 40          # left margin / label column
XC = 250         # control column
XMAX = CW - 40   # right edge
ROW_MIN = 48     # minimum row height (touch target)
ROW_GAP = 18     # vertical gap between rows
BLOCK_GAP = 34   # gap between blocks


def build(root, mode="light", scale=None):
    from . import tokens as _tk
    if scale is not None:
        _tk.set_scale(scale)
    s = float(_tk.SCALE)
    th = Theme(root, mode)
    c = tk.Canvas(root, width=int(CW * s), height=int(800 * s),
                  bg=th.c("background"), highlightthickness=0)
    c.pack()
    th.container = c
    y = 84
    muted = th.c("on_surface_variant")

    def row(label, height=ROW_MIN):
        """Compact row: label in the left column, controls on the right."""
        nonlocal y
        top = y
        c.create_text(X0 * s, (top + max(height, ROW_MIN) / 2) * s, anchor="w",
                      text=label, font=font("label-large"), fill=th.c("on_surface"))
        y = top + max(height, ROW_MIN) + ROW_GAP
        return top

    def block(title, note=None):
        """Full-width section header for tall components."""
        nonlocal y
        c.create_text(X0 * s, y * s, anchor="w", text=title,
                      font=font("label-large"), fill=th.c("on_surface"))
        if note:
            c.create_text(XMAX * s, y * s, anchor="e", text=note,
                          font=font("body-small"), fill=muted)
        y += 26
        return y

    def vcenter(top, h, height=ROW_MIN):
        return top + (max(height, ROW_MIN) - h) / 2

    MTopAppBar(c, th, "mdtkinter", width=CW, leading="\u2630",
               trailing=("\u2699", "\u22ee")).place(x=0, y=0)

    # ---------------- controls ----------------
    t = row("Buttons", 128)
    for i, v in enumerate(["filled", "tonal", "outlined", "text"]):
        MButton(c, th, v.capitalize(), variant=v).place(x=XC + i * 132, y=t)
    MButton(c, th, "Disabled", variant="filled", disabled=True).place(x=XC, y=t + 64)

    t = row("Icon buttons")
    for i, v in enumerate(["standard", "filled", "tonal", "outlined"]):
        MIconButton(c, th, "\u2665", variant=v).place(x=XC + i * 52, y=vcenter(t, 40))
    MBadge(c, th).place(x=XC + 224, y=t + 20)
    MBadge(c, th, 8).place(x=XC + 244, y=t + 18)

    t = row("Segmented")
    MSegmentedButton(c, th, ["Day", "Week", "Month"], width=420, selected=1).place(x=XC, y=vcenter(t, 40))

    t = row("FAB", 130)
    MFab(c, th, "+").place(x=XC, y=t + 2)
    MExtendedFab(c, th, "Compose", "\u270e").place(x=XC + 76, y=t + 2)

    t = row("Chips", 60)
    MChip(c, th, "Assist", mode="assist", icon="\u2605").place(x=XC, y=t + 4)
    MChip(c, th, "Filter", selected=True, mode="filter").place(x=XC + 140, y=t + 4)
    MChip(c, th, "Input", mode="input").place(x=XC + 264, y=t + 4)
    MChip(c, th, "Suggestion", mode="suggestion").place(x=XC + 384, y=t + 4)

    t = row("Text field", 220)
    MTextField(c, th, label="Name", width=250).place(x=XC, y=t)
    MTextField(c, th, label="Email", value="user@example.com", width=250).place(x=XC + 270, y=t)
    MSearchBar(c, th, "Search components", width=520).place(x=XC, y=t + 72)

    t = row("Select", 56)
    MSelect(c, th, "Fruit", ["Apple", "Banana", "Cherry"], value="Cherry", width=280).place(x=XC, y=t)

    t = row("Slider")
    MSlider(c, th, 0.6, show_value=True, width=420).place(x=XC, y=vcenter(t, 48))

    t = row("Progress")
    MProgress(c, th, 0.6, width=300).place(x=XC, y=t + 22)
    MCircularProgress(c, th, 0.75, size=40).place(x=XC + 320, y=vcenter(t, 40))
    MCircularProgress(c, th, indeterminate=True, size=40).place(x=XC + 376, y=vcenter(t, 40))

    t = row("Switch")
    MSwitch(c, th, True).place(x=XC, y=vcenter(t, 44))
    MSwitch(c, th, False).place(x=XC + 72, y=vcenter(t, 44))

    t = row("Checkbox")
    MCheckbox(c, th, True).place(x=XC, y=vcenter(t, 48))
    MCheckbox(c, th, False).place(x=XC + 44, y=vcenter(t, 48))

    t = row("Radio")
    MRadio(c, th, True).place(x=XC, y=vcenter(t, 48))
    MRadio(c, th, False).place(x=XC + 44, y=vcenter(t, 48))

    t = row("Divider")
    MDivider(c, th, width=540).place(x=XC, y=vcenter(t, 1))

    t = row("Badge")
    MBadge(c, th).place(x=XC, y=vcenter(t, 6))
    MBadge(c, th, 99).place(x=XC + 24, y=vcenter(t, 16))

    t = row("Tooltip")
    MTooltip(c, th, "Save to library").place(x=XC, y=vcenter(t, 24))

    # ---------------- blocks ----------------
    y += BLOCK_GAP
    block("Tabs", "48dp, 3dp indicator, animated")
    MTabs(c, th, ["Overview", "Details", "Activity"], width=540).place(x=XC, y=y)
    y += 48 + ROW_GAP

    block("Navigation bar", "64dp, surface-container, elevation 2")
    MNavigationBar(c, th, [("Home", "\u2302"), ("Library", "\u25a1"), ("You", "\u263a")],
                   width=540, active=0).place(x=XC, y=y)
    y += 112 + BLOCK_GAP

    block("Navigation rail", "80dp wide, item 88dp, pill 32x40, elevation 2")
    MNavigationRail(c, th, [("Home", "\u2302"), ("Search", "\u2315"), ("You", "\u263a")],
                    active=0).place(x=X0, y=y)
    y += 400 + BLOCK_GAP

    block("Breadcrumbs", "48dp, chevron separators")
    MBreadcrumbs(c, th, ["Home", "Library", "Components", "Material"],
                 width=540).place(x=XC, y=y)
    y += 48 + BLOCK_GAP

    block("Cards", "outlined elev 0 / elevated elev 1")
    co = MCard(c, th, 540, 76, level="outlined"); co.place(x=XC, y=y)
    co.text(20, 14, "Outlined card", role="title-medium")
    co.text(20, 42, "surface + 1dp outline_variant", role="body-medium",
            color=muted)
    ce = MCard(c, th, 540, 76, level="elevated"); ce.place(x=XC, y=y + 76 + 24)
    ce.text(20, 14, "Elevated card", role="title-medium")
    ce.text(20, 42, "surface_container_low + elevation 1", role="body-medium",
            color=muted)
    y += 76 + 24 + 98 + BLOCK_GAP

    block("List", "two-line 72dp, selected = secondary-container")
    MList(c, th, [("Inbox", "Primary mail", "\u2709"), ("Starred", "3 items", "\u2605"),
                  ("Sent", "Yesterday", "\u2192")], width=540, two_line=True,
          selected=0).place(x=XC, y=y)
    y += 216 + BLOCK_GAP

    block("Data table", "row 52dp, header title-small")
    MDataTable(c, th, ["Name", "Qty", "Price", "Total"],
               [["Alpha", "2", "1.00", "2.00"], ["Beta", "5", "3.25", "16.25"],
                ["Gamma", "1", "9.99", "9.99"]], width=540).place(x=XC, y=y)
    y += 224 + BLOCK_GAP

    block("Menu", "radius 4, item 48dp, surface-container, elevation 2")
    MMenu(c, th, ["New file", "Open", "Save", "Share", "Delete"], width=220,
          selected=2).place(x=XC, y=y)
    y += 292 + BLOCK_GAP

    block("Dialog", "radius 28, elevation 3, actions bottom-right")
    MDialog(c, th, "Confirm", body="Delete this item?", actions=("Cancel", "Delete"),
            width=340, height=160).place(x=XC, y=y)
    y += 228 + BLOCK_GAP

    block("Bottom sheet", "radius 28 top, grab handle, elevation 1")
    MBottomSheet(c, th, "Bottom sheet", body="Drag handle + 28dp top corner.",
                 width=380, height=180).place(x=XC, y=y)
    y += 206 + BLOCK_GAP

    block("Date picker", "day cell 40dp, selected = filled primary circle")
    MDatePicker(c, th, 2026, 12, 12, width=300).place(x=XC, y=y)
    y += 336 + BLOCK_GAP

    block("Time picker", "clock face, AM/PM")
    MTimePicker(c, th, 3, 30, False, size=200).place(x=XC, y=y)
    y += 200 + 44 + BLOCK_GAP

    t = row("Theme")
    MButton(c, th, "Cycle theme", variant="tonal", on_click=lambda: th.toggle()).place(x=XC, y=t)
    MButton(c, th, "Snackbar", variant="outlined",
            on_click=lambda: snackbar(th, "This is a snackbar", action="Undo",
                                      on_action=lambda: snackbar(th, "Undone"))).place(x=XC + 160, y=t)

    total = y + 72
    c.configure(height=int(total * s))
    root.geometry("%dx%d" % (int(CW * s), int(total * s)))
    return th


def main():
    import sys
    mode = "light"
    if "--mode" in sys.argv:
        mode = sys.argv[sys.argv.index("--mode") + 1]
    scale = None
    if "--scale" in sys.argv:
        scale = float(sys.argv[sys.argv.index("--scale") + 1])
    root = tk.Tk()
    root.title("mdtkinter demo - " + mode)
    build(root, mode, scale)
    if "--shot" in sys.argv:
        import subprocess
        root.update_idletasks()
        root.update()
        out = sys.argv[sys.argv.index("--shot") + 1]
        subprocess.run(["import", "-window", "root", out], check=True)
        print("shot saved:", out)
    else:
        root.mainloop()


if __name__ == "__main__":
    main()
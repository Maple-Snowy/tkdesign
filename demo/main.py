#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tkdesign studio - Material Design 3 for tkinter.

A standard, self-contained, multi-page interactive demo application.

    python demo/main.py [--mode light|dark|black] [--scale 1.0|2.0]

    (or: cd demo && python main.py)

Layout: top app bar, left page navigation, 10 content pages covering every
tkmd control, with live interaction (state toggles, tab switching,
snackbar / dialog / menu feedback, theme switching).

No third-party dependencies - Python standard library + the `tkmd`
package from the project root only. This demo directory contains no
control code of its own.
"""
import argparse
import os
import sys
import tkinter as tk

# The demo app owns no controls: the tkmd theme package is imported from the
# project root (the parent folder of this demo/ directory).
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkmd as m
from tkmd import tokens
from tkmd.tokens import font

NAV_W = 232
TOP_H = 64
PAGE_W, PAGE_H = 876, 656
WIN_W = NAV_W + PAGE_W
WIN_H = TOP_H + PAGE_H

PAGES = [
    ("buttons",    "\u25a0", "Buttons & FAB"),
    ("inputs",     "\u270e", "Inputs"),
    ("selection",  "\u25cf", "Selection"),
    ("chips",      "\u2726", "Chips"),
    ("cards",      "\u25a3", "Cards & Lists"),
    ("table",      "\u229e", "Data table"),
    ("navigation", "\u2192", "Navigation"),
    ("overlays",   "\u25b2", "Overlays & Menus"),
    ("pickers",    "\u25cc", "Pickers"),
    ("settings",   "\u2699", "Theme & Tokens"),
]


class App(object):
    def __init__(self, root, mode="light"):
        self.root = root
        self.theme = m.Theme(root, mode)
        self._static = []
        self._nav_rows = []
        self._nav_hover = None
        self._current = None
        self._dialog = None

        s = tokens.SCALE
        root.title("tkdesign studio - Material Design 3 for tkinter")
        root.configure(bg=self.theme.c("background"))
        root.geometry("%dx%d" % (int(WIN_W * s), int(WIN_H * s)))
        root.minsize(int(WIN_W * s * 0.8), int(WIN_H * s * 0.8))

        self._build_topbar()
        self._build_nav()
        self.container = tk.Frame(root, bg=self.theme.c("background"))
        self.container.place(x=NAV_W, y=TOP_H, width=PAGE_W, height=PAGE_H)
        self.pages = {}
        for key, glyph, title in PAGES:
            self.pages[key] = self._make_page(key, glyph, title)
        self.show_page("buttons")

    # ------------------------------------------------------------ framework
    def _reg(self, canvas, item, role):
        self._static.append((canvas, item, role))
        return item

    def _refresh_static(self):
        t = self.theme
        for canvas, item, role in self._static:
            try:
                canvas.itemconfigure(item, fill=t.c(role))
            except tk.TclError:
                pass

    def snack(self, msg, action="Undo"):
        m.snackbar(self.theme, msg, action=action,
                   on_action=lambda: m.snackbar(self.theme, "Action: " + action))

    def show_page(self, key):
        self._current = key
        for k, p in self.pages.items():
            if k == key:
                p.pack(fill="both")
            else:
                p.pack_forget()
        self._draw_nav()

    # ------------------------------------------------------------- top bar
    def _build_topbar(self):
        t = self.theme
        c = tk.Canvas(self.root, width=WIN_W, height=TOP_H,
                      bg=t.c("background"), highlightthickness=0)
        c.place(x=0, y=0)
        bar = m.MTopAppBar(c, t, "tkdesign studio", width=WIN_W,
                           leading="\u2630", trailing=("\u2699",))
        bar.place(x=0, y=0)

    # --------------------------------------------------------------- sidebar
    def _build_nav(self):
        t = self.theme
        self.nav = tk.Canvas(self.root, width=NAV_W, height=PAGE_H,
                             bg=t.c("background"), highlightthickness=0)
        self.nav.place(x=0, y=TOP_H)
        self.nav.bind("<Motion>", self._nav_motion)
        self.nav.bind("<Leave>", self._nav_leave)
        self.nav.bind("<Button-1>", self._nav_click)

    def _nav_geom(self, i):
        return 20 + i * 52

    def _nav_motion(self, e):
        for i, (key, _pid, _lid, _gid) in enumerate(self._nav_rows):
            y = self._nav_geom(i)
            if y <= e.y <= y + 40 and 12 <= e.x <= NAV_W - 12:
                if self._nav_hover != i:
                    self._nav_hover = i
                    self._draw_nav()
                return
        if self._nav_hover is not None:
            self._nav_hover = None
            self._draw_nav()

    def _nav_leave(self, _e):
        self._nav_hover = None
        self._draw_nav()

    def _nav_click(self, e):
        for i, (key, _pid, _lid, _gid) in enumerate(self._nav_rows):
            y = self._nav_geom(i)
            if y <= e.y <= y + 40:
                self.show_page(key)
                return

    def _draw_nav(self):
        t = self.theme
        self.nav.delete("all")
        self._static = [x for x in self._static if x[0] is not self.nav]
        self._nav_rows = []
        self._reg(self.nav, self.nav.create_text(
            20, 24, anchor="w", text="PAGES", font=font(t, "label-small"),
            fill=t.c("on_surface_variant")), "on_surface_variant")
        for i, (key, glyph, title) in enumerate(PAGES):
            y = self._nav_geom(i)
            active = key == self._current
            hover = (i == self._nav_hover) and not active
            if active:
                fill = t.c("secondary_container")
            elif hover:
                fill = m.elevation.mix(t.c("background"), t.c("on_surface"), 0.08)
            else:
                fill = ""
            pid = self.nav.create_rectangle(12, y, NAV_W - 12, y + 40,
                                            outline="", fill=fill)
            gid = self.nav.create_text(
                30, y + 20, anchor="w", text=glyph, font=font(t, "body-medium"),
                fill=t.c("primary" if active else "on_surface_variant"))
            lid = self.nav.create_text(
                58, y + 20, anchor="w", text=title, font=font(t, "body-medium"),
                fill=t.c("on_secondary_container" if active else "on_surface"))
            self._nav_rows.append((key, pid, lid, gid))
        ver = self.nav.create_text(20, PAGE_H - 24, anchor="w",
                                   text="tkmd " + m.__version__,
                                   font=font(t, "label-small"),
                                   fill=t.c("on_surface_variant"))
        self._static.append((self.nav, ver, "on_surface_variant"))

    # ---------------------------------------------------------------- pages
    def _make_page(self, key, glyph, title):
        t = self.theme
        c = tk.Canvas(self.container, width=PAGE_W, height=PAGE_H,
                      bg=t.c("background"), highlightthickness=0)
        self._title(c, title)
        getattr(self, "_page_" + key)(c)
        return c

    def _title(self, c, title, sub=None):
        t = self.theme
        self._reg(c, c.create_text(28, 40, anchor="w", text=title,
                                   font=font(t, "title-medium"),
                                   fill=t.c("on_surface")), "on_surface")
        if sub:
            self._reg(c, c.create_text(28, 66, anchor="w", text=sub,
                                       font=font(t, "body-small"),
                                       fill=t.c("on_surface_variant")),
                      "on_surface_variant")

    def _section(self, c, x, y, text):
        t = self.theme
        self._reg(c, c.create_text(x, y, anchor="w", text=text,
                                   font=font(t, "label-large"),
                                   fill=t.c("primary")), "primary")

    def _label(self, c, x, y, text, role="on_surface"):
        t = self.theme
        self._reg(c, c.create_text(x, y, anchor="w", text=text,
                                   font=font(t, "body-medium"),
                                   fill=t.c(role)), role)

    # -------------------------------------------------------------- buttons
    def _page_buttons(self, c):
        t = self.theme
        self._section(c, 28, 100, "Buttons (medium 56dp - hover lifts)")
        for i, v in enumerate(["filled", "tonal", "outlined", "text"]):
            m.MButton(c, t, v.capitalize(), variant=v,
                      on_click=lambda v=v: self.snack(v + " button clicked")
                      ).place(x=28 + i * 152, y=116)
        m.MButton(c, t, "Disabled", variant="filled",
                  disabled=True).place(x=28, y=190)
        m.MButton(c, t, "Open dialog", variant="elevated",
                  on_click=lambda: self._show_dialog(c)
                  ).place(x=152, y=190)

        self._section(c, 28, 286, "Icon buttons (40dp)")
        for i, (g, v) in enumerate([("\u2665", "standard"), ("\u2605", "filled"),
                                    ("\u270e", "tonal"), ("\u2691", "outlined")]):
            m.MIconButton(c, t, g, variant=v,
                          on_click=lambda: self.snack("icon button")).place(
                x=28 + i * 52, y=302)
        m.MBadge(c, t, 8).place(x=252, y=316)

        self._section(c, 28, 402, "Segmented (pill, animated selection)")
        m.MSegmentedButton(c, t, ["Day", "Week", "Month"], width=420, selected=1,
                           on_select=lambda i: self.snack("segment " +
                                                          ["Day", "Week", "Month"][i])
                           ).place(x=28, y=418)

        self._section(c, 28, 512, "FAB (elevation 3)")
        m.MFab(c, t, "+", on_click=lambda: self.snack("FAB tapped")).place(
            x=28, y=530)
        m.MExtendedFab(c, t, "Compose", "\u270e",
                       on_click=lambda: self.snack("extended FAB")).place(
            x=128, y=530)

    # --------------------------------------------------------------- inputs
    def _page_inputs(self, c):
        t = self.theme
        self._section(c, 28, 100, "Text fields (outlined, floating label)")
        m.MTextField(c, t, label="Name", placeholder="Your name",
                     width=360).place(x=28, y=116)
        m.MTextField(c, t, label="Email", value="user@example.com",
                     width=360).place(x=412, y=116)

        self._section(c, 28, 226, "Select (menu popup)")
        m.MSelect(c, t, "Fruit", ["Apple", "Banana", "Cherry"], value="Cherry",
                  width=360, on_change=lambda v: self.snack("picked " + str(v))
                  ).place(x=28, y=242)

        self._section(c, 28, 336, "Search bar (elevation 3)")
        m.MSearchBar(c, t, "Search components", width=720,
                     on_click=lambda: self.snack("search tapped")
                     ).place(x=28, y=352)

        self._section(c, 28, 452, "Slider (handle 16dp, 44dp while dragging)")
        m.MSlider(c, t, 0.6, show_value=True, width=700).place(x=28, y=470)

        self._section(c, 28, 552, "Progress")
        m.MProgress(c, t, 0.6, width=380).place(x=28, y=584)
        m.MCircularProgress(c, t, 0.75, size=40).place(x=460, y=574)
        m.MCircularProgress(c, t, indeterminate=True, size=40).place(x=520, y=574)

    # ------------------------------------------------------------- selection
    def _page_selection(self, c):
        t = self.theme
        self._section(c, 28, 100, "Checkbox (48dp touch target)")
        m.MCheckbox(c, t, True,
                    on_change=lambda v: self.snack("checkbox: " + str(v))).place(x=28, y=118)
        self._label(c, 92, 136, "Accepted")
        m.MCheckbox(c, t, False).place(x=220, y=118)
        self._label(c, 284, 136, "Unchecked")

        self._section(c, 28, 216, "Radio")
        m.MRadio(c, t, True,
                 on_change=lambda v: self.snack("radio: " + str(v))).place(x=28, y=234)
        self._label(c, 92, 252, "Option A (selected)")
        m.MRadio(c, t, False).place(x=260, y=234)
        self._label(c, 324, 252, "Option B")

        self._section(c, 28, 312, "Switch (track 52x32, thumb 16-24)")
        m.MSwitch(c, t, True,
                  on_change=lambda v: self.snack("switch: " + str(v))).place(x=28, y=330)
        self._label(c, 108, 350, "Notifications on")
        m.MSwitch(c, t, False).place(x=280, y=330)
        self._label(c, 360, 350, "Notifications off")

        self._section(c, 28, 408, "States fire callbacks")
        self._label(c, 28, 452, "Every change above shows a snackbar.",
                    role="on_surface_variant")

    # ----------------------------------------------------------------- chips
    def _page_chips(self, c):
        t = self.theme
        self._section(c, 28, 100, "Assist")
        m.MChip(c, t, "Assist", mode="assist", icon="\u2605").place(x=28, y=116)
        self._section(c, 28, 188, "Filter (click to toggle)")
        m.MChip(c, t, "Comedy", selected=True).place(x=28, y=204)
        m.MChip(c, t, "Action").place(x=140, y=204)
        m.MChip(c, t, "Drama").place(x=240, y=204)
        self._section(c, 28, 276, "Input (x clears)")
        m.MChip(c, t, "Input chip", mode="input").place(x=28, y=292)
        self._section(c, 28, 364, "Suggestion (elevation 1)")
        m.MChip(c, t, "Suggestion", mode="suggestion").place(x=28, y=380)
        self._label(c, 28, 470, "Selected filter chips: secondary-container, no outline, check mark.",
                    role="on_surface_variant")

    # ----------------------------------------------------------------- cards
    def _page_cards(self, c):
        t = self.theme
        self._section(c, 28, 100, "Cards (radius 12, hover lifts)")
        co = m.MCard(c, t, 400, 88, level="outlined")
        co.text(20, 24, "Outlined card", role="title-small")
        co.text(20, 52, "surface + 1dp outline_variant", role="body-medium",
                color=t.c("on_surface_variant"))
        co.place(x=28, y=116)
        ce = m.MCard(c, t, 400, 88, level="elevated")
        ce.text(20, 24, "Elevated card", role="title-small")
        ce.text(20, 52, "surface_container_low + elevation 1", role="body-medium",
                color=t.c("on_surface_variant"))
        ce.place(x=452, y=116)

        self._section(c, 28, 268, "List (two-line 72dp, click to select)")
        m.MList(c, t, [("Inbox", "Primary mail", "\u2709"),
                       ("Starred", "3 items", "\u2605"),
                       ("Sent", "Yesterday", "\u2192")],
                width=760, two_line=True, selected=0,
                on_select=lambda i: self.snack("list item " + str(i))).place(
            x=28, y=284)

        self._section(c, 28, 540, "Divider")
        m.MDivider(c, t, width=760).place(x=28, y=576)

    # ----------------------------------------------------------------- table
    def _page_table(self, c):
        t = self.theme
        self._section(c, 28, 100, "Data table (header 56 title-small, rows 52)")
        m.MDataTable(c, t, ["Name", "Qty", "Price", "Total"],
                     [["Alpha", "2", "1.00", "2.00"],
                      ["Beta", "5", "3.25", "16.25"],
                      ["Gamma", "1", "9.99", "9.99"]],
                     width=760).place(x=28, y=116)

        self._section(c, 28, 380, "Badge")
        m.MBadge(c, t).place(x=28, y=404)
        m.MBadge(c, t, 99).place(x=52, y=398)

        self._section(c, 28, 464, "Tooltip (inverse surface)")
        m.MTooltip(c, t, "Save to library").place(x=28, y=480)

    # ------------------------------------------------------------ navigation
    def _page_navigation(self, c):
        t = self.theme
        self._section(c, 28, 100, "Tabs (3dp indicator, no fill)")
        self._tab_text = self._reg(c, c.create_text(
            28, 190, anchor="w", text="Overview content", font=font(t, "body-medium"),
            fill=t.c("on_surface_variant")), "on_surface_variant")
        m.MTabs(c, t, ["Overview", "Details", "Activity"], width=560, active=0,
                on_select=lambda i: c.itemconfigure(
                    self._tab_text, text=["Overview content",
                                          "Details content",
                                          "Activity content"][i])
                ).place(x=28, y=116)

        self._section(c, 28, 250, "Navigation bar (64dp, elevation 2)")
        self._nb_text = self._reg(c, c.create_text(
            28, 396, anchor="w", text="Home page", font=font(t, "body-medium"),
            fill=t.c("on_surface_variant")), "on_surface_variant")
        m.MNavigationBar(c, t, [("Home", "\u2302"), ("Library", "\u25a1"),
                                ("You", "\u263a")], width=560, active=0,
                         on_select=lambda i: c.itemconfigure(
                             self._nb_text, text=["Home page", "Library page",
                                                  "You page"][i])
                         ).place(x=28, y=266)

        self._section(c, 28, 440, "Navigation rail + Breadcrumbs")
        m.MNavigationRail(c, t, [("Home", "\u2302"), ("Search", "\u2315"),
                                 ("You", "\u263a")], active=0,
                          on_select=lambda i: self.snack("rail " + str(i))
                          ).place(x=28, y=456)
        m.MBreadcrumbs(c, t, ["Home", "Library", "Components"], width=420,
                       on_select=lambda i: self.snack("crumb " + str(i))
                       ).place(x=140, y=470)

    # --------------------------------------------------------------- overlays
    def _show_dialog(self, c):
        if self._dialog is not None:
            try:
                self._dialog.destroy()
            except tk.TclError:
                pass
            self._dialog = None
        d = m.MDialog(c, self.theme, "Confirm", body="Delete this item?",
                      actions=("Cancel", "Delete"), width=340, height=160,
                      on_action=lambda a: (self.snack("dialog: " + a),
                                           self._close_dialog()))
        d.place(x=int((PAGE_W - 340) / 2), y=int((PAGE_H - 160) / 2))
        d.play_enter()
        self._dialog = d

    def _close_dialog(self):
        if self._dialog is not None:
            try:
                self._dialog.destroy()
            except tk.TclError:
                pass
            self._dialog = None

    def _page_overlays(self, c):
        t = self.theme
        self._section(c, 28, 100, "Menu (48dp items, elevation 2)")
        m.MMenu(c, t, ["New file", "Open", "Save", "Share", "Delete"],
                width=220, selected=2,
                on_select=lambda i: self.snack("menu: " +
                                               ["New file", "Open", "Save",
                                                "Share", "Delete"][i])
                ).place(x=28, y=116)

        self._section(c, 320, 100, "Bottom sheet (radius 28 top)")
        m.MBottomSheet(c, t, "Bottom sheet",
                       body="Grab handle + 28dp top corner.",
                       width=420, height=170).place(x=320, y=116)

        self._section(c, 28, 372, "Triggers")
        m.MButton(c, t, "Open dialog", variant="tonal",
                  on_click=lambda: self._show_dialog(c)).place(x=28, y=390)
        m.MButton(c, t, "Show snackbar", variant="outlined",
                  on_click=lambda: self.snack("This is a snackbar")
                  ).place(x=188, y=390)
        m.MButton(c, t, "Action snackbar", variant="text",
                  on_click=lambda: self.snack("Undo something?", action="Undo")
                  ).place(x=368, y=390)
        self._label(c, 28, 500, "Dialog and snackbar render above the page; "
                                "snackbars auto-dismiss after 4s.",
                    role="on_surface_variant")

    # ---------------------------------------------------------------- pickers
    def _page_pickers(self, c):
        t = self.theme
        self._section(c, 28, 100, "Date picker (today ring, selected circle)")
        m.MDatePicker(c, t, 2026, 12, 12, width=320,
                      on_select=lambda y, mo, d: self.snack("date %04d-%02d-%02d" % (y, mo, d))
                      ).place(x=28, y=116)

        self._section(c, 420, 100, "Time picker (clock face)")
        m.MTimePicker(c, t, 3, 30, False, size=220,
                      on_change=lambda h, mi, pm: self.snack("time %d:%02d %s" % (h, mi, "PM" if pm else "AM"))).place(
            x=420, y=116)

        self._section(c, 28, 492, "Top app bar (centered title variant)")
        m.MTopAppBar(c, t, "Centered title", width=720, leading="\u2630",
                     trailing=("\u22ee",), center=True).place(x=28, y=508)

    # --------------------------------------------------------------- settings
    def _page_settings(self, c):
        t = self.theme
        self._section(c, 28, 100, "Scheme (re-themes the whole app)")
        for i, mode in enumerate(["light", "dark", "black"]):
            m.MButton(c, t, mode.capitalize(), variant="outlined",
                      on_click=lambda mode=mode: self._set_mode(mode)
                      ).place(x=28 + i * 152, y=116)

        self._section(c, 28, 226, "Palette preview")
        for i, role in enumerate(["primary", "secondary", "tertiary",
                                  "surface_container_high"]):
            x = 28 + i * 190
            self._reg(c, c.create_rectangle(x, 246, x + 48, 294,
                                            fill=t.c(role), outline=""), role)
            self._label(c, x, 316, role, role="on_surface_variant")

        self._section(c, 28, 380, "About")
        info = ("tkdesign %s - Material Design 3 for tkinter  |  Python %s"
                % (m.__version__, sys.version.split()[0]))
        self._label(c, 28, 424, info)
        self._label(c, 28, 448, "Pure standard library, zero dependencies - two-layer official shadows, "
                    "3px/2dp focus indicator, MD3 motion.",
                    role="on_surface_variant")
        self._label(c, 28, 470, "HiDPI: python main.py --scale 2.0",
                    role="on_surface_variant")
        self._label(c, 28, 500, "Scheme buttons above re-theme every widget live.",
                    role="on_surface_variant")

    # ----------------------------------------------------------------- theme
    def _set_mode(self, mode):
        if mode == self.theme.mode:
            return
        self.theme.set_mode(mode)
        for p in self.pages.values():
            p.configure(bg=self.theme.c("background"))
        self.nav.configure(bg=self.theme.c("background"))
        self.container.configure(bg=self.theme.c("background"))
        self._refresh_static()
        self._draw_nav()


def main():
    ap = argparse.ArgumentParser(description="tkdesign studio")
    ap.add_argument("--mode", default="light",
                    choices=["light", "dark", "black"])
    ap.add_argument("--scale", default=None, type=float)
    args = ap.parse_args()
    if args.scale:
        tokens.set_scale(args.scale)
    root = tk.Tk()
    App(root, args.mode)
    root.mainloop()


if __name__ == "__main__":
    main()

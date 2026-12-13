#!/usr/bin/env python3
"""tkdesign studio - Material Design 3 + Fluent (WinUI 3) for tkinter.

A standard, self-contained, multi-page interactive demo application with a
manual engine switch (MD / FD) in the top bar:

    python demo/main.py [--engine md|fd] [--mode light|dark|black] [--scale 1.0|2.0]

Layout: top app bar (with the MD/FD engine switch), left page navigation,
10 content pages. The demo owns no control code: every widget comes from
the tkmd / tkfd packages through demo/kit.py, a thin factory adapter.
Components missing in the active engine render a placeholder card.

No third-party dependencies - Python standard library + the tkmd / tkfd
packages from the project root only.
"""
import argparse
import os
import sys
import tkinter as tk

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(here))
sys.path.insert(0, here)

from kit import make_engine, map_scheme          # noqa: E402

NAV_W = 232
TOP_H = 64
PAGE_W, PAGE_H = 876, 656
WIN_W = NAV_W + PAGE_W
WIN_H = TOP_H + PAGE_H

PAGES = [
    ("buttons",    ("widgets", "grid"), "Buttons & FAB"),
    ("inputs",     ("edit", "edit"), "Inputs"),
    ("selection",  ("radio_button_checked", "radio_button"), "Selection"),
    ("chips",      ("auto_awesome", "heart"), "Chips"),
    ("cards",      ("dashboard", "dashboard"), "Cards & Lists"),
    ("table",      ("table_rows", "table"), "Data table"),
    ("navigation", ("route", "map"), "Navigation"),
    ("overlays",   ("layers", "layer"), "Overlays & Menus"),
    ("pickers",    ("calendar_month", "calendar"), "Pickers"),
    ("settings",   ("settings", "settings"), "Theme & Tokens"),
]


class App(object):
    def __init__(self, root, engine="md", mode="light"):
        self.root = root
        self._current = "buttons"
        self._nav_hover = None
        self._dialog = None
        self._flyout = None
        self._static = []
        self._nav_rows = []
        self._chrome = []
        self.pages = {}

        self.container_w, self.container_h = PAGE_W, PAGE_H
        s = self._scale()
        root.configure(bg="#FEF7FF")
        root.geometry("%dx%d" % (int(WIN_W * s), int(WIN_H * s)))
        root.minsize(int(WIN_W * s * 0.8), int(WIN_H * s * 0.8))

        self.container = tk.Frame(root, bg="#FEF7FF")
        self.container.place(x=NAV_W, y=TOP_H, width=PAGE_W, height=PAGE_H)
        self._install(engine, mode)

    @staticmethod
    def _scale():
        try:
            from tkmd import tokens as t0
            return t0.SCALE
        except Exception:
            return 1.0

    # ------------------------------------------------------- engine install
    def _install(self, engine, mode):
        """Create the engine kit and build the chrome + all pages."""
        mode = map_scheme(engine, mode)
        self.kit_name = engine
        self.kit = make_engine(engine, self.root, mode)
        self.kit.on_static = self._reg
        self.root.title("tkdesign studio - " + self.kit.label + " for tkinter")
        self._build_topbar()
        self._build_nav()
        self.container.configure(bg=self.kit.bg())
        self.root.configure(bg=self.kit.bg())
        for key, glyph, title in PAGES:
            self.pages[key] = self._make_page(key, glyph, title)
        self.show_page(self._current)

    def _switch_engine(self, name):
        if name == self.kit_name:
            return
        self._flyout.hide() if self._flyout is not None else None
        self._close_dialog()
        mode = map_scheme(name, self.kit.scheme())
        for w in self._chrome:
            try:
                w.destroy()
            except tk.TclError:
                pass
        self._chrome = []
        for p in self.pages.values():
            try:
                p.destroy()
            except tk.TclError:
                pass
        self.pages = {}
        self._static = []
        self._install(name, mode)

    def _set_scheme(self, scheme):
        scheme = map_scheme(self.kit_name, scheme)
        if scheme == self.kit.scheme():
            return
        self.kit.set_scheme(scheme)
        bg = self.kit.bg()
        for p in self.pages.values():
            p.configure(bg=bg)
        self.nav.configure(bg=bg)
        self.topbar.configure(bg=bg)
        self.container.configure(bg=bg)
        self.root.configure(bg=bg)
        self._refresh_static()
        self._draw_nav()
        self._rebuild_topbar()

    def _rebuild_topbar(self):
        old = getattr(self, "topbar", None)
        if old is not None:
            try:
                if old in self._chrome:
                    self._chrome.remove(old)
                old.destroy()
            except tk.TclError:
                pass
        self._build_topbar()
    def _reg(self, canvas, item, kind, value):
        self._static.append((canvas, item, kind, value))
        return item

    def _refresh_static(self):
        k = self.kit
        for canvas, item, kind, value in self._static:
            color = k.c(value) if kind == "alias" else k.crole(value)
            try:
                canvas.itemconfigure(item, fill=color)
            except tk.TclError:
                pass

    def snack(self, msg, action=None):
        self.kit.snack(self, msg, action)

    def show_page(self, key):
        self._current = key
        for k, p in self.pages.items():
            if k == key:
                p.pack(fill="both")
            else:
                p.pack_forget()
        self._draw_nav()

    def _title(self, c, title, sub=None):
        k = self.kit
        self._reg(c, c.create_text(28, 40, anchor="w", text=title,
                                   font=k.font("title-medium"), fill=k.c("title")),
                  "alias", "title")
        if sub:
            self._reg(c, c.create_text(28, 66, anchor="w", text=sub,
                                       font=k.font("body-small"),
                                       fill=k.c("variant")),
                      "alias", "variant")

    def _section(self, c, x, y, text):
        k = self.kit
        self._reg(c, c.create_text(x, y, anchor="w", text=text,
                                   font=k.font("label-large"), fill=k.c("section")),
                  "alias", "section")

    def _label(self, c, x, y, text, alias="title"):
        k = self.kit
        self._reg(c, c.create_text(x, y, anchor="w", text=text,
                                   font=k.font("body-medium"), fill=k.c(alias)),
                  "alias", alias)

    def _make_page(self, key, glyph, title):
        c = tk.Canvas(self.container, width=PAGE_W, height=PAGE_H,
                      bg=self.kit.bg(), highlightthickness=0)
        self._title(c, title, sub="engine: %s" % self.kit.name.upper())
        getattr(self, "_page_" + key)(c)
        return c

    # ------------------------------------------------------------- top bar
    def _build_topbar(self):
        k = self.kit
        c = tk.Canvas(self.root, width=WIN_W, height=TOP_H, bg=k.bg(),
                      highlightthickness=0)
        c.place(x=0, y=0)
        self.topbar = c
        self._chrome.append(c)
        self._reg(c, c.create_text(20, 32, anchor="w", text="tkdesign studio",
                                   font=k.font("title-medium"), fill=k.c("title")),
                  "alias", "title")
        bs = k.button(c, 0, 0, "Scheme: %s" % k.scheme(), style="outlined",
                      on_click=lambda: self._open_scheme_menu(bs))
        be = k.button(c, 0, 0, "Engine: %s" % k.name.upper(), style="outlined",
                      on_click=lambda: self._open_engine_menu(be))
        bs.place(x=WIN_W - 24 - bs.W, y=16)
        be.place(x=WIN_W - 24 - bs.W - 12 - be.W, y=16)

    def _open_scheme_menu(self, btn):
        w = 140
        x = btn.winfo_rootx() + btn.winfo_width() - w
        y = btn.winfo_rooty() + btn.winfo_height() + 4
        self._flyout = self.kit.menu_flyout(list(self.kit.schemes),
                                            on_select=lambda i, v: self._set_scheme(v),
                                            width=w, host=self.pages[self._current])
        self._flyout.show_at(x, y)

    def _open_engine_menu(self, btn):
        w = 170
        x = btn.winfo_rootx() + btn.winfo_width() - w
        y = btn.winfo_rooty() + btn.winfo_height() + 4
        self._flyout = self.kit.menu_flyout(["Material (tkmd)", "Fluent (tkfd)"],
                                            on_select=lambda i, v: self._switch_engine("md" if i == 0 else "fd"),
                                            width=170, host=self.pages[self._current])
        self._flyout.show_at(x, y)

    # --------------------------------------------------------------- sidebar
    def _build_nav(self):
        k = self.kit
        self.nav = tk.Canvas(self.root, width=NAV_W, height=PAGE_H, bg=k.bg(),
                             highlightthickness=0)
        self.nav.place(x=0, y=TOP_H)
        self._chrome.append(self.nav)
        self.nav.bind("<Motion>", self._nav_motion)
        self.nav.bind("<Leave>", self._nav_leave)
        self.nav.bind("<Button-1>", self._nav_click)

    def _nav_geom(self, i):
        return 40 + i * 52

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
        k = self.kit
        self.nav.delete("all")
        self._static = [x for x in self._static if x[0] is not self.nav]
        self._nav_rows = []
        self._reg(self.nav, self.nav.create_text(20, 18, anchor="w", text="PAGES",
                                       font=k.font("label-small"), fill=k.c("variant")),
                  "alias", "variant")
        for i, (key, glyph, title) in enumerate(PAGES):
            y = self._nav_geom(i)
            active = key == self._current
            hover = (i == self._nav_hover) and not active
            if active:
                fill = k.c("container")
            elif hover:
                fill = k.hover_fill()
            else:
                fill = ""
            pid = self.nav.create_rectangle(12, y, NAV_W - 12, y + 40, outline="", fill=fill)
            iname = k.icon_name(glyph)
            if k.icon_code(iname) is not None:
                gid = k.icon_draw(self.nav, 38, y + 20, iname, -18,
                                  k.c("accent" if active else "variant"), anchor="center")
            else:
                gid = self.nav.create_text(30, y + 20, anchor="w", text=iname,
                                           font=k.font("body-medium"),
                                           fill=k.c("accent" if active else "variant"))
            lid = self.nav.create_text(58, y + 20, anchor="w", text=title,
                                       font=k.font("body-medium"),
                                       fill=k.c("title"))
            self._reg(self.nav, gid, "alias", "accent" if active else "variant")
            self._reg(self.nav, lid, "alias", "title")
            self._nav_rows.append((key, pid, lid, gid))
        self._reg(self.nav, self.nav.create_text(20, PAGE_H - 24, anchor="w",
                                       text=k.version(),
                                       font=k.font("label-small"), fill=k.c("variant")),
                  "alias", "variant")

    # -------------------------------------------------------------- dialogs
    def _show_dialog(self):
        self._close_dialog()
        page = self.pages[self._current]
        # a dialog without a backdrop reads as a panel dropped on top of the page;
        # the chrome dims too, otherwise the modal only half-applies
        for surface_canvas in (page, self.nav, self.topbar):
            self.kit.scrim(surface_canvas, dismiss=self._on_scrim)
        d = self.kit.dialog(self, "Confirm", "Delete this item?", ("Cancel", "Delete"),
                            host=page)
        if self.kit.name == "md":
            d.place(x=int((PAGE_W - 340) / 2), y=int((PAGE_H - 160) / 2))
            d.play_enter()
        else:
            d.show(block=False)
        self._dialog = d
        self._dialog_page = page

    def _on_scrim(self, _event):
        self._close_dialog()

    def _close_dialog(self):
        page = getattr(self, "_dialog_page", None)
        if page is not None:
            for surface_canvas in (page, self.nav, self.topbar):
                self.kit.clear_scrim(surface_canvas)
            self._dialog_page = None
        if self._dialog is not None:
            try:
                if self.kit.name == "md":
                    self._dialog.destroy()
                else:
                    self._dialog.hide()
            except Exception:
                pass
            self._dialog = None

    # --------------------------------------------------------------- pages
    def _page_buttons(self, c):
        k = self.kit
        self._section(c, 28, 100, "Buttons (hover lifts)")
        for i, v in enumerate(["filled", "tonal", "outlined", "text"]):
            k.button(c, 28 + i * 152, 116, v.capitalize(), style=v,
                     on_click=lambda v=v: self.snack(v + " button clicked"))
        k.button(c, 28, 190, "Disabled", style="filled", enabled=False)
        k.button(c, 152, 190, "Open dialog", style="elevated",
                 on_click=lambda: self._show_dialog())

        self._section(c, 28, 286, "Icon buttons (40dp)")
        for i, (g, v) in enumerate([(("favorite", "heart"), "standard"), (("star", "star"), "filled"),
                                    (("edit", "edit"), "tonal"), (("flag", "flag"), "outlined")]):
            k.icon_button(c, 28 + i * 52, 302, g, style=v, on_click=lambda: self.snack("icon button"))
        k.badge(c, 252, 316, 8)

        self._section(c, 28, 402, "Segmented (pill, animated selection)")
        k.segmented(c, 28, 418, ["Day", "Week", "Month"], 420, 1,
                    lambda i: self.snack("segment " + ["Day", "Week", "Month"][i]))

        self._section(c, 28, 512, "FAB (elevation 3)")
        k.fab(c, 28, 530, on_click=lambda: self.snack("FAB tapped"))
        k.extended_fab(c, 140, 530, "Compose", ("edit", "edit"), on_click=lambda: self.snack("extended FAB"))

    def _page_inputs(self, c):
        k = self.kit
        self._section(c, 28, 100, "Text fields")
        k.text_field(c, 28, 116, "Name", placeholder="Your name", width=360)
        k.text_field(c, 412, 116, "Email", placeholder="email", value="user@example.com", width=360)

        self._section(c, 28, 226, "Select (menu popup)")
        k.select(c, 28, 242, "Fruit", ["Apple", "Banana", "Cherry"], "Cherry", 360,
                 lambda v: self.snack("picked " + str(v)))

        self._section(c, 28, 336, "Search")
        k.search_bar(c, 28, 352, "Search components", 720, lambda: self.snack("search tapped"))

        self._section(c, 28, 452, "Slider")
        k.slider(c, 28, 470, 0.6, width=700)

        self._section(c, 28, 552, "Progress")
        k.progress(c, 28, 584, 0.6, width=380)
        k.ring(c, 460, 584, 0.75, size=40)
        k.ring(c, 520, 584, None, size=40)

    def _page_selection(self, c):
        k = self.kit
        self._section(c, 28, 100, "Checkbox")
        k.checkbox(c, 28, 118, "Accepted", True, lambda v: self.snack("checkbox: " + str(v)))
        k.checkbox(c, 220, 118, "Unchecked", False)

        self._section(c, 28, 216, "Radio")
        k.radio(c, 28, 234, "Option A (selected)", True, group="sel",
                on_change=lambda v: self.snack("radio: " + str(v)))
        k.radio(c, 260, 234, "Option B", False, group="sel")

        self._section(c, 28, 312, "Switch")
        k.switch(c, 28, 330, "Notifications on", True, lambda v: self.snack("switch: " + str(v)))
        k.switch(c, 280, 330, "Notifications off", False)

        self._section(c, 28, 408, "States fire callbacks")
        self._label(c, 28, 452, "Every change above shows a snackbar.", alias="variant")

    def _page_chips(self, c):
        k = self.kit
        self._section(c, 28, 100, "Assist")
        k.chip(c, 28, 116, "Assist", mode="assist", icon=("star", "star"))
        self._section(c, 28, 188, "Filter (click to toggle)")
        k.chip(c, 28, 204, "Comedy", selected=True)
        k.chip(c, 140, 204, "Action")
        k.chip(c, 240, 204, "Drama")
        self._section(c, 28, 276, "Input (x clears)")
        k.chip(c, 28, 292, "Input chip", mode="input")
        self._section(c, 28, 364, "Suggestion")
        k.chip(c, 28, 380, "Suggestion", mode="suggestion")
        self._label(c, 28, 470, "Selected filter chips: container fill, no outline, check mark.", alias="variant")

    def _page_cards(self, c):
        k = self.kit
        self._section(c, 28, 100, "Cards (hover lifts)")
        k.card(c, 28, 116, 400, 88, "Outlined card", "surface + 1dp outline", level="outlined")
        k.card(c, 452, 116, 400, 88, "Elevated card", "elevation 1", level="elevated")

        self._section(c, 28, 268, "List (two-line, click to select)")
        k.list_view(c, 28, 284, [("Inbox", "Primary mail", ("mail", "mail")),
                                 ("Starred", "3 items", ("star", "star")),
                                 ("Sent", "Yesterday", ("send", "send"))], 760, 0,
                    lambda i: self.snack("list item " + str(i)))

        self._section(c, 28, 540, "Divider")
        k.divider(c, 28, 576, 760)

    def _page_table(self, c):
        k = self.kit
        self._section(c, 28, 100, "Data table (header 56, rows 52)")
        k.table(c, 28, 116, ["Name", "Qty", "Price", "Total"],
                [["Alpha", "2", "1.00", "2.00"],
                 ["Beta", "5", "3.25", "16.25"],
                 ["Gamma", "1", "9.99", "9.99"]], 760)

        self._section(c, 28, 380, "Badge")
        k.badge(c, 28, 404)
        k.badge(c, 52, 398, 99)

        self._section(c, 28, 464, "Tooltip")
        k.tooltip(c, 28, 480, "Save to library")

    def _page_navigation(self, c):
        k = self.kit
        self._section(c, 28, 100, "Tabs (3dp indicator)")
        self._tab_text = self._reg(c, c.create_text(28, 190, anchor="w",
            text="Overview content", font=k.font("body-medium"), fill=k.c("variant")),
            "alias", "variant")
        k.tabs(c, 28, 116, ["Overview", "Details", "Activity"], 560, 0,
              lambda i: c.itemconfigure(self._tab_text,
                                       text=["Overview content", "Details content",
                                             "Activity content"][i]))

        self._section(c, 28, 250, "Navigation bar (64dp)")
        self._nb_text = self._reg(c, c.create_text(28, 396, anchor="w",
            text="Home page", font=k.font("body-medium"), fill=k.c("variant")),
            "alias", "variant")
        k.nav_bar(c, 28, 266, [("Home", ("home", "home")), ("Library", ("library_music", "library")),
                               ("You", ("face", "person"))], 560, 0,
                   lambda i: c.itemconfigure(self._nb_text,
                                             text=["Home page", "Library page",
                                                  "You page"][i]))

        self._section(c, 28, 440, "Navigation rail + Breadcrumbs")
        k.nav_rail(c, 28, 456, [("Home", ("home", "home")), ("Search", ("search", "search")),
                                ("You", ("face", "person"))], 0, lambda i: self.snack("rail " + str(i)))
        k.breadcrumbs(c, 140, 470, ["Home", "Library", "Components"], 420,
                      lambda i: self.snack("crumb " + str(i)))

    def _page_overlays(self, c):
        k = self.kit
        self._section(c, 28, 100, "Menu")
        k.menu_preview(c, 28, 116, ["New file", "Open", "Save", "Share", "Delete"],
                       lambda i: self.snack("menu: " + ["New file", "Open", "Save",
                                                        "Share", "Delete"][i]))

        self._section(c, 320, 100, "Bottom sheet")
        k.bottom_sheet(c, 320, 116, "Bottom sheet", "Grab handle + 28dp top corner.", 420, 170)

        self._section(c, 28, 372, "Triggers")
        k.button(c, 28, 390, "Open dialog", style="tonal", on_click=lambda: self._show_dialog())
        k.button(c, 188, 390, "Show snackbar", style="outlined", on_click=lambda: self.snack("This is a snackbar"))
        k.button(c, 368, 390, "Action snackbar", style="text", on_click=lambda: self.snack("Undo something?", action="Undo"))
        self._label(c, 28, 500, "Dialog and snackbar render above the page; snackbars auto-dismiss after 4s.", alias="variant")

    def _page_pickers(self, c):
        k = self.kit
        self._section(c, 28, 100, "Date picker")
        k.date_picker(c, 28, 116, 2026, 12, 12, 320,
                      lambda y, mo, d: self.snack("date %04d-%02d-%02d" % (y, mo, d)))

        self._section(c, 420, 100, "Time picker (clock face)")
        k.time_picker(c, 420, 116, 3, 30, False, 220,
                      lambda h, mi, pm: self.snack("time %d:%02d %s" % (h, mi, "PM" if pm else "AM")))

        self._section(c, 28, 492, "Top app bar (centered title variant)")
        k.top_bar_preview(c, 28, 508, "Centered title", 720, center=True)

    def _page_settings(self, c):
        k = self.kit
        self._section(c, 28, 100, "Scheme (re-themes the whole app)")
        for i, mode in enumerate(k.schemes):
            k.button(c, 28 + i * 152, 116, mode.capitalize(), style="outlined",
                     on_click=lambda mode=mode: self._set_scheme(mode))

        self._section(c, 28, 226, "Engine (rebuilds every page)")
        k.button(c, 28, 242, "Material (tkmd)", style="filled" if k.name == "md" else "outlined",
                 on_click=lambda: self._switch_engine("md"))
        k.button(c, 240, 242, "Fluent (tkfd)", style="filled" if k.name == "fd" else "outlined",
                 on_click=lambda: self._switch_engine("fd"))

        self._section(c, 28, 336, "Palette preview")
        roles = k.palette()
        for i, role in enumerate(roles):
            x = 28 + i * 190
            self._reg(c, c.create_rectangle(x, 356, x + 48, 404, fill=k.crole(role), outline=""),
                      "role", role)
            self._label(c, x, 426, role, alias="variant")

        self._section(c, 28, 470, "About")
        a = k.about()
        for i, line in enumerate(a):
            self._label(c, 28, 500 + i * 22, line, alias="title" if i == 0 else "variant")


def main():
    ap = argparse.ArgumentParser(description="tkdesign studio")
    ap.add_argument("--engine", default="md", choices=["md", "fd"])
    ap.add_argument("--mode", default="light", choices=["light", "dark", "black"])
    ap.add_argument("--scale", default=None, type=float)
    args = ap.parse_args()
    if args.scale:
        from tkmd import tokens as t0
        from tkfd import tokens as t1
        t0.set_scale(args.scale)
        t1.set_scale(args.scale)
    root = tk.Tk()
    App(root, args.engine, args.mode)
    root.mainloop()


if __name__ == "__main__":
    main()

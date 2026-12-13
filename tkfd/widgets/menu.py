"""MenuFlyout - the WinUI 3 menu popup.

Official treatment:
  * OverlayCornerRadius 8, flyout elevation 32
  * background SolidBackgroundFillColorTertiary, 1px ControlStrokeColorDefault
  * items 32 px tall, 4 px rounded hover (SubtleFillColorSecondary) /
    pressed (SubtleFillColorTertiary), optional 16 px icon glyph column,
    keyboard-accelerator text on the right
"""
import tkinter as tk

from .. import tokens
from .. import motion
from ..elevation import pad_for, build
from .._utils import round_rect
from ._base import MW

ITEM_H = 32
ITEM_CORNER = 4
MARGIN = 4
PAD_X = 8


class MMenu(MW):
    """The flyout card (drawn inside a transparent Toplevel)."""

    def __init__(self, master_canvas, theme, items, **kw):
        """items: list of dicts {text, icon=None, shortcut=None, sep=False,
        enabled=True, on_click=None}"""
        self.items = items
        self._hover = -1
        self._pressed = -1
        n = len([i for i in items if not i.get("sep")])
        seps = len([i for i in items if i.get("sep")])
        w = kw.pop("width", 200)
        h = MARGIN * 2 + n * ITEM_H + seps * 1 + 0
        super(MMenu, self).__init__(master_canvas, theme, w, h, **kw)
        self.bind("<Motion>", self._on_motion)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Leave>", self._on_leave)

    def _item_rect(self, i):
        y = MARGIN
        for j, it in enumerate(self.items):
            if it.get("sep"):
                y += 1
            elif j == i:
                return (MARGIN + PAD_X - 4, y, self.W - MARGIN - PAD_X + 4, y + ITEM_H)
            else:
                y += ITEM_H
        return None

    def _on_motion(self, e):
        idx = -1
        y = MARGIN
        for j, it in enumerate(self.items):
            if it.get("sep"):
                y += 1
                continue
            if y <= e.y < y + ITEM_H:
                idx = j
            y += ITEM_H if not it.get("sep") else 0
        if idx != self._hover:
            self._hover = idx
            self.redraw()

    def _on_press(self, e):
        self._pressed = self._hover
        self.redraw()

    def _on_release(self, e):
        idx = self._hover
        self._pressed = -1
        self.redraw()
        if idx >= 0:
            it = self.items[idx]
            if it.get("enabled", True) and it.get("on_click"):
                it["on_click"]()

    def _on_leave(self, e):
        if self._hover != -1:
            self._hover = -1
            self.redraw()

    def _radius(self):
        return tokens.CORNER["overlay"]

    def _draw(self):
        theme = self.theme
        round_rect(self, 0, 0, self.W, self.H, self._radius(),
                   fill=theme.c("SolidBackgroundFillColorTertiary"),
                   outline=theme.c("ControlStrokeColorDefault"), width=1,
                   bg=self.fill_bg())
        y = MARGIN
        f = tokens.font(self.theme, "body")
        for j, it in enumerate(self.items):
            if it.get("sep"):
                self.create_line(MARGIN + 24, y + 0.5, self.W - MARGIN - 8, y + 0.5,
                                 fill=theme.c("DividerStrokeColorDefault"), width=1)
                y += 1
                continue
            hovered = j == self._hover
            if hovered:
                role = "SubtleFillColorTertiary" if j == self._pressed else "SubtleFillColorSecondary"
                round_rect(self, MARGIN + PAD_X - 4, y, self.W - MARGIN - PAD_X + 4,
                           y + ITEM_H, ITEM_CORNER,
                           fill=theme.c(role), bg=self.c_fill())
            x = MARGIN + PAD_X
            if it.get("icon"):
                fi = tokens.font(self.theme, "caption")
                self.create_text(x + 8, y + ITEM_H / 2.0 + 0.5, text=it["icon"],
                                 font=fi, fill=theme.c("TextFillColorSecondary"))
                x += 16
            self.create_text(x + 8, y + ITEM_H / 2.0 + 0.5, text=it["text"],
                             anchor="w", font=f,
                             fill=theme.c("TextFillColorDisabled" if not it.get("enabled", True)
                                          else "TextFillColorPrimary"))
            if it.get("shortcut"):
                fs = tokens.font(self.theme, "caption")
                self.create_text(self.W - MARGIN - 8, y + ITEM_H / 2.0 + 0.5,
                                 text=it["shortcut"], anchor="e", font=fs,
                                 fill=theme.c("TextFillColorTertiary"))
            y += ITEM_H


class MenuFlyout(object):
    """Popup controller: hosts MMenu in a transparent borderless Toplevel."""

    def __init__(self, theme, items, width=200):
        self.theme = theme
        self.menu = None
        self._win = None
        self._items = items
        self._width = width

    def show_at(self, x, y):
        self.hide()
        root = self.theme.root
        pad = pad_for(tokens.ELEVATION["flyout"])
        win = tk.Toplevel(root)
        win.overrideredirect(True)
        try:
            win.attributes("-topmost", True)
        except Exception:
            pass
        bg = self.theme.bg()   # page surface: the margin then blends away
        s = tokens.SCALE
        cv = tk.Canvas(win, bg=bg, highlightthickness=0)
        cv.pack()
        self.menu = MMenu(cv, self.theme, self._items, width=self._width)
        mw = int(round(self.menu.W * s)) + 2 * pad
        mh = int(round(self.menu.H * s)) + 2 * pad
        cv.configure(width=mw, height=mh)
        img, _p = build(mw - 2 * pad, mh - 2 * pad, tokens.CORNER["overlay"] * s,
                        tokens.ELEVATION["flyout"], bg, self.theme.dark(), pad=pad, s=s)
        if img is not None:
            tk.Canvas.create_image(cv, 0, 0, anchor="nw", image=img)
        self.menu.place(x=pad, y=pad)
        win.geometry("+%d+%d" % (x, y))
        self._win = win
        win.bind("<FocusOut>", lambda e: self.hide())
        root.bind("<Button-1>", self._outside, add="+")
        win.lift()
        win.focus_force()

    def _outside(self, e):
        if self._win is not None and not self._win.winfo_exists():
            return
        self.hide()

    def hide(self):
        try:
            self.theme.root.unbind("<Button-1>", self._outside)
        except Exception:
            pass
        if self._win is not None:
            try:
                self._win.destroy()
            except Exception:
                pass
            self._win = None
        self.menu = None

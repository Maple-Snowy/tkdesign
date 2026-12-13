"""MMenu - MD3 menu (radius 4, item 48dp, body-large label, elevation 2, surface-container)."""
from .._utils import round_rect, hx, lerp, tohex
from ..motion import Tween, DURATION, EASE
from ..ripple import ripple
from ..tokens import font
from ._base import MW

ITEM_H, RADIUS = 48, 4


class MMenu(MW):
    def __init__(self, master, theme, items, width=200, selected=None, on_select=None, **kw):
        self.items = list(items)
        self.selected = selected
        self.on_select = on_select
        self.hover = None
        self._s = 1.0
        self._tw = Tween(self)
        super().__init__(master, theme, width, ITEM_H * len(items), elevation=2, **kw)
        self.bind("<Motion>", self._motion)
        self.bind("<ButtonRelease-1>", self._click)

    def _radius(self):
        return RADIUS

    def play_open(self):
        self._tw.start(lambda p: self._set_scale(lerp(0.96, 1.0, p)),
                       DURATION["short3"], EASE["emphasized_decelerate"])

    def _set_scale(self, s):
        self._s = s
        self.redraw()

    def _idx(self, y):
        return min(len(self.items) - 1, max(0, int(y // ITEM_H)))

    def _motion(self, e):
        i = self._idx(e.y)
        if i != self.hover:
            self.hover = i
            self.redraw()

    def _click(self, e):
        ripple(self, e.x, e.y, self.theme.c("on_surface_variant"), max_r=70)
        self.selected = self._idx(e.y)
        self.redraw()
        if self.on_select:
            self.on_select(self.selected, self.items[self.selected])

    def _draw(self):
        t = self.theme
        s = self._s

        def X(x):
            return x * s

        def Y(y):
            return y * s

        round_rect(self, X(1), Y(1), X(self.W - 1), Y(self.H - 1), RADIUS,
                   fill=t.c("surface_container"),
                   bg=self.fill_bg())
        for i, it in enumerate(self.items):
            y0 = i * ITEM_H
            bg = None
            if i == self.selected:
                bg = t.c("secondary_container")
            elif i == self.hover:
                bg = tohex(lerp(hx(t.c("surface")), hx(t.c("on_surface")), 0.08))
            if bg:
                self.create_rectangle(X(2), Y(y0 + 1), X(self.W - 2), Y(y0 + ITEM_H - 1),
                                      fill=bg, outline="")
            self.create_text(X(16), Y(y0 + ITEM_H / 2), anchor="w", text=it,
                             font=font("body-large", scale=s), fill=t.c("on_surface"))

class MMenuFlyout(object):
    """Popup controller: hosts an MMenu in a borderless Toplevel at screen
    coordinates. Clicking an item or outside dismisses it."""

    def __init__(self, theme, items, width=200):
        self.theme = theme
        self._win = None
        self._menu = None
        self._items = items
        self._width = width
        self._on_select = None

    def show_at(self, x, y, on_select=None):
        import tkinter as tk
        self.hide()
        self._on_select = on_select
        root = self.theme.root
        win = tk.Toplevel(root)
        win.overrideredirect(True)
        try:
            win.attributes("-topmost", True)
        except Exception:
            pass
        win.configure(bg=root.cget("bg"))
        win.geometry("+%d+%d" % (x, y))
        m = MMenu(win, self.theme, self._items, width=self._width,
                  on_select=lambda i, v: (self.hide(), self._fire(i, v)))
        m.pack()
        m.play_open()
        self._win = win
        self._menu = m
        win.bind("<FocusOut>", lambda e: self.hide())
        root.bind("<Button-1>", self._outside, add="+")
        win.lift()
        win.focus_force()

    def _fire(self, i, v):
        if self._on_select:
            self._on_select(i, v)

    def _outside(self, e):
        if self._win is not None and self._win.winfo_exists():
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
            self._menu = None

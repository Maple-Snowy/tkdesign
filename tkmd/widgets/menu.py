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
    """Popup controller for a menu.

    A borderless Toplevel cannot be transparent: X11 gives no per-pixel window
    alpha without a compositor, so the window rectangle - its corners and the
    shadow margin around the panel - showed up as a hard square sitting on top
    of the page and covering whatever was under it. The menu is therefore a
    canvas child placed on the surface it opens over, where its own shadow and
    its rounded corners composite correctly.

    `host` is that surface (a page canvas). Without one, the controller falls
    back to a Toplevel so standalone use still works.
    """

    def __init__(self, theme, items, width=200, host=None):
        self.theme = theme
        self._win = None
        self._menu = None
        self._host = host
        self._items = list(items)
        self._width = width
        self._on_select = None

    def _host_canvas(self):
        h = self._host
        try:
            if h is not None and h.winfo_exists():
                return h
        except Exception:
            pass
        root = self.theme.root
        for w in root.winfo_children():
            if isinstance(w, __import__("tkinter").Canvas) and w.winfo_ismapped():
                return w
        return None

    def show_at(self, x, y, on_select=None):
        self.hide()
        self._on_select = on_select
        host = self._host_canvas()
        if host is None:
            self._show_toplevel(x, y)
            return
        m = MMenu(host, self.theme, self._items, width=self._width,
                  on_select=lambda i, v: (self.hide(), self._fire(i, v)))
        s = m.s or 1.0
        ox = (x - host.winfo_rootx()) / s
        oy = (y - host.winfo_rooty()) / s
        # keep the popup inside its surface instead of letting it be clipped
        hw = host.winfo_width() / s
        hh = host.winfo_height() / s
        max_x = hw - self._width - 4
        max_y = hh - m.H - 4
        ox = max(4.0, min(ox, max_x)) if max_x > 4 else max(0.0, ox)
        oy = max(4.0, min(oy, max_y)) if max_y > 4 else max(0.0, oy)
        m.place(x=ox, y=oy)
        m.play_open()
        self._menu = m
        self._host_used = host
        host.bind("<Button-1>", self._outside, add="+")

    def _show_toplevel(self, x, y):
        import tkinter as tk
        root = self.theme.root
        win = tk.Toplevel(root)
        win.overrideredirect(True)
        try:
            win.attributes("-topmost", True)
        except Exception:
            pass
        win.configure(bg=self.theme.c(self.theme.bg_token))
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
        self.hide()

    def hide(self):
        try:
            self.theme.root.unbind("<Button-1>", self._outside)
        except Exception:
            pass
        host = getattr(self, "_host_used", None)
        if host is not None:
            try:
                host.unbind("<Button-1>", self._outside)
            except Exception:
                pass
            self._host_used = None
        if self._menu is not None:
            try:
                self._menu.destroy()
            except Exception:
                pass
            self._menu = None
        if self._win is not None:
            try:
                self._win.destroy()
            except Exception:
                pass
            self._win = None

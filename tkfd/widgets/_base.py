"""Base widget: a canvas that theme-registers itself and re-renders on scheme change.

Only depends on the theme instance (duck-typed) and tkinter - no imports of
other widgets or of the theme module, so there is no circular dependency.

WinUI 3 sizes are device-independent pixels; MW applies the device scale
factor (tokens.SCALE) at the boundary:
  * canvas size, every create_* coordinate and place() are multiplied by s
  * event coordinates are divided by s, so handlers keep working in dp
  * shape images are baked at s pixels per dp, which is what makes a 12dp
    toggle knob a smooth circle at 2x instead of a blocky octagon

Unlike MD3 (which expresses dark-mode elevation tonally), WinUI 3 draws
drop shadows in BOTH schemes - with higher dark opacities. So the shadow
is baked whenever elevation >= 2, in either mode.

Rendering contract: subclasses implement _draw() in dp and call redraw().
"""
import tkinter as tk

from .. import tokens
from .._utils import drop_images
from ..elevation import build as _build_shadow, edge_bg, pad_for


class _ScaledEvent(object):
    """Event proxy that reports dp coordinates."""

    __slots__ = ("_e", "x", "y")

    def __init__(self, event, s):
        self._e = event
        try:
            self.x = event.x / s
        except Exception:
            self.x = 0
        try:
            self.y = event.y / s
        except Exception:
            self.y = 0

    def __getattr__(self, name):
        return getattr(self._e, name)


class MW(tk.Canvas):
    def __init__(self, master, theme, w, h, elevation=0, pad_level=None, scale=None, **kw):
        self.s = float(scale if scale is not None else tokens.SCALE)
        self.elevation = float(elevation or 0)
        self._pad_level = float(pad_level if pad_level is not None else self.elevation)
        self.theme = theme
        self.W = w
        self.H = h
        self._shadow = None
        self._focused = False
        self._sync_pad()
        super(MW, self).__init__(master,
                                 width=int(round(w * self.s)) + 2 * self._pad,
                                 height=int(round(h * self.s)) + 2 * self._pad,
                                 bg=theme.bg(), highlightthickness=0, **kw)
        theme.register(self)
        self.redraw()

    def _sync_pad(self):
        """Shadow margin. WinUI draws shadows in both light and dark, so the
        pad is present whenever the (hover-capable) elevation level >= 2."""
        if self._pad_level >= 2:
            self._pad = int(round(pad_for(self._pad_level) * self.s))
        else:
            self._pad = 0
        self._ox = self._oy = self._pad

    def set_elevation(self, level):
        """Change the rendered elevation at runtime (e.g. card hover 2 -> 4)."""
        self.elevation = float(level or 0)
        if self.elevation > self._pad_level:
            self._pad_level = self.elevation
            self._sync_pad()
            self.configure(width=int(round(self.W * self.s)) + 2 * self._pad,
                           height=int(round(self.H * self.s)) + 2 * self._pad)
        self.redraw()

    # ---- coordinate helpers -------------------------------------------------
    def _sh(self, coords):
        s = self.s
        out = []
        for i, v in enumerate(coords):
            base = self._ox if i % 2 == 0 else self._oy
            out.append(v * s + base)
        return out

    def create_rectangle(self, *a, **k):
        return tk.Canvas.create_rectangle(self, *self._sh(a), **k)

    def create_oval(self, *a, **k):
        return tk.Canvas.create_oval(self, *self._sh(a), **k)

    def create_line(self, *a, **k):
        return tk.Canvas.create_line(self, *self._sh(a), **k)

    def create_polygon(self, *a, **k):
        return tk.Canvas.create_polygon(self, *self._sh(a), **k)

    def create_arc(self, *a, **k):
        return tk.Canvas.create_arc(self, *self._sh(a), **k)

    def create_text(self, x, y, **k):
        return tk.Canvas.create_text(self, x * self.s + self._ox, y * self.s + self._oy, **k)

    def create_window(self, x, y, **k):
        return tk.Canvas.create_window(self, x * self.s + self._ox, y * self.s + self._oy, **k)

    def create_image(self, x, y, **k):
        return tk.Canvas.create_image(self, x * self.s + self._ox, y * self.s + self._oy, **k)

    def coords(self, *a, **k):
        if len(a) > 1:
            a = (a[0],) + tuple(self._sh(a[1:]))
        return tk.Canvas.coords(self, *a, **k)

    def place(self, **kw):
        if "x" in kw:
            kw["x"] = int(round(float(kw["x"]) * self.s)) - self._pad
        if "y" in kw:
            kw["y"] = int(round(float(kw["y"]) * self.s)) - self._pad
        return tk.Canvas.place(self, **kw)

    def bind(self, sequence=None, func=None, add=None):
        if func is None or self.s == 1.0:
            return tk.Canvas.bind(self, sequence, func, add)
        s = self.s

        def wrapped(event, _func=func):
            return _func(_ScaledEvent(event, s))

        return tk.Canvas.bind(self, sequence, wrapped, add)

    # ---- rendering ---------------------------------------------------------
    def _shadow_image(self):
        if self.elevation < 2:
            return None
        img, _pad = _build_shadow(int(round(self.W * self.s)), int(round(self.H * self.s)),
                                  self._radius() * self.s, self.elevation,
                                  self.theme.bg(), self.theme.dark(),
                                  pad=self._pad, s=self.s)
        return img

    def fill_bg(self):
        """Background colour to blend a shape rim against (shadow at boundary)."""
        bg = self.theme.bg()
        if self.elevation >= 2:
            return edge_bg(self.elevation, bg)
        return bg

    def _radius(self):
        return tokens.CORNER["control"]

    def redraw(self):
        """Clear all canvas items, paint the shadow, then the component."""
        self.delete("all")
        drop_images(self)
        if self.elevation >= 2:
            img = self._shadow_image()
            if img is not None:
                self._shadow = img
                tk.Canvas.create_image(self, 0, 0, anchor="nw", image=img)
        self._draw()

    def _theme_changed(self):
        self._sync_pad()
        self.configure(bg=self.theme.bg(),
                       width=int(round(self.W * self.s)) + 2 * self._pad,
                       height=int(round(self.H * self.s)) + 2 * self._pad)
        self.redraw()

    # ---- focus visual (WinUI two-ring, rounded) ------------------------------
    def _set_focus(self, on):
        self._focused = bool(on)
        self.redraw()

    def draw_focus(self):
        """Paint the WinUI 3 focus visual: a 1px outer ring at 2px offset and a
        1px inner ring at 1px offset, both rounded at the control radius."""
        if not self._focused:
            return
        from .. import tokens as _t
        from .._utils import round_rect
        o = _t.FOCUS
        for off, thick, role in ((o["outer_offset"], o["outer_thickness"], o["outer"]),
                                 (o["inner_offset"], o["inner_thickness"], o["inner"])):
            r = self._radius() + off
            round_rect(self, -off, -off, self.W + off, self.H + off, r,
                       fill=None, outline=self.theme.c(role), width=int(thick),
                       bg=self.fill_bg())

    def _draw(self):
        pass

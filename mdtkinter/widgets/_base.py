"""Base widget: a canvas that theme-registers itself and re-renders on scheme change.

Only depends on the theme instance (duck-typed) and tkinter - no imports of other
widgets or of the theme module, so there is no circular dependency.

Rendering contract
------------------
Subclasses implement _draw() in widget-local coordinates, where (0, 0) is the
VISUAL top-left corner of the component. When elevation > 0 the canvas is grown
by the shadow margin on all sides and every drawing call is shifted by that
margin automatically, so subclasses never think about it. place() compensates
the same way, so callers still position by the visual box.

redraw() clears and repaints (required between animation frames, else trails).
"""
import tkinter as tk

from .._utils import drop_images
from ..elevation import build as _build_shadow, edge_bg, pad_for


class MW(tk.Canvas):
    def __init__(self, master, theme, w, h, elevation=0, **kw):
        self.elevation = elevation
        self._pad = pad_for(elevation) if elevation else 0
        self._ox = self._oy = self._pad
        self._shadow = None
        super().__init__(master, width=w + 2 * self._pad, height=h + 2 * self._pad,
                         bg=theme.c(theme.bg_token), highlightthickness=0, **kw)
        self.theme = theme
        self.W = w
        self.H = h
        theme.register(self)
        self.redraw()

    # ---- coordinate helpers -------------------------------------------------
    def _sh(self, coords):
        if not self._pad:
            return coords
        out = []
        for i, v in enumerate(coords):
            out.append(v + (self._ox if i % 2 == 0 else self._oy))
        return out

    def create_rectangle(self, *a, **k):
        return super().create_rectangle(*self._sh(a), **k)

    def create_oval(self, *a, **k):
        return super().create_oval(*self._sh(a), **k)

    def create_line(self, *a, **k):
        return super().create_line(*self._sh(a), **k)

    def create_polygon(self, *a, **k):
        return super().create_polygon(*self._sh(a), **k)

    def create_arc(self, *a, **k):
        return super().create_arc(*self._sh(a), **k)

    def create_text(self, x, y, **k):
        return super().create_text(x + self._ox, y + self._oy, **k)

    def create_window(self, x, y, **k):
        return super().create_window(x + self._ox, y + self._oy, **k)

    def create_image(self, x, y, **k):
        return super().create_image(x + self._ox, y + self._oy, **k)

    def coords(self, *a, **k):
        if len(a) > 1:
            a = (a[0],) + tuple(self._sh(a[1:]))
        return super().coords(*a, **k)

    def place(self, **kw):
        if self._pad:
            if "x" in kw:
                kw["x"] = int(kw["x"]) - self._pad
            if "y" in kw:
                kw["y"] = int(kw["y"]) - self._pad
        return super().place(**kw)

    # ---- rendering ---------------------------------------------------------
    def _shadow_image(self):
        if not self.elevation:
            return None
        img, _pad = _build_shadow(self.W, self.H, self._radius(), self.elevation,
                                  self.theme.c(self.theme.bg_token))
        return img

    def fill_bg(self):
        """Background colour to blend a shape's rim against."""
        bg = self.theme.c(self.theme.bg_token)
        return edge_bg(self.elevation, bg) if self.elevation else bg

    def _radius(self):
        return 4

    def redraw(self):
        """Clear all canvas items, paint the shadow, then the component."""
        self.delete("all")
        drop_images(self)
        if self.elevation:
            img = self._shadow_image()
            if img is not None:
                self._shadow = img
                tk.Canvas.create_image(self, 0, 0, anchor="nw", image=img)
        self._draw()

    def _theme_changed(self):
        self.configure(bg=self.theme.c(self.theme.bg_token))
        self.redraw()

    def _draw(self):
        pass

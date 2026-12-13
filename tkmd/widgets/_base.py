"""Base widget: a canvas that theme-registers itself and re-renders on scheme change.

Only depends on the theme instance (duck-typed) and tkinter - no imports of other
widgets or of the theme module, so there is no circular dependency.

Two coordinate systems
----------------------
MD3 sizes are dp; the screen is px. A widget is authored in dp (self.W / self.H)
and MW applies the device scale factor (tokens.SCALE) at the boundary:
  * canvas size, every create_* coordinate and place() are multiplied by s
  * event coordinates are divided by s, so handlers keep working in dp
  * shape images are baked at s pixels per dp, which is what makes a 20dp radio
    a smooth 40px circle at 2x instead of a blocky octagon

Rendering contract: subclasses implement _draw() in dp and call redraw().
"""
import tkinter as tk

from .. import tokens
from .._utils import drop_images
from ..elevation import build as _build_shadow, edge_bg, pad_for
from .. import surface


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
        self.elevation = elevation
        # pad_level reserves shadow canvas margin up front (e.g. a button that
        # lifts to level 1 on hover) so a runtime elevation change never
        # resizes the canvas or shifts the component.
        self._pad_level = pad_level if pad_level is not None else elevation
        self.theme = theme
        self.W = w
        self.H = h
        self._shadow = None
        self._master = master
        self._host = (surface.host(master)
                      if isinstance(master, tk.Canvas) else None)
        self._shadow_queued = False
        self._backdrop = None
        self._sync_pad()
        super().__init__(master,
                         width=int(round(w * self.s)) + 2 * self._pad,
                         height=int(round(h * self.s)) + 2 * self._pad,
                         bg=theme.c(theme.bg_token), highlightthickness=0, **kw)
        theme.register(self)
        if self._host is not None:
            self.bind("<Configure>", self._on_configure, add="+")
            self.bind("<Destroy>", self._on_destroy, add="+")
        self.redraw()

    def _sync_pad(self):
        """Shadow margin.

        A widget placed on a Canvas has its shadow painted by that canvas
        (surface.py), so it keeps tight bounds: a margin would be an opaque
        square, larger than the control and covering its neighbours, which is
        what made a round control look like it had square corners. Only a
        widget on a non-canvas master still carries the margin itself.
        """
        if self._pad_level and not self.theme.dark() and self._host is None:
            self._pad = int(round(pad_for(self._pad_level) * self.s))
        else:
            self._pad = 0
        self._ox = self._oy = self._pad

    def set_elevation(self, level):
        """Change the rendered elevation at runtime (e.g. hover lift)."""
        self.elevation = level
        if level > self._pad_level:
            self._pad_level = level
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
        return super().create_text(x * self.s + self._ox, y * self.s + self._oy, **k)

    def create_window(self, x, y, **k):
        return super().create_window(x * self.s + self._ox, y * self.s + self._oy, **k)

    def create_image(self, x, y, **k):
        return super().create_image(x * self.s + self._ox, y * self.s + self._oy, **k)

    def coords(self, *a, **k):
        if len(a) > 1:
            a = (a[0],) + tuple(self._sh(a[1:]))
        return super().coords(*a, **k)

    def place(self, **kw):
        if "x" in kw:
            kw["x"] = int(round(float(kw["x"]) * self.s)) - self._pad
        if "y" in kw:
            kw["y"] = int(round(float(kw["y"]) * self.s)) - self._pad
        out = super().place(**kw)
        self._queue_shadow()
        return out

    def bind(self, sequence=None, func=None, add=None):
        if func is None or self.s == 1.0:
            return super().bind(sequence, func, add)
        s = self.s

        def wrapped(event, _func=func):
            return _func(_ScaledEvent(event, s))

        return super().bind(sequence, wrapped, add)

    # ---- rendering ---------------------------------------------------------
    def _shadow_image(self):
        if not self.elevation or self.theme.dark():
            return None
        img, _pad = _build_shadow(int(round(self.W * self.s)), int(round(self.H * self.s)),
                                  self._radius() * self.s, self.elevation,
                                  self.theme.c(self.theme.bg_token),
                                  pad=self._pad, s=self.s)
        return img

    def fill_bg(self):
        """Background colour to blend a shape rim against (shadow at boundary)."""
        bg = self.theme.c(self.theme.bg_token)
        if self.elevation and not self.theme.dark():
            return edge_bg(self.elevation, bg)
        return bg

    def _radius(self):
        return 4

    def redraw(self):
        """Clear all canvas items, paint the shadow, then the component."""
        self.delete("all")
        drop_images(self)
        if self.elevation and self._host is None:
            img = self._shadow_image()
            if img is not None:
                self._shadow = img
                tk.Canvas.create_image(self, 0, 0, anchor="nw", image=img)
        self._draw()
        self._queue_shadow()

    # ---- shadow host --------------------------------------------------------
    def _on_configure(self, _event):
        self._queue_shadow()

    def _on_destroy(self, _event):
        if self._host is not None:
            self._host.drop(id(self))

    def _queue_shadow(self):
        """Ask the host canvas to repaint this widget's shadow, once per idle.

        Debounced because <Configure> fires in bursts while a layout settles and
        a popup grows; the shadow geometry only has to be right at rest.
        """
        if self._host is None or self._shadow_queued:
            return
        self._shadow_queued = True
        try:
            self.after_idle(self._paint_shadow)
        except tk.TclError:
            self._shadow_queued = False

    def _paint_shadow(self):
        self._shadow_queued = False
        host = self._host
        if host is None:
            return
        key = id(self)
        try:
            if not self.winfo_exists() or not self.winfo_ismapped():
                return
            x, y = self.winfo_x(), self.winfo_y()
        except tk.TclError:
            return
        if self.elevation and not self.theme.dark():
            host.set(key, x, y,
                     int(round(self.W * self.s)), int(round(self.H * self.s)),
                     self._radius() * self.s, self.elevation, s=self.s,
                     bg=self.theme.c(self.theme.bg_token))
        else:
            host.drop(key)

    def set_backdrop(self, color):
        """Match the canvas margin to an overlay drawn behind this widget.

        A rounded panel shows its canvas background through its corners, so a
        dialog over a dimmed page has to use the dimmed surface - otherwise the
        corners read as bright notches around an otherwise dimmed page.
        """
        self._backdrop = color
        try:
            self.configure(bg=color)
        except tk.TclError:
            return
        self.redraw()

    def _theme_changed(self):
        self._sync_pad()
        self.configure(bg=self._backdrop or self.theme.c(self.theme.bg_token),
                       width=int(round(self.W * self.s)) + 2 * self._pad,
                       height=int(round(self.H * self.s)) + 2 * self._pad)
        self.redraw()

    def _draw(self):
        pass

"""Surface services for widgets on a canvas: shadows and a modal backdrop.

A Tk widget is its own X window. Two consequences drive this module:

1. It cannot be transparent. Reserving the shadow margin *inside* a widget
   therefore turns that margin into an opaque square, larger than the control
   and covering its neighbours - which is the "a round control shows a square
   block" defect. So the widget keeps tight bounds and the canvas underneath
   paints the shadow as an image item with real alpha (surface.host).
2. It always paints above its parent canvas' items. A backdrop drawn only on
   the page canvas therefore dims the page but leaves every widget as a bright
   opaque card on top of it. So the backdrop is painted into each canvas the
   page contains (surface.scrim).
"""
import tkinter as tk

from . import elevation as _elevation
from . import png

__all__ = ["host", "scrim", "clear_scrim", "dimmed", "TAG"]

TAG = "mdshadow"
_SCRIM = "mdscrim"
_FLAT = {}


class _Host(object):
    """Shadow items living on one canvas."""

    def __init__(self, canvas):
        self.c = canvas
        self.items = {}
        self.images = {}

    def _alive(self):
        try:
            return bool(self.c.winfo_exists())
        except tk.TclError:
            return False

    def set(self, key, x, y, w, h, radius, level, s=1.0, bg=None):
        """Paint (or move/restyle) the shadow for one widget."""
        if not self._alive():
            return
        w = int(round(w))
        h = int(round(h))
        if w <= 0 or h <= 0:
            self.drop(key)
            return
        img, pad = _elevation.build(w, h, radius, level, bg, s=s)
        if img is None:
            self.drop(key)
            return
        item = self.items.get(key)
        if item is not None:
            try:
                self.c.itemconfigure(item, image=img)
                self.c.coords(item, x - pad, y - pad)
            except tk.TclError:
                item = None
        if item is None:
            item = self.c.create_image(x - pad, y - pad, anchor="nw",
                                       image=img, tags=(TAG,))
            self.items[key] = item
        self.images[key] = img
        # the shadow belongs to the backdrop, not to the content band
        try:
            self.c.tag_lower(item)
            if self.c.find_withtag(_SCRIM):
                self.c.tag_raise(item)
        except tk.TclError:
            pass

    def drop(self, key):
        item = self.items.pop(key, None)
        self.images.pop(key, None)
        if item is not None and self._alive():
            try:
                self.c.delete(item)
            except tk.TclError:
                pass


def host(canvas):
    """Return the shadow host for a canvas, creating it on first use."""
    h = getattr(canvas, "_md_shadow_host", None)
    if h is None:
        h = _Host(canvas)
        canvas._md_shadow_host = h
    return h


def _flat(w, h, fraction):
    """A flat black layer at `fraction` alpha, cached per size."""
    key = (int(w), int(h), round(fraction, 3))
    img = _FLAT.get(key)
    if img is None:
        alpha = int(max(0.0, min(1.0, fraction)) * 255.0 + 0.5)
        buf = bytearray(int(w) * int(h) * 4)
        for i in range(3, len(buf), 4):
            buf[i] = alpha
        img = png.photo(int(w), int(h), buf)
        if len(_FLAT) > 32:
            _FLAT.clear()
        _FLAT[key] = img
    return img


def _walk(w):
    for ch in w.winfo_children():
        yield ch
        for g in _walk(ch):
            yield g


def _paint(canvas, fraction, dismiss):
    w = int(canvas.winfo_width() or canvas.cget("width") or 0)
    h = int(canvas.winfo_height() or canvas.cget("height") or 0)
    if w <= 0 or h <= 0:
        return False
    img = _flat(w, h, fraction)
    try:
        item = canvas.create_image(0, 0, anchor="nw", image=img, tags=(_SCRIM,))
        canvas.tag_raise(item)
    except tk.TclError:
        return False
    canvas._md_scrim_fraction = fraction
    canvas._md_scrim_img = img
    canvas._md_scrim_dismiss = dismiss
    # one dispatcher per canvas; it resolves the callback at click time, because
    # tkinter before 3.13 cannot unbind a single handler - binding per modal would
    # either leak handlers or tear out the widget's own click bindings
    if getattr(canvas, "_md_scrim_bound", False) is not True:
        canvas._md_scrim_bound = True
        try:
            canvas.bind("<Button-1>", _dispatch, add="+")
        except tk.TclError:
            pass
    return True


def _dispatch(event):
    """Route a click on a dimmed surface to the current dismiss callback."""
    cb = getattr(event.widget, "_md_scrim_dismiss", None)
    if cb is not None:
        return cb(event)


def dimmed(color_hex, fraction=0.32):
    """The colour a backdrop leaves behind, for widgets that sit above it.

    A dialog's own canvas shows through its rounded corners, so it has to use
    the dimmed surface rather than the plain one, otherwise the corners read as
    bright notches around an otherwise dimmed page.
    """
    f = max(0.0, min(1.0, float(fraction)))
    r = int(color_hex[1:3], 16)
    g = int(color_hex[3:5], 16)
    b = int(color_hex[5:7], 16)
    return "#%02x%02x%02x" % (int(r * (1.0 - f)), int(g * (1.0 - f)), int(b * (1.0 - f)))


def scrim(canvas, fraction=0.32, dismiss=None):
    """Dim `canvas` and every canvas widget inside it.

    `dismiss` is called when the dimmed surface is clicked, which is what makes
    the overlay behave like a modal instead of a decorated panel. Returns the
    number of surfaces dimmed.
    """
    n = 1 if _paint(canvas, fraction, dismiss) else 0
    for w in _walk(canvas):
        if isinstance(w, tk.Canvas):
            if _paint(w, fraction, dismiss):
                n += 1
    return n


def clear_scrim(canvas):
    """Remove the backdrop from `canvas` and everything inside it."""
    targets = [canvas] + [w for w in _walk(canvas) if isinstance(w, tk.Canvas)]
    for c in targets:
        try:
            c.delete(_SCRIM)
        except tk.TclError:
            continue
        c._md_scrim_img = None
        c._md_scrim_dismiss = None

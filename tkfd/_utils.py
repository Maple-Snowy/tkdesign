"""Low-level drawing helpers. No theme import, so no cycles.

Rounded rectangles and circles are rasterised with a signed distance field
(raster.py) because Tk canvas has no anti-aliasing. The baked image carries a
real alpha channel, so it composites against whatever is actually painted
underneath instead of a guessed background colour: that is what stops a
rounded shape from showing square corners or a dark rim.

Everything here takes dp coordinates. When the canvas carries a device scale
(MW.s), the image is baked at that pixel density and placed through the scaled
create_image, so a 20dp circle becomes a 40px circle at 2x and stays round
instead of looking like an octagon.
"""
import tkinter as tk
import tkinter.font as _tkfont

from . import raster

_font_cache = {}


def text_width(theme, role, text):
    """Pixel width of text at a type role, measured with tkinter."""
    if not text:
        return 0.0
    f = None
    try:
        f = theme_root_font(theme.root, role)
        return f.measure(text) / (theme_root_scale(theme.root))
    except Exception:
        return 14 * 0.62 * len(text)


def theme_root_font(root, role):
    key = (id(root), role)
    f = _font_cache.get(key)
    if f is None:
        from . import tokens
        fam, size, weight = tokens.font(None and None, role) if False else _role_font(root, role)
        f = _tkfont.Font(family=fam, size=size, weight=weight)
        _font_cache[key] = f
    return f


def _role_font(root, role):
    from . import tokens
    size, weight = tokens.TYPE[role]
    fam = tokens._pick_family(root)
    return fam, int(round(size * tokens.SCALE)), weight


def theme_root_scale(root):
    from . import tokens
    return tokens.SCALE or 1.0


def hx(s):
    return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))


def tohex(c):
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(v))) for v in c)


def lerp(a, b, t):
    """Scalar or component-wise (RGB tuple) interpolation."""
    if isinstance(a, (tuple, list)):
        return tuple(x + (y - x) * t for x, y in zip(a, b))
    return a + (b - a) * t


def scale_of(c):
    return getattr(c, "s", 1.0) or 1.0


def _canvas_bg(c):
    try:
        bg = c.cget("bg")
        if isinstance(bg, str) and bg.startswith("#") and len(bg) == 7:
            return bg
    except Exception:
        pass
    return "#F3F3F3"


def _keep(c, img):
    if img is None:
        return
    try:
        c._fd_imgs.append(img)
    except AttributeError:
        c._fd_imgs = [img]


def drop_images(c):
    """Release baked shape images (called on every redraw, else they leak)."""
    try:
        c._fd_imgs = []
    except AttributeError:
        pass


def round_rect(c, x1, y1, x2, y2, r, fill=None, outline=None, width=1, bg=None):
    """Anti-aliased rounded rectangle, drawn as a canvas image at (x1, y1)."""
    w = x2 - x1
    h = y2 - y1
    if w <= 0 or h <= 0:
        return None
    s = scale_of(c)
    img = raster.rrect(w * s, h * s, r * s, fill=fill, outline=outline,
                       ow=max(1, int(round(width * s))), bg=bg or _canvas_bg(c))
    if img is None:
        return None
    _keep(c, img)
    return c.create_image(x1, y1, anchor="nw", image=img)


def oval(c, x1, y1, x2, y2, fill=None, outline=None, width=1, bg=None):
    """Anti-aliased circle/ellipse, drawn as a canvas image."""
    return round_rect(c, x1, y1, x2, y2, min(x2 - x1, y2 - y1) / 2.0,
                      fill=fill, outline=outline, width=width, bg=bg)


def progress_ring(c, x, y, d, stroke, start, span, color, track=None, bg=None):
    """Anti-aliased progress ring at (x, y); start/span in degrees from 12 oclock."""
    s = scale_of(c)
    img = raster.arc_ring(d * s, stroke * s, start, span, color,
                          bg=bg or _canvas_bg(c), track=track)
    if img is None:
        return None
    _keep(c, img)
    return c.create_image(x, y, anchor="nw", image=img)

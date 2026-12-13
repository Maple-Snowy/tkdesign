"""Anti-aliased shape rasteriser (pure stdlib, no Pillow).

Tk's canvas does not anti-alias arcs or ovals on X11, so 18-56dp shapes came out
visibly stepped. This module bakes the shape into a PhotoImage instead:

  * a signed distance field gives exact per-pixel coverage (what a supersampled
    renderer would produce, but O(1) per pixel)
  * the baked image carries a REAL alpha channel (png.py), so every pixel outside
    the silhouette stays transparent and composites against whatever is painted
    underneath. The old code had no alpha, so it premultiplied edge pixels
    against a guessed background colour and left the rest of the image opaque:
    that is what made a round control show a square block in its corners, and
    what drew a dark rim wherever the guess was darker than the real backdrop.
  * coverage becomes alpha, colours are composited in RGBA space, so the shape
    sits correctly on a flat surface, on a shadow, or on another shape

Measured cost: ~0.4ms for 18x18, ~2ms for 52x32, ~4ms for a 48dp ring, plus
zlib for the PNG container. Results are cached per (size, radius, colours).
"""
import math

import tkinter as tk

from . import png

_CACHE = {}
_CACHE_MAX = 600


_INTERP = [None]


def _check_interp():
    """Drop cached images when the Tcl interpreter changes.

    A PhotoImage is owned by the interpreter that created it: reusing one after
    its root was destroyed raises "image ... doesn't exist". Clearing on change
    makes the module safe across multiple Tk roots (tests, screenshot runners).
    """
    root = tk._default_root
    key = id(root.tk) if root is not None else 0
    if _INTERP[0] != key:
        _INTERP[0] = key
        _CACHE.clear()


def _rgb(s):
    return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))


def _sd_round_rect(x, y, w, h, r):
    qx = abs(x - w / 2.0) - (w / 2.0 - r)
    qy = abs(y - h / 2.0) - (h / 2.0 - r)
    ax = qx if qx > 0 else 0.0
    ay = qy if qy > 0 else 0.0
    m = qx if qx > qy else qy
    return math.sqrt(ax * ax + ay * ay) + (m if m < 0 else 0.0) - r


def _cov(d):
    """Coverage from a signed distance: 1 inside, 0 outside, 1px feather."""
    v = 0.5 - d
    return 0.0 if v <= 0.0 else (1.0 if v >= 1.0 else v)


def _extent(w, h, r, y, k):
    """Horizontal x-range of the rounded rect offset outward by k, at row y."""
    w2 = w + 2.0 * k
    h2 = h + 2.0 * k
    if w2 <= 0 or h2 <= 0:
        return None
    r2 = max(0.0, min(r + k, min(w2, h2) / 2.0))
    yy = y + k
    if yy < 0.0 or yy > h2:
        return None          # this row is outside the offset shape entirely
    if r2 > 0 and yy < r2:
        dy = r2 - yy
    elif r2 > 0 and yy > h2 - r2:
        dy = yy - (h2 - r2)
    else:
        dy = 0.0
    inset = (r2 - math.sqrt(max(0.0, r2 * r2 - dy * dy))) if r2 > 0 else 0.0
    return inset - k, (w2 - inset) - k


def _span(w, h, r, y):
    """Horizontal extent the rounded rect can touch at row y (2px AA margin)."""
    yc = y + 0.5
    if r > 0 and yc < r:
        dy = r - yc
    elif r > 0 and yc > h - r:
        dy = yc - (h - r)
    else:
        dy = 0.0
    inset = (r - math.sqrt(max(0.0, r * r - dy * dy))) if r > 0 else 0.0
    lo = int(math.floor(inset)) - 2
    hi = int(math.ceil(w - inset)) + 2
    return (0 if lo < 0 else lo), (w - 1 if hi > w - 1 else hi)


def rrect(w, h, r, fill=None, outline=None, ow=1, bg=None):
    """Rounded rectangle (a circle when r = min(w, h) / 2), as an RGBA image.

    Everything outside the silhouette is transparent, so the caller no longer
    has to know what colour sits underneath. `bg` is accepted for call-site
    compatibility and ignored.
    """
    _check_interp()
    w, h = int(round(w)), int(round(h))
    if w <= 0 or h <= 0:
        return None
    r = min(r, min(w, h) / 2.0)
    key = ("r2", w, h, round(r, 2), fill, outline, ow)
    hit = _CACHE.get(key)
    if hit is not None:
        return hit
    if len(_CACHE) > _CACHE_MAX:
        _CACHE.clear()

    fg = _rgb(fill) if fill else None
    lc = _rgb(outline) if outline else None
    ow = float(ow) if lc is not None else 0.0
    buf = bytearray(w * h * 4)
    stride = w * 4
    for y in range(h):
        lo, hi = _span(w, h, r, y)
        core = _extent(w, h, r, y + 0.5, -1.0)
        if core is not None and core[0] > core[1]:
            core = None
        yy = y + 0.5
        base = y * stride
        for x in range(lo, hi + 1):
            xc = x + 0.5
            if core is not None and core[0] <= xc <= core[1]:
                if fg is None:
                    continue
                o = base + x * 4
                buf[o] = fg[0]
                buf[o + 1] = fg[1]
                buf[o + 2] = fg[2]
                buf[o + 3] = 255
                continue
            d = _sd_round_rect(xc, yy, w, h, r)
            fa = _cov(d) if fg is not None else 0.0
            la = _cov(abs(d) - ow / 2.0) if lc is not None else 0.0
            a = la + fa * (1.0 - la)
            if a <= 0.0039:
                continue
            if la >= 0.999:
                cr, cg, cb = lc
            else:
                fr = fg[0] if fg is not None else 0.0
                fgc = fg[1] if fg is not None else 0.0
                fb = fg[2] if fg is not None else 0.0
                if la <= 0.0:
                    cr, cg, cb = fr, fgc, fb
                else:
                    k = 1.0 / a
                    cr = (lc[0] * la + fr * fa * (1.0 - la)) * k
                    cg = (lc[1] * la + fgc * fa * (1.0 - la)) * k
                    cb = (lc[2] * la + fb * fa * (1.0 - la)) * k
            o = base + x * 4
            buf[o] = int(cr + 0.5)
            buf[o + 1] = int(cg + 0.5)
            buf[o + 2] = int(cb + 0.5)
            buf[o + 3] = int(a * 255.0 + 0.5)
    img = png.photo(w, h, buf)
    _CACHE[key] = img
    return img


def circle(d, fill=None, outline=None, ow=1, bg=None):
    return rrect(d, d, d / 2.0, fill=fill, outline=outline, ow=ow, bg=bg)


def arc_ring(d, stroke, start, span, color, bg=None, track=None):
    """Progress ring. start is degrees clockwise from 12 o'clock; span is the sweep."""
    _check_interp()
    d = int(round(d))
    stroke = float(stroke)
    key = ("a2", d, stroke, round(start, 1), round(span, 1), color, track)
    hit = _CACHE.get(key)
    if hit is not None:
        return hit
    if len(_CACHE) > _CACHE_MAX:
        _CACHE.clear()

    cr = _rgb(color)
    tr = _rgb(track) if track else None
    buf = bytearray(d * d * 4)
    stride = d * 4
    cx = cy = d / 2.0
    mid = d / 2.0 - stroke / 2.0
    a0 = float(start) % 360.0
    span = float(span)
    for y in range(d):
        yy = y + 0.5 - cy
        base = y * stride
        for x in range(d):
            dx = x + 0.5 - cx
            dist = math.sqrt(dx * dx + yy * yy)
            band = _cov(abs(dist - mid) - stroke / 2.0)
            if band <= 0.0039:
                continue
            cw = (math.degrees(math.atan2(yy, dx)) + 90.0) % 360.0
            if ((cw - a0) % 360.0) <= span:
                col = cr
            elif tr is not None:
                col = tr
            else:
                continue
            o = base + x * 4
            buf[o] = col[0]
            buf[o + 1] = col[1]
            buf[o + 2] = col[2]
            buf[o + 3] = int(band * 255.0 + 0.5)
    img = png.photo(d, d, buf)
    _CACHE[key] = img
    return img




def disc(d, color, alpha=1.0, bg=None):
    """Filled circle of diameter d at a constant alpha (a ripple frame).

    A stipple bitmap used to stand in for opacity, which read as a checkerboard
    over a flat surface; a real alpha disc fades cleanly and composites against
    the shape underneath.
    """
    _check_interp()
    d = int(round(d))
    if d <= 0:
        return None
    a = max(0.0, min(1.0, float(alpha)))
    key = ("d2", d, round(a, 3), color)
    hit = _CACHE.get(key)
    if hit is not None:
        return hit
    if len(_CACHE) > _CACHE_MAX:
        _CACHE.clear()
    c = _rgb(color)
    r = d / 2.0
    buf = bytearray(d * d * 4)
    stride = d * 4
    for y in range(d):
        yy = y + 0.5 - r
        base = y * stride
        for x in range(d):
            xx = x + 0.5 - r
            dist = math.sqrt(xx * xx + yy * yy)
            cov = _cov(dist - r + 0.5)
            if cov <= 0.0039:
                continue
            o = base + x * 4
            buf[o] = c[0]
            buf[o + 1] = c[1]
            buf[o + 2] = c[2]
            buf[o + 3] = int(a * cov * 255.0 + 0.5)
    img = png.photo(d, d, buf)
    _CACHE[key] = img
    return img

def clear_cache():
    _CACHE.clear()

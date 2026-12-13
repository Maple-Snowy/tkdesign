"""Anti-aliased shape rasteriser (pure stdlib, no Pillow).

Tk's canvas does not anti-alias arcs or ovals on X11, so 18-56dp shapes came out
visibly stepped. This module bakes the shape into a PhotoImage instead:

  * a signed distance field gives exact per-pixel coverage (what a supersampled
    renderer would produce, but O(1) per pixel)
  * only pixels the shape actually covers are written; everything else stays
    TRANSPARENT, so a shape sitting on a shadow does not punch a square hole in
    it (PhotoImage has no alpha channel, only on/off, so writing background
    pixels is what produced the square corners)
  * covered pixels are premultiplied against the known background colour
  * colours come from a 64-step LUT per (foreground, background) pair

Measured cost: ~0.3ms for 18x18, ~1.5ms for 52x32, ~3ms for a 48dp ring.
"""
import math

import tkinter as tk

_CACHE = {}
_CACHE_MAX = 600
_LUT_N = 64
_LUT = {}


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
        _LUT.clear()


def _rgb(s):
    return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))


def _hex(c):
    return "#%02x%02x%02x" % c


def _lut(fg_hex, bg_hex):
    """64 pre-mixed colours for a (foreground, background) pair."""
    key = (fg_hex, bg_hex)
    t = _LUT.get(key)
    if t is None:
        fg = _rgb(fg_hex)
        bg = _rgb(bg_hex)
        t = [_hex(tuple(int(bg[i] + (fg[i] - bg[i]) * (k / (_LUT_N - 1)) + 0.5)
                        for i in range(3))) for k in range(_LUT_N)]
        if len(_LUT) > 256:
            _LUT.clear()
        _LUT[key] = t
    return t


def _idx(a):
    k = int(a * (_LUT_N - 1) + 0.5)
    return 0 if k < 0 else (_LUT_N - 1 if k >= _LUT_N else k)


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


def rrect(w, h, r, fill=None, outline=None, ow=1, bg="#F3F3F3"):
    """Rounded rectangle (a circle when r = min(w, h) / 2).

    Pixels outside the shape stay transparent; edge pixels are blended toward
    the bg colour, which must be whatever is actually visible underneath.
    """
    _check_interp()
    w, h = int(round(w)), int(round(h))
    if w <= 0 or h <= 0:
        return None
    r = min(r, min(w, h) / 2.0)
    key = ("r", w, h, round(r, 2), fill, outline, ow, bg)
    hit = _CACHE.get(key)
    if hit is not None:
        return hit
    if len(_CACHE) > _CACHE_MAX:
        _CACHE.clear()

    fill_lut = _lut(fill, bg) if fill else None
    line_lut = _lut(outline, bg) if outline else None
    ow = float(ow) if outline else 0.0
    img = tk.PhotoImage(width=w, height=h)

    solid = fill_lut[_LUT_N - 1] if fill_lut is not None else None
    for y in range(h):
        lo, hi = _span(w, h, r, y)
        core = _extent(w, h, r, y + 0.5, -1.0)
        yy = y + 0.5
        runs = []
        cur = []
        cur_start = None
        for x in range(lo, hi + 1):
            xc = x + 0.5
            if core is not None and core[0] <= xc <= core[1]:
                col = solid
            else:
                d = _sd_round_rect(xc, yy, w, h, r)
                col = None
                if line_lut is not None and ow > 0:
                    a = _cov(abs(d) - ow / 2.0)
                    if a > 1e-4:
                        col = line_lut[_idx(a) or 1]
                if col is None and fill_lut is not None:
                    a = _cov(d)
                    if a > 1e-4:
                        col = fill_lut[_idx(a) or 1]
            if col is None:
                if cur:
                    runs.append((cur_start, cur))
                    cur, cur_start = [], None
            else:
                if not cur:
                    cur_start = x
                cur.append(col)
        if cur:
            runs.append((cur_start, cur))
        for xs, cs in runs:
            img.put("{" + " ".join(cs) + "}", to=(xs, y))
    _CACHE[key] = img
    return img


def circle(d, fill=None, outline=None, ow=1, bg="#F3F3F3"):
    return rrect(d, d, d / 2.0, fill=fill, outline=outline, ow=ow, bg=bg)


def arc_ring(d, stroke, start, span, color, bg="#F3F3F3", track=None):
    """Progress ring. start is degrees clockwise from 12 o'clock; span is the sweep."""
    _check_interp()
    d = int(round(d))
    stroke = float(stroke)
    key = ("a", d, stroke, round(start, 1), round(span, 1), color, bg, track)
    hit = _CACHE.get(key)
    if hit is not None:
        return hit
    if len(_CACHE) > _CACHE_MAX:
        _CACHE.clear()

    color_lut = _lut(color, bg)
    track_lut = _lut(track, bg) if track else None
    cx = cy = d / 2.0
    mid = d / 2.0 - stroke / 2.0
    img = tk.PhotoImage(width=d, height=d)
    a0 = float(start) % 360.0
    span = float(span)

    for y in range(d):
        yy = y + 0.5 - cy
        runs = []
        cur_start = None
        cur = []
        for x in range(d):
            dx = x + 0.5 - cx
            dist = math.sqrt(dx * dx + yy * yy)
            band = _cov(abs(dist - mid) - stroke / 2.0)
            col = None
            if band > 1e-4:
                cw = (math.degrees(math.atan2(yy, dx)) + 90.0) % 360.0
                if ((cw - a0) % 360.0) <= span:
                    col = color_lut[_idx(band)]
                elif track_lut is not None:
                    col = track_lut[_idx(band)]
            if col is None:
                if cur:
                    runs.append((cur_start, cur))
                    cur, cur_start = [], None
            else:
                if not cur:
                    cur_start = x
                cur.append(col)
        if cur:
            runs.append((cur_start, cur))
        for xs, cs in runs:
            img.put("{" + " ".join(cs) + "}", to=(xs, y))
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
    _LUT.clear()
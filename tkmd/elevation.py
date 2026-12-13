"""MD3 elevation: real soft shadows, zero third-party dependencies.

Tk canvas items cannot blur, but a PhotoImage allows per-pixel writes and a
canvas image with alpha composites against whatever is painted beneath it,
so a shadow can be baked:

  1. signed distance field of the rounded rect
  2. erf() soft edge - mathematically the same gaussian falloff a blur would
     produce, but O(1) per pixel instead of a convolution pass
  3. written as black in an alpha channel only - the shadow has no colour of its
     own, so it lands correctly on a surface, on a card, or on a scrim

Official MD3 shadow (md.sys.elevation, material-web _elevation.scss):
two box-shadow layers per level.
  key     - directional, opacity 30%
  ambient - diffuse,    opacity 15%
with the exact y/blur/spread values below (px at 1x, scaled by SCALE).
In the dark scheme MD3 expresses elevation with tonal surface containers
instead of shadows, so the renderer returns no shadow there.

Built once per (size, radius, level, surface colour, scale) and cached, so
the cost is paid at creation / theme switch, never per frame.
"""
import math
import tkinter as tk

from . import png

# level -> ((key dy, key blur, key spread, key opacity),
#           (amb dy, amb blur, amb spread, amb opacity))
# Blur is the CSS blur radius; the gaussian sigma used by the erf model is
# blur / 2. All values are px at 1x scale.
LEVELS = {
    0: None,
    1: ((1, 2, 0, 0.30), (1, 3, 1, 0.15)),
    2: ((1, 2, 0, 0.30), (2, 6, 2, 0.15)),
    3: ((1, 3, 0, 0.30), (4, 8, 3, 0.15)),
    4: ((2, 3, 0, 0.30), (6, 10, 4, 0.15)),
    5: ((4, 4, 0, 0.30), (8, 12, 6, 0.15)),
}

_ERF = [math.erf((i - 256) / 64.0) for i in range(513)]
_MIX_N = 256
_T_MAX = 4.0   # erf table spans t in [-4, 4] (t = distance / (sigma*sqrt2))
_REACH = 4.0 * math.sqrt(2.0)   # distance in sigma units where alpha ~ 0
_cache = {}


def _layer_alpha(d, sigma, spread, opacity):
    """Alpha of one shadow layer at pixel distance d from the shape edge.

    d is the signed distance of the pixel from the *original* shape
    (negative inside). A layer with spread s is the shape grown outward by s,
    so its own sdf is d + s.
    """
    t = (d + spread) / (sigma * math.sqrt(2.0))
    if t <= -_T_MAX:
        return opacity
    if t >= _T_MAX:
        return 0.0
    return 0.5 * (1.0 - _ERF[int((t + _T_MAX) * 64.0)]) * opacity


def edge_bg(level, surface_hex):
    """Colour a shape rim blends against: surface composited with the shadow

    that sits exactly at the shape boundary. With the official key shadow the
    boundary already carries ~15% black (half of its 30% peak), so blending
    the anti-aliased rim against the bare surface would read as a light halo.
    """
    L = LEVELS.get(level)
    if not L:
        return surface_hex
    a = 0.0
    for dy, blur, spread, opacity in L:
        sigma = blur / 2.0
        a = a + _layer_alpha(0.0, sigma, spread, opacity) * (1.0 - a)
    if a <= 0.004:
        return surface_hex
    return mix(surface_hex, "#000000", a)


def mix(a_hex, b_hex, t):
    a, b = _rgb(a_hex), _rgb(b_hex)
    return "#%02x%02x%02x" % tuple(int(a[i] + (b[i] - a[i]) * t + 0.5) for i in range(3))


def pad_for(level):
    """Canvas margin (dp at 1x) that fully contains the shadow at `level`."""
    L = LEVELS.get(level)
    if not L:
        return 0
    pad = 0
    for dy, blur, spread, opacity in L:
        reach = spread + _REACH * (blur / 2.0) + abs(dy)
        pad = max(pad, reach)
    return int(math.ceil(pad)) + 1


def _sdf(x, y, w, h, r):
    qx = abs(x - w / 2) - (w / 2 - r)
    qy = abs(y - h / 2) - (h / 2 - r)
    ax = qx if qx > 0 else 0.0
    ay = qy if qy > 0 else 0.0
    m = qx if qx > qy else qy
    return math.sqrt(ax * ax + ay * ay) + (m if m < 0 else 0.0) - r


def _rgb(hexstr):
    return (int(hexstr[1:3], 16), int(hexstr[3:5], 16), int(hexstr[5:7], 16))


_INTERP = [None]


def _check_interp():
    root = tk._default_root
    key = id(root.tk) if root is not None else 0
    if _INTERP[0] != key:
        _INTERP[0] = key
        _cache.clear()


def _extent(w, h, r, y, k):
    """Horizontal x-range of the rounded rect offset outward by k, at row y.

    Offset curves of a rounded rect are just rounded rects with grown/shrunk
    extents, so the constant regions of a shadow can be found analytically
    instead of being evaluated per pixel.
    """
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


def build(w, h, radius, level, bg_hex=None, pad=None, s=1.0):
    """Return (PhotoImage, pad) for a w x h rounded box at the given level.

    The image is black in an alpha channel only: the shadow colour never has to
    be guessed, because a canvas image with alpha composites against whatever is
    really painted underneath - page surface, another shape, or a scrim.
    w/h/radius are device px; s is the device scale so the level parameters
    (authored in dp) grow with the rest of the widget. `bg_hex` is accepted for
    call-site compatibility and ignored.
    """
    _check_interp()
    L = LEVELS.get(level, None)
    if not L:
        return None, 0
    if pad is None:
        pad = int(math.ceil(pad_for(level) * s)) + 1
    key = ("a", w, h, radius, level, pad, s)
    hit = _cache.get(key)
    if hit is not None:
        return hit
    # scale the dp level parameters to device px
    layers = []
    for dy, blur, spread, opacity in L:
        sigma = blur / 2.0 * s
        if sigma <= 0:
            continue
        layers.append((dy * s, sigma, spread * s, opacity))
    if not layers:
        return None, 0
    W, H = w + 2 * pad, h + 2 * pad
    # per-layer row geometry: transition band and constant core, in shape coords
    band = [(_REACH * sigma + spread) for _, sigma, spread, _ in layers]
    # composite alpha where every layer is already at full strength
    core_a = 1.0
    for _, _, _, opacity in layers:
        core_a *= (1.0 - opacity)
    core_a = 1.0 - core_a
    buf = bytearray(W * H * 4)
    stride = W * 4
    sqrt2 = math.sqrt(2.0)
    for py in range(H):
        yy_local = py + 0.5 - pad
        # union of active extents / intersection of constant cores over layers
        lo_x, hi_x = None, None
        core = None
        for (dy, sigma, spread, opacity), b in zip(layers, band):
            outer = _extent(w, h, radius, yy_local, b)
            if outer is not None:
                if lo_x is None or outer[0] < lo_x:
                    lo_x = outer[0]
                if hi_x is None or outer[1] > hi_x:
                    hi_x = outer[1]
            cr = _extent(w, h, radius, yy_local, -(b + abs(dy)))
            if cr is None:
                core = None
            elif core is None:
                core = cr
            else:
                core = (max(core[0], cr[0]), min(core[1], cr[1]))
        if hi_x is None:
            continue
        if core is not None and core[0] > core[1]:
            core = None
        lo = int(math.floor(lo_x + pad)) - 1
        hi = int(math.ceil(hi_x + pad)) + 1
        lo = 0 if lo < 0 else lo
        hi = W - 1 if hi > W - 1 else hi
        base = py * stride
        for px in range(lo, hi + 1):
            x = px + 0.5 - pad
            if core is not None and core[0] <= x <= core[1]:
                a = core_a
            else:
                a = 0.0
                for dy, sigma, spread, opacity in layers:
                    d = _sdf(x, py + 0.5 - pad - dy, w, h, radius)
                    t = (d + spread) / (sigma * sqrt2)
                    if t <= -_T_MAX:
                        al = opacity
                    elif t >= _T_MAX:
                        al = 0.0
                    else:
                        al = 0.5 * (1.0 - _ERF[int((t + _T_MAX) * 64.0)]) * opacity
                    a = a + al * (1.0 - a)
            if a <= 0.0039:
                continue
            buf[base + px * 4 + 3] = int(a * 255.0 + 0.5)
    img = png.photo(W, H, buf)
    _cache[key] = (img, pad)
    return img, pad

def clear_cache():
    _cache.clear()

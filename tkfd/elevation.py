"""WinUI 3 drop shadows (the official DropShadowRecipe), zero dependencies.

Tk canvas items cannot blur, but a PhotoImage allows per-pixel writes and a
canvas image with alpha composites against whatever is painted beneath it,
so a shadow can be baked:

  1. signed distance field of the rounded rect
  2. erf() soft edge - mathematically the same gaussian falloff a blur would
     produce, but O(1) per pixel instead of a convolution pass
  3. written as black in an alpha channel only - the shadow has no colour of its
     own, so it lands correctly on a surface, on a card, or on a scrim

The recipe is the one WinUI 3 uses for every DropShadowEffect
(dxaml/xcp/components/graphics/inc/DropShadowRecipe.h):

  elevation < 2        no shadow
  2 <= elevation <= 16 one directional layer:
                         offset  = (0, elevation * 0.5)
                         radius  = elevation
                         opacity = light min(0.06 + elevation/100, 0.14), dark 0.26
  elevation > 16       ambient layer:    offset (0, 2),  radius elevation / 3,
                                         opacity light 0.15 / dark 0.37
                         + directional layer: offset (0, elevation*0.5),
                                         radius elevation,
                                         opacity light 0.19 / dark 0.37

Unlike MD3, WinUI draws shadows in the dark scheme too (with the higher
dark opacities) - surfaces there are tonal but layered content still casts.

Built once per (size, radius, elevation, surface colour, scale) and cached.
"""
import math
import tkinter as tk

from . import png

_ERF = [math.erf((i - 256) / 64.0) for i in range(513)]
_MIX_N = 256
_T_MAX = 4.0   # erf table spans t in [-4, 4] (t = distance / (sigma*sqrt2))
_REACH = 4.0 * math.sqrt(2.0)   # distance in sigma units where alpha ~ 0
_cache = {}


def recipe(elevation, dark):
    """Return the WinUI shadow layers for an elevation value.

    Each layer is (dy, blur, spread, opacity); blur is the WinUI Radius and
    the gaussian sigma used by the erf model is blur / 2. Values are dp at
    1x scale.
    """
    e = float(elevation)
    if e < 2:
        return []
    if e <= 16:
        op = 0.26 if dark else min(0.06 + e / 100.0, 0.14)
        return [(e * 0.5, e, 0, op)]
    amb, dr = (0.37, 0.37) if dark else (0.15, 0.19)
    return [(2.0, e / 3.0, 0, amb), (e * 0.5, e, 0, dr)]


def _layer_alpha(d, sigma, spread, opacity):
    """Alpha of one shadow layer at pixel distance d from the shape edge."""
    t = (d + spread) / (sigma * math.sqrt(2.0))
    if t <= -_T_MAX:
        return opacity
    if t >= _T_MAX:
        return 0.0
    return 0.5 * (1.0 - _ERF[int((t + _T_MAX) * 64.0)]) * opacity


def mix(a_hex, b_hex, t):
    a, b = _rgb(a_hex), _rgb(b_hex)
    return "#%02x%02x%02x" % tuple(int(a[i] + (b[i] - a[i]) * t + 0.5) for i in range(3))


def edge_bg(elevation, surface_hex):
    """Colour a shape rim blends against: surface composited with the shadow

    that sits exactly at the shape boundary.
    """
    layers = recipe(elevation, dark=surface_hex.startswith(("#1", "#2", "#0")))
    a = 0.0
    for dy, blur, spread, opacity in layers:
        sigma = blur / 2.0
        a = a + _layer_alpha(0.0, sigma, spread, opacity) * (1.0 - a)
    if a <= 0.004:
        return surface_hex
    return mix(surface_hex, "#000000", a)


def pad_for(elevation):
    """Canvas margin (px at 1x) that fully contains the shadow."""
    layers = recipe(elevation, dark=False)
    pad = 0
    for dy, blur, spread, opacity in layers:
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
    """Horizontal x-range of the rounded rect offset outward by k, at row y."""
    w2 = w + 2.0 * k
    h2 = h + 2.0 * k
    if w2 <= 0 or h2 <= 0:
        return None
    r2 = max(0.0, min(r + k, min(w2, h2) / 2.0))
    yy = y + k
    if yy < 0.0 or yy > h2:
        return None
    if r2 > 0 and yy < r2:
        dy = r2 - yy
    elif r2 > 0 and yy > h2 - r2:
        dy = yy - (h2 - r2)
    else:
        dy = 0.0
    inset = (r2 - math.sqrt(max(0.0, r2 * r2 - dy * dy))) if r2 > 0 else 0.0
    return inset - k, (w2 - inset) - k


def build(w, h, radius, elevation, bg_hex, dark, pad=None, s=1.0):
    """Return (PhotoImage, pad) for a w x h rounded box at the given elevation.

    The image is black in an alpha channel only: the shadow colour never has to
    be guessed, because a canvas image with alpha composites against whatever is
    really painted underneath. w/h/radius are device px; s is the device scale
    so the recipe values (authored in dp) grow with the rest of the widget.
    `bg_hex` is accepted for call-site compatibility and ignored.
    """
    _check_interp()
    w, h = int(round(w)), int(round(h))
    radius = int(round(radius))
    layers = recipe(elevation, dark)
    if not layers:
        return None, 0
    elev_key = round(float(elevation) * 4) / 4
    if pad is None:
        pad = int(math.ceil(pad_for(elev_key) * s)) + 1
    key = ("a", w, h, radius, elev_key, dark, pad, s)
    hit = _cache.get(key)
    if hit is not None:
        return hit
    layers = [(dy * s, blur / 2.0 * s, spread * s, opacity)
              for dy, blur, spread, opacity in layers if blur / 2.0 * s > 0]
    if not layers:
        return None, 0
    W, H = w + 2 * pad, h + 2 * pad
    band = [(_REACH * sigma + spread) for _, sigma, spread, _ in layers]
    core_a = 1.0
    for _, _, _, opacity in layers:
        core_a *= (1.0 - opacity)
    core_a = 1.0 - core_a
    buf = bytearray(W * H * 4)
    stride = W * 4
    sqrt2 = math.sqrt(2.0)
    for py in range(H):
        yy_local = py + 0.5 - pad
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

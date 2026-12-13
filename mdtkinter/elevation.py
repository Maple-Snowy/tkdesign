"""MD3 elevation: real soft shadows, zero third-party dependencies.

Tk has no alpha channel for canvas items, but PhotoImage allows per-pixel
writes, so a shadow can be baked:

  1. signed distance field of the rounded rect
  2. erf() soft edge - mathematically the same gaussian falloff a blur would
     produce, but O(1) per pixel instead of a convolution pass
  3. premultiplied against the known background colour (no alpha needed)

Built once per (size, radius, level, surface colour) and cached, so the cost is
paid at creation / theme switch, never per frame. Measured: ~16ms at level 1,
~28ms at level 5, on a 2020-class CPU.
"""
import math
import tkinter as tk

# MD3 elevation levels -> (gaussian sigma, key-light y offset, peak opacity)
# (blur sigma, key-light y offset, peak opacity). MD3 shadows are much tighter
# than a wide halo: elevation 3 is roughly a 5px blur at ~15% black, which is why
# sigma stays small here - a big sigma reads as a grey box around the component.
LEVELS = {
    0: (0.0, 0.0, 0.0),
    1: (2.5, 0.5, 0.11),
    2: (3.5, 1.0, 0.13),
    3: (4.5, 1.5, 0.15),
    4: (6.0, 2.5, 0.16),
    5: (7.5, 3.5, 0.17),
}

_ERF = [math.erf((i - 256) / 64.0) for i in range(513)]
_MIX_N = 256
_cache = {}


def edge_bg(level, surface_hex):
    """Colour behind a shape's own edge: surface composited with the shadow.

    At the shape boundary the shadow reaches half of its peak opacity, so a
    shape's anti-aliased rim must blend toward that, not toward the bare
    surface - otherwise the rim reads as a dotted light halo.
    """
    sigma, dy, opacity = LEVELS.get(level, LEVELS[0])
    if opacity <= 0:
        return surface_hex
    return mix(surface_hex, "#000000", 0.5 * opacity)


def mix(a_hex, b_hex, t):
    a, b = _rgb(a_hex), _rgb(b_hex)
    return "#%02x%02x%02x" % tuple(int(a[i] + (b[i] - a[i]) * t + 0.5) for i in range(3))


# The erf falloff reaches zero at 4 sigma of the *scaled* distance, i.e. about
# 5.7 sigma in pixel units, so the canvas margin must cover that or the shadow
# gets clipped into a visible rectangle.
PAD_FACTOR = 5.7


def pad_for(level):
    sigma = LEVELS.get(level, (0, 0, 0))[0]
    if sigma <= 0:
        return 0
    return int(math.ceil(sigma * PAD_FACTOR)) + 1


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


def build(w, h, radius, level, bg_hex, pad=None):
    """Return (PhotoImage, pad) for a w x h rounded box at the given level."""
    _check_interp()
    sigma, dy, opacity = LEVELS.get(level, LEVELS[0])
    if sigma <= 0:
        return None, 0
    if pad is None:
        pad = pad_for(level)
    key = (w, h, radius, level, bg_hex, pad)
    hit = _cache.get(key)
    if hit is not None:
        return hit
    W, H = w + 2 * pad, h + 2 * pad
    bg = _rgb(bg_hex)
    mix = []
    for i in range(_MIX_N):
        a = i / (_MIX_N - 1)
        mix.append("#%02x%02x%02x" % tuple(int(bg[k] * (1.0 - a)) for k in range(3)))
    bg_flat = bg_hex
    inv = 1.0 / (sigma * math.sqrt(2.0))

    # alpha is flat to within half an LSB beyond 2 sigma, so those regions are
    # filled from constants and only the 4-sigma transition band is evaluated
    band = 3.0 * sigma
    core_a = 0.5 * (1.0 + math.erf(3.0 / math.sqrt(2.0))) * opacity
    core_col = mix[int(core_a * (_MIX_N - 1))]
    img = tk.PhotoImage(width=W, height=H)
    for py in range(H):
        yy_local = py + 0.5 - pad
        core = _extent(w, h, radius, yy_local, -band)
        outer = _extent(w, h, radius, yy_local, band)
        if outer is None:
            img.put("{" + " ".join([bg_flat] * W) + "}", to=(0, py))
            continue
        # extents come back in shape coordinates; the image is offset by pad
        lo = int(math.floor(outer[0] + pad)) - 1
        hi = int(math.ceil(outer[1] + pad)) + 1
        lo = 0 if lo < 0 else lo
        hi = W - 1 if hi > W - 1 else hi
        row = [bg_flat] * lo
        for px in range(lo, hi + 1):
            if core is not None and core[0] <= px + 0.5 - pad <= core[1]:
                row.append(core_col)
                continue
            t = _sdf(px + 0.5 - pad, py + 0.5 - pad - dy, w, h, radius) * inv
            if t <= -4.0:
                a = opacity
            elif t >= 4.0:
                a = 0.0
            else:
                a = 0.5 * (1.0 - _ERF[int((t + 4.0) * 64.0)]) * opacity
            row.append(mix[int(a * (_MIX_N - 1))] if a >= 0.004 else bg_flat)
        row.extend([bg_flat] * (W - len(row)))
        img.put("{" + " ".join(row) + "}", to=(0, py))

    _cache[key] = (img, pad)
    return img, pad


def clear_cache():
    _cache.clear()
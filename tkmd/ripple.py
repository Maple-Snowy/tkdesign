"""MD3 ripple: the signature touch feedback, as an expanding fading disc.

Opacity comes from a real alpha disc (raster.disc) rather than stipple bitmaps.
A stipple reads as a checkerboard over a flat surface, and its square of
coverage is what made a round control look like it had square corners the
moment it was pressed. The disc is clipped by the widget, which matches MD3: a
ripple is confined to the component outline.

Pure stdlib, no bitmaps to bundle.
"""
from . import raster
from .motion import cubic_bezier

_RIPPLE_EASE = cubic_bezier(0.05, 0.7, 0.1, 1.0)
RIPPLE_ALPHA = 0.12          # MD3 pressed state layer


def ripple(canvas, x, y, color, max_r=64, duration=450, tag="ripple"):
    """Start a ripple centred at (x, y); it removes itself when finished."""
    import time
    try:
        s = float(getattr(canvas, "s", 1.0) or 1.0)
    except (TypeError, ValueError):
        s = 1.0
    start = time.monotonic() * 1000.0
    img = raster.disc(max(2, int(2 * s)), color, RIPPLE_ALPHA)
    if img is None:
        return None
    item = canvas.create_image(x, y, anchor="center", image=img, tags=tag)
    keep = getattr(canvas, "_md_ripple_imgs", None)
    if keep is None:
        keep = canvas._md_ripple_imgs = []
    keep.append(img)
    # keep the ripple above the shape fills but below the label/last drawn item
    items = canvas.find_all()
    if len(items) > 1:
        try:
            canvas.tag_lower(item, items[-1])
        except Exception:
            pass

    def frame():
        p = (time.monotonic() * 1000.0 - start) / float(duration)
        if p >= 1.0:
            canvas.delete(item)
            try:
                keep.remove(img)
            except ValueError:
                pass
            return
        r = max_r * _RIPPLE_EASE(p)
        d = max(2, int(round(2.0 * r * s)))
        # hold the state layer while the disc expands, then fade it out
        a = RIPPLE_ALPHA if p < 0.55 else RIPPLE_ALPHA * (1.0 - (p - 0.55) / 0.45)
        im = raster.disc(d, color, a)
        if im is not None:
            keep.append(im)
            canvas.itemconfigure(item, image=im)
            del keep[:-8]                      # only the newest frames must live on
        canvas.after(16, frame)

    canvas.after(8, frame)
    return item

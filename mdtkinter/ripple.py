"""MD3 ripple: the signature touch feedback, drawn as an expanding fading circle.

Tk canvas has no alpha, so opacity is approximated with stipple bitmaps
(gray50 -> gray25 -> gray12), which reads as a fade on any background.
Pure stdlib, no bitmaps to bundle.
"""
from .motion import EASE, cubic_bezier

_RIPPLE_EASE = cubic_bezier(0.05, 0.7, 0.1, 1.0)
_STIPPLES = ["gray50", "gray25", "gray12", "gray12"]


def ripple(canvas, x, y, color, max_r=64, duration=450, tag="ripple"):
    """Start a ripple centred at (x, y); it removes itself when finished."""
    import time
    start = time.monotonic() * 1000.0
    item = canvas.create_oval(x, y, x, y, fill=color, outline="", tags=tag)
    # keep the ripple above the shape fills but below the label/last drawn item
    items = canvas.find_all()
    if len(items) > 1:
        try:
            canvas.tag_lower(item, items[-1])
        except Exception:
            pass

    def frame():
        p = (time.monotonic() * 1000.0 - start) / duration
        if p >= 1.0:
            canvas.delete(item)
            return
        r = max_r * _RIPPLE_EASE(p)
        canvas.coords(item, x - r, y - r, x + r, y + r)
        idx = min(len(_STIPPLES) - 1, int(p * len(_STIPPLES)))
        canvas.itemconfigure(item, stipple=_STIPPLES[idx])
        canvas.after(16, frame)

    canvas.after(8, frame)
    return item

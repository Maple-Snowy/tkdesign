"""MD3 motion: cubic-bezier easing curves + a Tk after()-driven tween engine.

Durations and easing come from the Material Design 3 motion tokens:
  short4 = 200ms, medium1 = 250ms
  standard / emphasized = cubic-bezier(0.2, 0, 0, 1)
  emphasized-decelerate = cubic-bezier(0.05, 0.7, 0.1, 1)
  emphasized-accelerate = cubic-bezier(0.3, 0, 0.8, 0.15)
  linear = (0, 0, 1, 1)
"""

_PT = {
    "standard": (0.2, 0.0, 0.0, 1.0),
    "emphasized": (0.2, 0.0, 0.0, 1.0),
    "emphasized_decelerate": (0.05, 0.7, 0.1, 1.0),
    "emphasized_accelerate": (0.3, 0.0, 0.8, 0.15),
    "emphasized_emphasized": (0.2, 0.0, 0.0, 1.0),
    "linear": (0.0, 0.0, 1.0, 1.0),
}

DURATION = {"short2": 150, "short4": 200, "medium1": 250, "medium2": 300, "long1": 400}


def _bez(t, a, b):
    return 3 * a * t * (1 - t) ** 2 + 3 * b * t * t * (1 - t) + t ** 3


def cubic_bezier(x1, y1, x2, y2):
    """Return f(time) -> eased value in [0,1] for time in [0,1] (solve x(t)=time)."""
    def solve(p):
        t = p
        for _ in range(6):
            x = _bez(t, x1, x2) - p
            dx = 3 * x1 * (1 - t) ** 2 + 6 * (x2 - x1) * t * (1 - t) + 3 * (1 - x2) * t ** 2
            if abs(dx) < 1e-6:
                break
            t = min(1.0, max(0.0, t - x / dx))
        lo, hi = 0.0, 1.0
        if abs(_bez(t, x1, x2) - p) > 1e-3:
            for _ in range(40):
                mid = (lo + hi) / 2
                if _bez(mid, x1, x2) < p:
                    lo = mid
                else:
                    hi = mid
            t = (lo + hi) / 2
        return t

    def f(p):
        if p <= 0:
            return 0.0
        if p >= 1:
            return 1.0
        return _bez(solve(p), y1, y2)
    return f


EASE = {name: cubic_bezier(*pts) for name, pts in _PT.items()}


def lerp(a, b, e):
    return a + (b - a) * e


def rgb_lerp(a, b, e):
    return tuple(int(x + (y - x) * e) for x, y in zip(a, b))


class Tween:
    """Drive on_frame(eased_p) each Tk frame until duration elapses."""
    FRAME_MS = 16

    def __init__(self, canvas):
        self.canvas = canvas
        self._id = None

    def start(self, on_frame, duration=DURATION["short4"], ease=EASE["standard"], on_done=None):
        import time
        self.stop()
        start = time.monotonic() * 1000.0

        def step():
            p = (time.monotonic() * 1000.0 - start) / duration
            if p >= 1:
                on_frame(1.0)
                self._id = None
                if on_done:
                    on_done()
                return
            on_frame(ease(p))
            self._id = self.canvas.after(self.FRAME_MS, step)
        self._id = self.canvas.after(self.FRAME_MS, step)

    def stop(self):
        if self._id is not None:
            try:
                self.canvas.after_cancel(self._id)
            except Exception:
                pass
            self._id = None

"""Fluent (WinUI 3) motion: durations, easing curves and a Tk after()-driven
tween engine.

Values from the WinUI 3 framework:
  * BrushTransition (control fill state change)      83 ms   (Button XAML)
  * standard state animation (glyph pop, knob slide) 133 ms
  * focus visual                                     100 ms
  * ProgressBar indeterminate cycle                  2000 ms,
    spline keyframes (0.4, 0.0, 0.6, 1.0)            (ProgressBar.xaml)
  * ProgressRing indeterminate cycle                 1000 ms

The Fluent 2 standard easing curve used by the WinUI 3 XAML transitions is
cubic-bezier(0.1, 0.9, 0.2, 1.0).
"""

_PT = {
    "standard": (0.1, 0.9, 0.2, 1.0),
    "decelerate": (0.0, 0.0, 0.2, 1.0),
    "accelerate": (0.8, 0.0, 1.0, 0.6),
    "emphasized": (0.1, 0.9, 0.2, 1.0),
    "linear": (0.0, 0.0, 1.0, 1.0),
    # the exact spline WinUI uses for the ProgressBar indeterminate segments
    "progress": (0.4, 0.0, 0.6, 1.0),
}

# Official Fluent 2 duration scale (ms).
DURATION = {
    "brush": 83,
    "fast1": 67,
    "fast2": 83,
    "fast3": 100,
    "standard": 133,
    "slow1": 167,
    "slow2": 200,
    "slow3": 250,
    "slow4": 300,
    "very_slow1": 400,
    "very_slow2": 500,
    "very_slow3": 700,
    "progress_ring": 1000,
    "progress_bar": 2000,
}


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
    return tuple(int(x + (y - x) * e + 0.5) for x, y in zip(a, b))


class Tween:
    """Drive on_frame(eased_p) each Tk frame until duration elapses."""
    FRAME_MS = 16

    def __init__(self, canvas):
        self.canvas = canvas
        self._id = None

    def start(self, on_frame, duration=DURATION["standard"], ease=EASE["standard"], on_done=None):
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

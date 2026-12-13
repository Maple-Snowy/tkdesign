"""ProgressBar and ProgressRing - the WinUI 3 progress controls.

ProgressBar (official, ProgressBar.xaml + ProgressBar.cpp):
  * 4 px tall, fully rounded; track ControlFillColorDefault,
    indicator AccentFillColorDefault
  * determinate value changes ease over 167 ms
  * indeterminate: two segments on a 2000 ms cycle (RepeatBehavior Forever):
      segment 1: 40% of the width, start -100%, spline (0.4, 0.0, 0.6, 1.0)
                 to +100% over 1.5 s, hold 0.5 s
      segment 2: 100% of the width, start -150%, hold 0.75 s, then spline
                 to +100% over 1.25 s

ProgressRing:
  * 4 px stroke (ProgressRingStrokeThickness)
  * indeterminate: the arc sweeps continuously (1000 ms per revolution)
    while its span breathes - the WinUI indeterminate ring motion
"""
import math
import time
import tkinter as tk

from .. import tokens
from .. import motion
from ._base import MW
from .._utils import round_rect, progress_ring, hx, tohex


class MProgressBar(MW):
    H_BAR = 4

    def __init__(self, master, theme, width=220, value=None, on_change=None,
                 **kw):
        """value None -> indeterminate, else a fraction in [0, 1]."""
        self.value = None if value is None else float(value)
        self.on_change = on_change
        self._shown = 0.0 if value is None else float(value)
        self._from = self._shown
        self._to = self._shown
        self._t = 1.0
        self._tween = motion.Tween(self)
        self._cycle_id = None
        super(MProgressBar, self).__init__(master, theme, width, self.H_BAR, **kw)
        if self.value is None:
            self._start_cycle()

    # -- determinate -----------------------------------------------------------
    def set_value(self, v):
        if v is None:
            self.stop()
            self._shown = 0.0
            self._start_cycle()
            return
        self.value = 0.0 if v < 0 else (1.0 if v > 1 else float(v))
        if self._cycle_id is not None:
            self.stop_cycle()
        if self._to != self.value:
            self._from = lerp_d(self._from, self._to, self._t)
            self._to = self.value

        def step(p):
            self._t = p
            self._shown = lerp_d(self._from, self._to, p)
            self.redraw()
        self._tween.start(step, duration=167, ease=motion.EASE["standard"],
                          on_done=lambda: self.on_change and self.on_change(self.value))

    def stop(self):
        self.value = None
        self._shown = 0.0

    # -- indeterminate -------------------------------------------------------------
    def _start_cycle(self):
        t0 = time.monotonic()

        def frame():
            p = (time.monotonic() - t0) % 2.0 / 2.0      # cycle phase 0..1
            W = self.W
            w1 = W * 0.4
            w2 = W * 1.0
            # segment 1: moves during the first 75% (1.5 s), spline (0.4,0,0.6,1)
            m1 = progress_spline(min(1.0, p / 0.75))
            x1 = -w1 + m1 * (W + w1)
            # segment 2: holds for 37.5%, then moves over the last 62.5%
            if p < 0.375:
                x2 = -1.5 * W
            else:
                m2 = progress_spline((p - 0.375) / 0.625)
                x2 = -1.5 * W + m2 * (W + 1.5 * W)
            self._ind = (x1, w1, x2, w2)
            self.redraw()
            self._cycle_id = self.after(16, frame)
        self._cycle_id = self.after(16, frame)

    def stop_cycle(self):
        if self._cycle_id is not None:
            try:
                self.after_cancel(self._cycle_id)
            except Exception:
                pass
            self._cycle_id = None
        self._ind = None

    def _radius(self):
        return self.H_BAR / 2.0

    def _draw(self):
        theme = self.theme
        bg_hex = self.fill_bg()
        round_rect(self, 0, 0, self.W, self.H_BAR, self.H_BAR / 2.0,
                   fill=theme.c("ControlFillColorDefault"), bg=bg_hex)
        if self.value is not None:
            w = self._shown * self.W
            if w > 0.5:
                round_rect(self, 0, 0, max(self.H_BAR, w), self.H_BAR,
                           self.H_BAR / 2.0, fill=theme.c("AccentFillColorDefault"),
                           bg=bg_hex)
        else:
            ind = getattr(self, "_ind", None)
            if ind:
                x1, w1, x2, w2 = ind
                self._draw_seg(x2, w2, theme, bg_hex)
                self._draw_seg(x1, w1, theme, bg_hex)


def _draw_seg(self, x, w, theme, bg_hex):
    x1 = max(0.0, x)
    x2 = min(self.W, x + w)
    if x2 - x1 < 0.5:
        return
    # clip the segment to the bar's rounded ends with a rounded rect bake
    r = self.H_BAR / 2.0
    rx1 = r if x1 < r else 0
    rx2 = r if x2 > self.W - r else 0
    round_rect(self, x1, 0, x2, self.H_BAR, r,
               fill=theme.c("AccentFillColorDefault"), bg=bg_hex)


MProgressBar._draw_seg = _draw_seg


def progress_spline(p):
    """Spline keyframe (0.4, 0.0, 0.6, 1.0) - the exact WinUI curve."""
    return motion.EASE["progress"](p)


def lerp_d(a, b, t):
    return a + (b - a) * t


class MProgressRing(MW):
    def __init__(self, master, theme, size=20, value=None, **kw):
        self.value = None if value is None else float(value)
        self._shown = 0.0 if value is None else float(value)
        self._t0 = None
        self._ring_id = None
        super(MProgressRing, self).__init__(master, theme, size, size, **kw)
        if self.value is None:
            self._start()

    def set_value(self, v):
        if self._ring_id is not None:
            try:
                self.after_cancel(self._ring_id)
            except Exception:
                pass
            self._ring_id = None
        self.value = None if v is None else (0.0 if v < 0 else (1.0 if v > 1 else float(v)))
        if self.value is not None:
            self._shown = self.value
        self.redraw()

    def _start(self):
        self._t0 = time.monotonic()

        def frame():
            p = (time.monotonic() - self._t0) % 1.0
            # span breathes 90..270 over one cycle; rotation is linear
            span = 180.0 - 90.0 * math.cos(2.0 * math.pi * p)
            self._spin = (p * 360.0, span)
            self.redraw()
            self._ring_id = self.after(16, frame)
        self._ring_id = self.after(16, frame)

    def _draw(self):
        theme = self.theme
        if self.value is not None:
            span = 360.0 * self._shown
            if span >= 359.9:
                span = 359.9
            progress_ring(self, 0, 0, self.W, 4, 0.0, span,
                          theme.c("AccentFillColorDefault"), bg=self.fill_bg())
        else:
            spin = getattr(self, "_spin", (0.0, 180.0))
            if spin:
                start, span = spin
                progress_ring(self, 0, 0, self.W, 4, start, span,
                              theme.c("AccentFillColorDefault"), bg=self.fill_bg())

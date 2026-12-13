"""Slider - the WinUI 3 horizontal slider.

Official treatment:
  * track 4 px (r 2): filled part accent, remainder ControlStrokeColorDefault
  * thumb 20 x 20 circle (r 10), fill ControlSolidFillColorDefault,
    1px ControlElevationBorder; while pressed the thumb shrinks to 16 px
  * drag updates continuously; release fires on_change
"""
import tkinter as tk

from .. import tokens
from .. import motion
from ._base import MW
from .._utils import round_rect, oval, lerp, hx, tohex


class MSlider(MW):
    THUMB = 20
    THUMB_PRESSED = 16
    TRACK = 4

    def __init__(self, master, theme, minimum=0, maximum=100, value=50,
                 on_change=None, width=220, enabled=True, **kw):
        self.minimum = float(minimum)
        self.maximum = float(maximum)
        self.value = float(value)
        self.on_change = on_change
        self.enabled = enabled
        self._hover = False
        self._dragging = False
        self._thumb_d = self.THUMB
        self._thumb_target = self.THUMB
        self._thumb_from = self.THUMB
        self._thumb_t = 1.0
        self._tween = motion.Tween(self)
        super(MSlider, self).__init__(master, theme, width, self.THUMB, **kw)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<B1-Motion>", self._on_drag)
        self.bind("<ButtonRelease-1>", self._on_release)

    # -- value <-> x -------------------------------------------------------------
    def _x_for(self, v):
        p = (v - self.minimum) / max(1e-9, (self.maximum - self.minimum))
        inset = self.THUMB / 2.0
        return inset + p * (self.W - self.THUMB)

    def _value_for(self, x):
        inset = self.THUMB / 2.0
        p = (x - inset) / max(1e-9, (self.W - self.THUMB))
        p = 0.0 if p < 0 else (1.0 if p > 1 else p)
        return self.minimum + p * (self.maximum - self.minimum)

    # -- events -----------------------------------------------------------------------
    def _on_enter(self, e):
        if self.enabled:
            self._hover = True
            self.redraw()

    def _on_leave(self, e):
        self._hover = False
        if not self._dragging:
            self.redraw()

    def _on_press(self, e):
        if not self.enabled:
            return
        self.theme.focus(self)
        self._dragging = True
        self._set_thumb(self.THUMB_PRESSED)
        self.value = self._value_for(e.x)
        self.redraw()

    def _on_drag(self, e):
        if not self._dragging:
            return
        self.value = self._value_for(e.x)
        self.redraw()

    def _on_release(self, e):
        if not self._dragging:
            return
        self._dragging = False
        self._set_thumb(self.THUMB)
        if self.on_change:
            self.on_change(self.value)

    def set_value(self, v):
        self.value = float(v)
        self.redraw()

    def set_enabled(self, on):
        self.enabled = bool(on)
        self.redraw()

    def _set_thumb(self, d):
        if self._thumb_target != d:
            self._thumb_from = lerp(self._thumb_from, self._thumb_target, self._thumb_t)
            self._thumb_target = d

        def step(p):
            self._thumb_t = p
            self.redraw()
        self._tween.start(step, duration=motion.DURATION["fast3"],
                          ease=motion.EASE["standard"])

    def _thumb_d_now(self):
        return lerp(self._thumb_from, self._thumb_target, self._thumb_t)

    # -- draw -----------------------------------------------------------------------------
    def _radius(self):
        return tokens.CORNER["control"]

    def _draw(self):
        theme = self.theme
        cy = self.H / 2.0
        bg_hex = self.fill_bg()
        bgr = hx(bg_hex)
        track_color = theme.rgba("ControlStrokeColorDefault")
        a = track_color[3] / 255.0
        track_hex = tohex(tuple(int(bgr[i] * (1 - a) + track_color[i] * a + 0.5) for i in range(3)))
        tx = self._x_for(self.value)
        ty1 = cy - self.TRACK / 2.0
        ty2 = cy + self.TRACK / 2.0
        # inactive track
        round_rect(self, self.THUMB / 2.0, ty1, self.W - self.THUMB / 2.0, ty2,
                   self.TRACK / 2.0, fill=track_hex, bg=bg_hex)
        # active track
        if tx > self.THUMB / 2.0:
            round_rect(self, self.THUMB / 2.0, ty1, tx, ty2, self.TRACK / 2.0,
                       fill=theme.c("AccentFillColorDefault"), bg=bg_hex)
        # thumb
        d = self._thumb_d_now()
        oval(self, tx - d / 2.0, cy - d / 2.0, tx + d / 2.0, cy + d / 2.0,
             fill=theme.c("ControlSolidFillColorDefault"),
             outline=theme.c("ControlElevationBorder"), width=1, bg=bg_hex)
        self.draw_focus()

"""ToggleSwitch - the WinUI 3 switch.

Official geometry (ToggleSwitch_themeresources.xaml):
  * track 40 x 20, fully rounded (pill), 1px stroke
  * knob 12 x 12 (r 6) inside a 20px grid; OFF grid at the left edge
    (knob centred at x = 9), ON grid slid +20 (knob centred at x = 29)
  * knob slide = 133 ms standard easing; track fill cross-fade 83 ms

Official state colours (theme-independent resource mapping):
  off:    fill ControlAltFillColorSecondary / Tertiary (hover) /
          Quarternary (pressed) / Disabled, stroke ControlStrongStrokeColorDefault
  on:     fill AccentFillColorDefault / Secondary (hover) / Tertiary (pressed),
          stroke = accent
  knob:   off TextFillColorSecondary, on TextOnAccentFillColorPrimary with a
          1px CircleElevationBorder ring
"""
import tkinter as tk

from .. import tokens
from .. import motion
from ._base import MW
from .._utils import round_rect, oval, lerp, hx, tohex, text_width


class MToggleSwitch(MW):
    TRACK_W = 40
    TRACK_H = 20
    KNOB = 12

    def __init__(self, master, theme, text="", value=False, on_change=None,
                 enabled=True, **kw):
        self.text = text
        self.value = bool(value)
        self.on_change = on_change
        self.enabled = enabled
        self._hover = False
        self._pressed = False
        self._knob_x = 9.0 if not self.value else 29.0
        self._knob_from = self._knob_x
        self._knob_to = self._knob_x
        self._knob_t = 1.0
        self._fill = None
        self._fill_from = self._fill_to = None
        self._fill_t = 1.0
        self._tween = motion.Tween(self)
        label_w = int(text_width(theme, "body", text)) if text else 0
        w = self.TRACK_W + (8 + label_w if text else 0)
        super(MToggleSwitch, self).__init__(master, theme, w, self.TRACK_H, **kw)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    # -- state colours ------------------------------------------------------------
    def _track_roles(self):
        if not self.enabled:
            return tokens.STATE["alt_disabled"], tokens.STATE["alt_disabled"]
        if self.value:
            if self._pressed:
                return "AccentFillColorTertiary", "AccentFillColorDefault"
            if self._hover:
                return "AccentFillColorSecondary", "AccentFillColorDefault"
            return "AccentFillColorDefault", "AccentFillColorDefault"
        if self._pressed:
            return tokens.STATE["alt_pressed"], "ControlStrongStrokeColorDefault"
        if self._hover:
            return tokens.STATE["alt_hover"], "ControlStrongStrokeColorDefault"
        return tokens.STATE["alt_rest"], "ControlStrongStrokeColorDefault"

    def _knob_role(self):
        return ("TextOnAccentFillColorPrimary" if self.value
                else "TextFillColorSecondary")

    # -- events ---------------------------------------------------------------------
    def _on_enter(self, e):
        if self.enabled:
            self._hover = True
            self._animate()

    def _on_leave(self, e):
        self._hover = False
        self._animate()

    def _on_press(self, e):
        if not self.enabled:
            return
        self.theme.focus(self)
        self._pressed = True
        self.redraw()

    def _on_release(self, e):
        if not self.enabled:
            return
        was_pressed = self._pressed
        self._pressed = False
        if was_pressed:
            self.value = not self.value
            if self.on_change:
                self.on_change(self.value)
        self._animate()

    def set_value(self, v):
        self.value = bool(v)
        self._animate()

    def set_enabled(self, on):
        self.enabled = bool(on)
        self.redraw()

    # -- animation ---------------------------------------------------------------------
    def _animate(self):
        # knob slide
        target = 29.0 if self.value else 9.0
        if self._knob_to != target:
            self._knob_from = self._knob_pos()
            self._knob_to = target
        # fill cross-fade
        role, stroke_role = self._track_roles()
        to = self.theme.rgba(role)
        if self._fill_to != to:
            if self._fill_to is None:
                self._fill_from = to
            else:
                self._fill_from = self._mix(self._fill_from, self._fill_to, self._fill_t)
            self._fill_to = to
        moving = (self._knob_from != self._knob_to) or (self._fill_from != self._fill_to)
        if not moving:
            self._knob_t = self._fill_t = 1.0
            self.redraw()
            return

        def step(p):
            self._knob_t = p
            self._fill_t = p
            self.redraw()
        self._tween.start(step, duration=motion.DURATION["standard"],
                          ease=motion.EASE["standard"])

    def _knob_pos(self):
        return lerp(self._knob_from, self._knob_to, self._knob_t)

    @staticmethod
    def _mix(a, b, t):
        return tuple(int(a[i] + (b[i] - a[i]) * t + 0.5) for i in range(4))

    def _draw(self):
        theme = self.theme
        role, stroke_role = self._track_roles()
        to = theme.rgba(role)
        fill = self._mix(self._fill_from if self._fill_from is not None else to,
                         self._fill_to if self._fill_to is not None else to, self._fill_t)
        bg_hex = self.fill_bg()
        bgr = hx(bg_hex)
        a = fill[3] / 255.0
        solid = tohex(tuple(int(bgr[i] * (1 - a) + fill[i] * a + 0.5) for i in range(3)))
        stroke = theme.c(stroke_role)
        round_rect(self, 0, 0, self.TRACK_W, self.TRACK_H, self.TRACK_H / 2.0,
                   fill=solid, outline=stroke, width=1, bg=bg_hex)
        # knob
        kx = self._knob_pos()
        oval(self, kx - self.KNOB / 2.0, 4.0, kx + self.KNOB / 2.0, 16.0,
             fill=theme.c(self._knob_role()),
             outline=theme.c("ControlStrokeColorSecondary") if self.value else None,
             width=1, bg=bg_hex)
        # label
        if self.text:
            f = tokens.font(self.theme, "body")
            self.create_text(self.TRACK_W + 8 + text_width(theme, "body", self.text) / 2.0,
                             self.TRACK_H / 2.0 + 0.5, text=self.text, font=f,
                             fill=theme.c("TextFillColorDisabled" if not self.enabled
                                          else "TextFillColorPrimary"))
        self.draw_focus()

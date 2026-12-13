"""Button - the WinUI 3 default, Standard, Translucent and Accent styles.

Official geometry (WinUI 3 Button):
  * MinHeight 32, padding 11,5,11,6
  * ControlCornerRadius 4, 1px ControlElevationBorder on the filled styles
  * fill states cross-fade in 83 ms (the XAML BrushTransition)
    rest/hover/pressed = ControlFillColorDefault/Secondary/Tertiary
  * Translucent style: no fill at rest, SubtleFillColorSecondary on hover,
    SubtleFillColorTertiary pressed, no border
  * WinUI buttons do not cast a drop shadow (elevation 0) and do not lift:
    the hover effect is purely the fill change
  * Accent style (AccentButtonStyle.xaml): AccentFillColorDefault fill with
    TextOnAccentForeground, AccentControlElevationBorder 3px gradient border
"""

import tkinter as tk

from .. import tokens
from .. import motion
from ._base import MW
from .._utils import round_rect, lerp, hx, tohex, text_width


class MButton(MW):
    MIN_H = 32
    PADX = 11
    PADY_TOP = 5
    PADY_BOT = 6

    def __init__(self, master, theme, text, variant="default", on_click=None,
                 enabled=True, width=None, height=None, **kw):
        self.text = text
        self.variant = variant            # default | standard | transparent
        self.on_click = on_click
        self.enabled = enabled
        self._hover = False
        self._pressed = False
        self._tween = motion.Tween(self)
        self._fill_mix = 1.0              # 1 = fully in the rest fill
        self._fill_from = None
        self._fill_to = None
        w = width if width is not None else int(self.PADX * 2 + text_width(theme, "body", text) + 8)
        h = height if height is not None else self.MIN_H
        super(MButton, self).__init__(master, theme, w, h, elevation=0, **kw)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    # -- geometry / colour -----------------------------------------------------
    def _state_fill_role(self):
        if self.variant == "accent":
            if not self.enabled:
                return "AccentFillColorDisabled"
            if self._pressed:
                return "AccentFillColorTertiary"
            return "AccentFillColorSecondary" if self._hover else "AccentFillColorDefault"
        if not self.enabled:
            return tokens.STATE["disabled"]
        if self.variant == "transparent":
            if self._pressed:
                return "SubtleFillColorTertiary"
            return "SubtleFillColorSecondary" if self._hover else None
        return (tokens.STATE["pressed"] if self._pressed
                else tokens.STATE["hover"] if self._hover
                else tokens.STATE["rest"])

    def _border_role(self):
        if self.variant == "accent":
            if not self.enabled or self._pressed:
                return None
            return "ControlStrokeColorOnAccentDefault"
        if not self.enabled:
            return "ControlStrokeColorDefault"
        if self.variant in ("transparent", "standard"):
            return None
        return "ControlElevationBorder"

    def _text_color(self):
        if self.variant == "accent":
            if not self.enabled:
                return "TextOnAccentFillColorDisabled"
            if self._pressed:
                return "TextOnAccentFillColorSecondary"
            return "TextOnAccentFillColorPrimary"
        return "TextFillColorDisabled" if not self.enabled else "TextFillColorPrimary"

    # -- events ------------------------------------------------------------------
    def _on_enter(self, e):
        if not self.enabled:
            return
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
        self.redraw()   # WinUI press fill is applied instantly (object animation)

    def _on_release(self, e):
        if not self.enabled:
            return
        was = self._pressed
        self._pressed = False
        self._animate()
        if was and self.on_click:
            self.on_click()

    def set_enabled(self, on):
        self.enabled = bool(on)
        self.redraw()

    # -- 83 ms brush transition ---------------------------------------------------
    def _animate(self):
        role = self._state_fill_role()
        to = self.theme.rgba(role) if role else (0, 0, 0, 0)
        if self._fill_to is None:
            self._fill_from = to
        elif self._fill_to != to:
            self._fill_from = self._mix(self._fill_from, self._fill_to, self._fill_mix)
        self._fill_to = to
        if self._fill_from == self._fill_to:
            self._fill_mix = 1.0
            self.redraw()
            return

        def step(p):
            self._fill_mix = p
            self.redraw()
        self._tween.start(step, duration=motion.DURATION["brush"], ease=motion.EASE["standard"])

    @staticmethod
    def _mix(a, b, t):
        return tuple(int(a[i] + (b[i] - a[i]) * t + 0.5) for i in range(4))

    def _current_fill(self):
        if self._fill_to is None:
            role = self._state_fill_role()
            return self.theme.rgba(role) if role else (0, 0, 0, 0)
        return self._mix(self._fill_from, self._fill_to, self._fill_mix)

    # -- draw -----------------------------------------------------------------------
    def _radius(self):
        return tokens.CORNER["control"]

    def _draw(self):
        theme = self.theme
        fill = self._current_fill()
        bg_hex = self.fill_bg()
        bgr = hx(bg_hex)
        # composite the animated (possibly translucent) fill over the surface
        a = fill[3] / 255.0
        solid = (int(bgr[0] * (1 - a) + fill[0] * a + 0.5),
                 int(bgr[1] * (1 - a) + fill[1] * a + 0.5),
                 int(bgr[2] * (1 - a) + fill[2] * a + 0.5))
        border = self._border_role()
        round_rect(self, 0, 0, self.W, self.H, self._radius(),
                   fill="#%02x%02x%02x" % solid if a > 0.003 else None,
                   outline=theme.c(border) if border else None,
                   width=1, bg=bg_hex)
        # accent style: official AccentControlElevationBorderBrush is a 3px
        # vertical gradient; approximate it with the bottom edge in the
        # Secondary stroke colour
        if self.variant == "accent" and self.enabled and not self._pressed:
            self.create_line(3, self.H - 1, self.W - 4, self.H - 1,
                             fill=theme.c("ControlStrokeColorOnAccentSecondary"))
        f = tokens.font(self.theme, "body")
        self.create_text(self.W / 2.0, self.H / 2.0 + 0.5, text=self.text,
                         font=f, fill=theme.c(self._text_color()))
        self.draw_focus()

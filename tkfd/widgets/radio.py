"""RadioButton - the WinUI 3 radio.

Same 20 x 20 box / corner 3 / state-colour treatment as the CheckBox
(_selbox); the selected glyph is a 6 px centred dot that pops in 133 ms.
"""
import tkinter as tk

from .. import tokens
from .. import motion
from ._base import MW
from ._selbox import box_colors, state_of
from .._utils import round_rect, oval, lerp, hx, tohex, text_width
from .checkbox import toself


class MRadioButton(MW):
    BOX = 20
    DOT = 6

    def __init__(self, master, theme, text="", value=False, on_change=None,
                 enabled=True, group=None, **kw):
        self.text = text
        self.value = bool(value)
        self.on_change = on_change
        self.enabled = enabled
        self.group = group
        self._hover = False
        self._pressed = False
        self._dot_t = 1.0 if self.value else 0.0
        self._dot_from = self._dot_t
        self._dot_to = self._dot_t
        self._tween = motion.Tween(self)
        label_w = int(text_width(theme, "body", text)) if text else 0
        w = self.BOX + (8 + label_w if text else 0)
        h = max(self.BOX, 24)
        super(MRadioButton, self).__init__(master, theme, w, h, **kw)
        if group is not None:
            group.add(self)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    # -- events ----------------------------------------------------------------
    def _on_enter(self, e):
        if self.enabled:
            self._hover = True
            self.redraw()

    def _on_leave(self, e):
        self._hover = False
        self.redraw()

    def _on_press(self, e):
        if not self.enabled:
            return
        self.theme.focus(self)
        self._pressed = True
        self.redraw()

    def _on_release(self, e):
        if not self.enabled:
            return
        was = self._pressed
        self._pressed = False
        if was and not self.value:
            self.select()
        self._animate()

    def select(self):
        if self.value:
            return
        if self.group is not None:
            self.group.deselect_all(self)
        self.value = True
        if self.on_change:
            self.on_change(True)
        self._animate()

    def set_value(self, v):
        self.value = bool(v)
        self._animate()

    def set_enabled(self, on):
        self.enabled = bool(on)
        self.redraw()

    # -- dot pop ----------------------------------------------------------------
    def _animate(self):
        target = 1.0 if self.value else 0.0
        if self._dot_to != target:
            self._dot_from = lerp(self._dot_from, self._dot_to, self._dot_t)
            self._dot_to = target

        def step(p):
            self._dot_t = p
            self.redraw()
        self._tween.start(step, duration=motion.DURATION["standard"],
                          ease=motion.EASE["standard"])

    def _dot_alpha(self):
        return lerp(self._dot_from, self._dot_to, self._dot_t)

    # -- draw -----------------------------------------------------------------------
    def _radius(self):
        return tokens.CORNER["checkbox"]

    def _draw(self):
        theme = self.theme
        state = state_of(self)
        cy = self.H / 2.0
        bg_hex = self.fill_bg()
        bgr = hx(bg_hex)
        if self.value and state != "disabled":
            fill = theme.rgba("AccentFillColorDefault")
            stroke = theme.rgba("AccentFillColorDefault")
        else:
            fill, stroke = box_colors(theme, state)
        a = fill[3] / 255.0
        solid = tohex(tuple(int(bgr[i] * (1 - a) + fill[i] * a + 0.5) for i in range(3)))
        round_rect(self, 0, cy - self.BOX / 2.0, self.BOX, cy + self.BOX / 2.0,
                   self._radius(), fill=solid, outline=toself(theme, stroke, bgr),
                   width=1, bg=bg_hex)
        da = self._dot_alpha()
        if da > 0.01:
            gc = theme.rgba("TextOnAccentFillColorPrimary")
            a2 = da * gc[3] / 255.0
            col = tohex(tuple(int(bgr[i] * (1 - a2) + gc[i] * a2 + 0.5) for i in range(3)))
            scale = 0.6 + 0.4 * da
            d = self.DOT * scale
            cx0 = self.BOX / 2.0
            oval(self, cx0 - d / 2.0, cy - d / 2.0, cx0 + d / 2.0, cy + d / 2.0,
                 fill=col, bg=bg_hex)
        if self.text:
            f = tokens.font(self.theme, "body")
            self.create_text(self.BOX + 8 + text_width(theme, "body", self.text) / 2.0,
                             cy + 0.5, text=self.text, font=f,
                             fill=theme.c("TextFillColorDisabled" if not self.enabled
                                          else "TextFillColorPrimary"))
        self.draw_focus()


class RadioGroup(object):
    """Mutual exclusion across MRadiobuttons."""

    def __init__(self):
        self.members = []

    def add(self, w):
        self.members.append(w)

    def deselect_all(self, keep=None):
        for m in self.members:
            if m is not keep:
                m.value = False
                m._animate()

"""CheckBox - the WinUI 3 checkbox.

Official geometry: 20 x 20 box, corner radius 3, 1px border; the check
glyph is a stroked checkmark that pops in 133 ms (scale 0.6 -> 1.0,
standard easing). Pressed state inverts the box to solid (black in light,
white in dark) with an inverted glyph - see _selbox.
"""
import tkinter as tk

from .. import tokens
from .. import motion
from ._base import MW
from ._selbox import box_colors, glyph_color, state_of
from .._utils import round_rect, lerp, hx, tohex, text_width


class MCheckBox(MW):
    BOX = 20

    def __init__(self, master, theme, text="", value=False, on_change=None,
                 enabled=True, **kw):
        self.text = text
        self.value = bool(value)
        self.indeterminate = False
        self.on_change = on_change
        self.enabled = enabled
        self._hover = False
        self._pressed = False
        self._glyph_t = 1.0 if (self.value or self.indeterminate) else 0.0
        self._glyph_from = self._glyph_t
        self._glyph_to = self._glyph_t
        self._tween = motion.Tween(self)
        label_w = int(text_width(theme, "body", text)) if text else 0
        w = self.BOX + (8 + label_w if text else 0)
        h = max(self.BOX, 24)
        super(MCheckBox, self).__init__(master, theme, w, h, **kw)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    # -- events ------------------------------------------------------------------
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
        if was:
            self.indeterminate = False
            self.value = not self.value
            if self.on_change:
                self.on_change(self.value)
        self._animate_glyph()

    def set_value(self, v):
        self.indeterminate = False
        self.value = bool(v)
        self._animate_glyph()

    def set_indeterminate(self):
        self.indeterminate = True
        self._animate_glyph()

    def set_enabled(self, on):
        self.enabled = bool(on)
        self.redraw()

    # -- glyph pop -----------------------------------------------------------------
    def _animate_glyph(self):
        target = 1.0 if (self.value or self.indeterminate) else 0.0
        if self._glyph_to != target:
            self._glyph_from = lerp(self._glyph_from, self._glyph_to, self._glyph_t)
            self._glyph_to = target

        def step(p):
            self._glyph_t = p
            self.redraw()
        self._tween.start(step, duration=motion.DURATION["standard"],
                          ease=motion.EASE["standard"])

    def _glyph_alpha(self):
        return lerp(self._glyph_from, self._glyph_to, self._glyph_t)

    # -- draw --------------------------------------------------------------------------
    def _radius(self):
        return tokens.CORNER["checkbox"]

    def _draw(self):
        theme = self.theme
        state = state_of(self)
        checked = self.value or self.indeterminate
        cy = self.H / 2.0
        bg_hex = self.fill_bg()
        bgr = hx(bg_hex)
        if checked and state != "disabled":
            fill = theme.rgba("AccentFillColorDefault")
            stroke = theme.rgba("AccentFillColorDefault")
        else:
            fill, stroke = box_colors(theme, state)
        a = fill[3] / 255.0
        solid = tohex(tuple(int(bgr[i] * (1 - a) + fill[i] * a + 0.5) for i in range(3)))
        round_rect(self, 0, cy - self.BOX / 2.0, self.BOX, cy + self.BOX / 2.0,
                   self._radius(), fill=solid,
                   outline=toself(theme, stroke, bgr) if state != "disabled" else toself(theme, stroke, bgr),
                   width=1, bg=bg_hex)
        # glyph
        ga = self._glyph_alpha()
        if ga > 0.01 and checked:
            gc = glyph_color(theme, state, checked)
            a2 = ga * gc[3] / 255.0
            col = tohex(tuple(int(bgr[i] * (1 - a2) + gc[i] * a2 + 0.5) for i in range(3)))
            scale = 0.6 + 0.4 * ga
            cx0 = self.BOX / 2.0
            if self.indeterminate:
                half = 5.0 * scale
                self.create_line(cx0 - half, cy, cx0 + half, cy, fill=col,
                                 width=2, capstyle="round")
            else:
                p = [(-4.0, 0.2), (-1.3, 3.0), (4.2, -3.2)]
                pts = []
                for px, py in p:
                    pts += [cx0 + px * scale, cy + py * scale]
                self.create_line(*pts, fill=col, width=2, capstyle="round",
                                 joinstyle="round")
        if self.text:
            f = tokens.font(self.theme, "body")
            self.create_text(self.BOX + 8 + text_width(theme, "body", self.text) / 2.0,
                             cy + 0.5, text=self.text, font=f,
                             fill=theme.c("TextFillColorDisabled" if not self.enabled
                                          else "TextFillColorPrimary"))
        self.draw_focus()


def toself(theme, rgba, bgr):
    """Composite an rgba over a surface rgb tuple -> hex (stroke helper)."""
    a = rgba[3] / 255.0
    if a >= 0.999:
        return "#%02x%02x%02x" % rgba[:3]
    return tohex(tuple(int(bgr[i] * (1 - a) + rgba[i] * a + 0.5) for i in range(3)))

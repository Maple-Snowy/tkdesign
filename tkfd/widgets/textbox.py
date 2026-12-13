"""TextBox - the WinUI 3 single-line text input.

Official treatment (TextControl tokens):
  * MinHeight 32, padding 11,5,11,6, ControlCornerRadius 4
  * fill  ControlFillColorDefault / hover ControlFillColorSecondary /
          focused ControlFillColorInputActive / disabled ControlFillColorDisabled
  * border 1px TextControlElevationBorder (#33000000 / #33FFFFFF);
          focused border = accent (TextControlElevationBorderFocused)
  * fill cross-fade 83 ms; the focused fill also carries the standard
    focus visual when keyboard-focused (omitted on pointer focus, as in
    WinUI)
"""
import tkinter as tk

from .. import tokens
from .. import motion
from ._base import MW
from .._utils import round_rect, lerp, hx, tohex, text_width


class MTextBox(MW):
    MIN_H = 32
    PADX = 11

    def __init__(self, master, theme, placeholder="", value="", width=220,
                 enabled=True, on_change=None, **kw):
        self.placeholder = placeholder
        self.value = value
        self.enabled = enabled
        self.on_change = on_change
        self._hover = False
        self._focused = False
        self._caret = False
        self._fill = None
        self._fill_from = self._fill_to = None
        self._fill_t = 1.0
        self._tween = motion.Tween(self)
        self._caret_id = None
        super(MTextBox, self).__init__(master, theme, width, self.MIN_H, **kw)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)
        self.bind("<FocusIn>", lambda e: self._set_focus_state(True))
        self.bind("<FocusOut>", lambda e: self._set_focus_state(False))
        self.bind("<Key>", self._on_key)
        self.focus_set()

    # -- fill states -----------------------------------------------------------
    def _fill_role(self):
        if not self.enabled:
            return tokens.STATE["disabled"]
        if self._focused:
            return "ControlFillColorInputActive"
        return tokens.STATE["hover"] if self._hover else tokens.STATE["rest"]

    def _border_role(self):
        if not self.enabled:
            return "ControlStrokeColorDefault"
        if self._focused:
            return "TextControlElevationBorderFocused"
        return "TextControlElevationBorder"

    # -- events -------------------------------------------------------------------
    def _on_enter(self, e):
        if self.enabled:
            self._hover = True
            self._animate()

    def _on_leave(self, e):
        self._hover = False
        self._animate()

    def _on_click(self, e):
        self._set_focus_state(True)

    def _set_focus_state(self, on):
        if on and not self.enabled:
            return
        if self._focused != on:
            self._focused = on
            self.theme.focus(self if on else None)
            self._animate()
            if on:
                self._start_caret()
            else:
                self._stop_caret()

    def _on_key(self, e):
        if not self.enabled:
            return
        if e.keysym == "Return":
            return
        if e.keysym == "BackSpace":
            self.value = self.value[:-1]
        elif e.keysym == "Left":
            pass
        elif e.keysym == "Right":
            pass
        elif len(e.char) == 1 and e.char.isprintable():
            self.value += e.char
        self.redraw()
        if self.on_change:
            self.on_change(self.value)

    def set_value(self, v):
        self.value = v
        self.redraw()

    def get(self):
        return self.value

    def set_enabled(self, on):
        self.enabled = bool(on)
        self.redraw()

    # -- caret -----------------------------------------------------------------------
    def _start_caret(self):
        self._stop_caret()

        def blink():
            self._caret = not self._caret
            self.redraw()
            self._caret_id = self.after(530, blink)
        blink()

    def _stop_caret(self):
        if self._caret_id is not None:
            try:
                self.after_cancel(self._caret_id)
            except Exception:
                pass
            self._caret_id = None
        self._caret = False

    # -- 83 ms fill transition ----------------------------------------------------------
    def _animate(self):
        to = self.theme.rgba(self._fill_role())
        if self._fill_to is None:
            self._fill_from = to
        elif self._fill_to != to:
            self._fill_from = self._mix(self._fill_from, self._fill_to, self._fill_t)
        self._fill_to = to
        if self._fill_from == self._fill_to:
            self._fill_t = 1.0
            self.redraw()
            return

        def step(p):
            self._fill_t = p
            self.redraw()
        self._tween.start(step, duration=motion.DURATION["brush"],
                          ease=motion.EASE["standard"])

    @staticmethod
    def _mix(a, b, t):
        return tuple(int(a[i] + (b[i] - a[i]) * t + 0.5) for i in range(4))

    def _draw(self):
        theme = self.theme
        to = theme.rgba(self._fill_role())
        frm = self._fill_from if self._fill_from is not None else to
        fill = self._mix(frm, self._fill_to if self._fill_to is not None else to, self._fill_t)
        bg_hex = self.fill_bg()
        bgr = hx(bg_hex)
        a = fill[3] / 255.0
        solid = tohex(tuple(int(bgr[i] * (1 - a) + fill[i] * a + 0.5) for i in range(3)))
        round_rect(self, 0, 0, self.W, self.H, tokens.CORNER["control"],
                   fill=solid, outline=theme.c(self._border_role()), width=1,
                   bg=bg_hex)
        f = tokens.font(self.theme, "body")
        if self.value:
            text, color = self.value, "TextFillColorPrimary"
        else:
            text, color = self.placeholder, "TextFillColorTertiary"
        if not self.enabled:
            color = "TextFillColorDisabled"
        ty = self.H / 2.0 + 0.5
        x = self.PADX
        if self._focused and self._caret and self.value:
            x += text_width(self.theme, "body", self.value)
        if text:
            self.create_text(x, ty, text=text, font=f, anchor="w",
                             fill=theme.c(color))
        if self._focused and self._caret:
            self.create_line(x, ty - 8, x, ty + 8, fill=theme.c("AccentFillColorDefault"),
                             width=1)
        self.draw_focus()

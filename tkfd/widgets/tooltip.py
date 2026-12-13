"""Tooltip - the WinUI 3 tooltip.

Shown 500 ms after the pointer rests on a control; a small rounded
(ControlCornerRadius 4) card at tooltip elevation 8. Background is the
framework tooltip colour (#F9F9F9 light / #333333 dark); text is the
body style in TextFillColorPrimary.
"""
import tkinter as tk

from .. import tokens
from ..elevation import pad_for
from .._utils import round_rect, text_width


class MTooltip(object):
    DELAY_MS = 500

    def __init__(self, theme, text, anchor_widget, x=0, y=0, width=None):
        self.theme = theme
        self.text = text
        self.anchor = anchor_widget
        self.x = x
        self.y = y
        self._win = None
        self._timer = None
        self._w = width if width is not None else int(text_width(theme, "body", text)) + 24
        self._h = 24

    def show(self):
        if self._win is not None:
            return
        self._timer = self.anchor.after(self.DELAY_MS, self._pop)

    def hide(self):
        if self._timer is not None:
            try:
                self.anchor.after_cancel(self._timer)
            except Exception:
                pass
            self._timer = None
        if self._win is not None:
            try:
                self._win.destroy()
            except Exception:
                pass
            self._win = None

    def _pop(self):
        if self._win is not None:
            return
        root = self.theme.root
        pad = pad_for(tokens.ELEVATION["tooltip"])
        win = tk.Toplevel(root)
        win.overrideredirect(True)
        try:
            win.attributes("-topmost", True)
        except Exception:
            pass
        ax = self.anchor.winfo_rootx() + self.x
        ay = self.anchor.winfo_rooty() + self.anchor.winfo_height() + 4
        win.geometry("+%d+%d" % (ax, ay))
        bg = root.cget("bg")
        s = tokens.SCALE
        cv = tk.Canvas(win, width=(self._w + 2 * pad) * s, height=(self._h + 2 * pad) * s,
                       bg=bg, highlightthickness=0)
        cv.pack()
        from ..elevation import build
        img, _p = build(int(round(self._w * s)), int(round(self._h * s)),
                        tokens.CORNER["control"] * s, tokens.ELEVATION["tooltip"],
                        bg, self.theme.dark(), pad=pad, s=s)
        if img is not None:
            tk.Canvas.create_image(cv, 0, 0, anchor="nw", image=img)
        col = "#F9F9F9" if not self.theme.dark() else "#333333"
        round_rect(cv, pad, pad, pad + self._w * s, pad + self._h * s,
                   tokens.CORNER["control"] * s, fill=col,
                   outline="#33000000" if not self.theme.dark() else "#33FFFFFF",
                   width=int(s), bg=bg)
        f = tokens.font(self.theme, "body", s)
        cv.create_text(pad + self._w * s / 2, pad + self._h * s / 2, text=self.text,
                       font=f, fill=self.theme.c("TextFillColorPrimary"))
        self._win = win

"""snackbar - MD3 snackbar (4dp corner, inverse-surface, min 48dp, elevation 3).

Enter: slides up 16px (emphasized-decelerate). Exit: slides down.
"""
import tkinter as tk

from .._utils import round_rect
from ..elevation import build as _build_shadow, pad_for
from ..motion import Tween, DURATION, EASE
from ..tokens import font

SLIDE = 16
RADIUS = 4


class _Snackbar(tk.Canvas):
    def __init__(self, master, theme, msg, action=None, on_action=None, width=420):
        self._pad = pad_for(3)
        super().__init__(master, width=width + 2 * self._pad, height=48 + 2 * self._pad,
                         bg=theme.c(theme.bg_token), highlightthickness=0)
        self.theme = theme
        self.msg = msg
        self.action = action
        self.on_action = on_action
        self.W = width
        self._img, _ = _build_shadow(width, 48, RADIUS, 3, theme.c(theme.bg_token))
        self._draw()
        if action:
            self.bind("<Button-1>", self._click)

    def _click(self, e):
        if self.action and e.x > self.W - 90 and self.on_action:
            self.on_action()

    def _draw(self):
        self.delete("all")
        t = self.theme
        p = self._pad
        if self._img is not None:
            tk.Canvas.create_image(self, 0, 0, anchor="nw", image=self._img)
        round_rect(self, p, p + 4, p + self.W, p + 44, RADIUS, fill=t.c("inverse_surface"))
        self.create_text(p + 16, p + 24, anchor="w", text=self.msg,
                         font=font("body-medium"), fill=t.c("inverse_on_surface"))
        if self.action:
            self.create_text(p + self.W - 24, p + 24, anchor="e", text=self.action,
                             font=font("label-large"), fill=t.c("inverse_primary"))


def snackbar(theme, msg, ms=3000, action=None, on_action=None, width=420):
    root = theme.root
    root.update_idletasks()
    sb = _Snackbar(root, theme, msg, action, on_action, width)
    pad = sb._pad
    base = max(0, root.winfo_height() - 64 - pad)
    x = max(0, (root.winfo_width() - width) // 2 - pad)
    sb.place(x=x, y=base + SLIDE)
    # a Canvas maps raise/lift to canvas items, so stacking comes from creation order;
    # the snackbar is created last, therefore it is already on top
    tw = Tween(root)
    tw.start(lambda p: sb.place_configure(y=int(base + SLIDE * (1 - p))),
             DURATION["short4"], EASE["emphasized_decelerate"])

    def dismiss():
        tw.start(lambda p: sb.place_configure(y=int(base + SLIDE * p)),
                 DURATION["short4"], EASE["emphasized_accelerate"], on_done=sb.destroy)
    root.after(ms, dismiss)

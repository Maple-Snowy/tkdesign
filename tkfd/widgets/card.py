"""Card - the WinUI 3 Card.

Official treatment:
  * background CardBackgroundFillColorDefault, 1px CardStrokeColorDefault
  * OverlayCornerRadius 8
  * elevation 2 at rest, 4 on hover (the card lifts)
  * content padding 16
"""
import tkinter as tk

from .. import tokens
from .. import motion
from ._base import MW
from .._utils import round_rect, lerp


class MCard(MW):
    def __init__(self, master, theme, title="", subtitle="", width=260, height=84,
                 on_click=None, **kw):
        self.title = title
        self.subtitle = subtitle
        self.on_click = on_click
        self._hover = False
        self._e_from = tokens.ELEVATION["card"]
        self._e_to = tokens.ELEVATION["card"]
        self._e_t = 1.0
        self._tween = motion.Tween(self)
        super(MCard, self).__init__(master, theme, width, height,
                                    elevation=tokens.ELEVATION["card"],
                                    pad_level=tokens.ELEVATION["card_hover"], **kw)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonRelease-1>", self._on_release)

    def _on_enter(self, e):
        self._hover = True
        self._lift()

    def _on_leave(self, e):
        self._hover = False
        self._lift()

    def _on_release(self, e):
        self.theme.focus(self)
        if self.on_click:
            self.on_click()

    def _lift(self):
        target = tokens.ELEVATION["card_hover"] if self._hover else tokens.ELEVATION["card"]
        if self._e_to != target:
            self._e_from = lerp(self._e_from, self._e_to, self._e_t)
            self._e_to = target

        def step(p):
            self._e_t = p
            self.elevation = lerp(self._e_from, self._e_to, p)
            self.redraw()
        self._tween.start(step, duration=motion.DURATION["standard"],
                          ease=motion.EASE["standard"])

    def _radius(self):
        return tokens.CORNER["overlay"]

    def _draw(self):
        theme = self.theme
        round_rect(self, 0, 0, self.W, self.H, self._radius(),
                   fill=theme.c("CardBackgroundFillColorDefault"),
                   outline=theme.c("CardStrokeColorDefault"), width=1,
                   bg=self.fill_bg())
        x = 16
        if self.title:
            f = tokens.font(self.theme, "body_strong")
            self.create_text(x, 16 + 7, text=self.title, anchor="nw", font=f,
                             fill=theme.c("TextFillColorPrimary"))
        if self.subtitle:
            f2 = tokens.font(self.theme, "body")
            self.create_text(x, 16 + 22 + 7, text=self.subtitle, anchor="nw",
                             font=f2, fill=theme.c("TextFillColorSecondary"))

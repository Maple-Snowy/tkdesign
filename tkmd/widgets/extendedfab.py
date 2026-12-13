"""MExtendedFab - MD3 extended FAB (56dp tall, radius 16, icon + label, elevation 3)."""
from .._utils import round_rect, hx, lerp, tohex
from .. import icons
from ..motion import Tween, DURATION, EASE
from ..ripple import ripple
from ..tokens import FAM, font
from ._base import MW


class MExtendedFab(MW):
    def __init__(self, master, theme, text, glyph="+", on_click=None, **kw):
        self.text = text
        self.glyph = glyph
        self.on_click = on_click
        self._amt = 0.0
        self._tw = Tween(self)
        w = 48 + len(text) * 8 + 52
        super().__init__(master, theme, w, 56, elevation=3, **kw)
        self.bind("<Enter>", lambda e: self._go(0.08))
        self.bind("<Leave>", lambda e: self._go(0.0))
        self.bind("<ButtonPress-1>", self._press)
        self.bind("<ButtonRelease-1>", self._release)

    def _radius(self):
        return 16

    def _go(self, a):
        start = self._amt
        self._tw.start(lambda p: self._set(start + (a - start) * p),
                       DURATION["short4"], EASE["standard"])

    def _set(self, a):
        self._amt = a
        self.redraw()

    def _press(self, e):
        ripple(self, e.x, e.y, self.theme.c("on_primary_container"), max_r=self.W)

    def _release(self, e):
        if self.on_click:
            self.on_click()

    def _draw(self):
        t = self.theme
        fill = t.c("primary_container")
        if self._amt > 0:
            fill = tohex(lerp(hx(fill), hx(t.c("primary")), self._amt))
        round_rect(self, 1, 1, self.W - 1, self.H - 1, 16, fill=fill, bg=self.fill_bg())
        if icons.code(self.glyph) is not None:
            icons.draw(self, 24, self.H / 2, self.glyph, -24, t.c("on_primary_container"))
        else:
            self.create_text(24, self.H / 2, text=self.glyph, font=(FAM, -24),
                             fill=t.c("on_primary_container"))
        self.create_text(52, self.H / 2, anchor="w", text=self.text,
                         font=font("label-large"), fill=t.c("on_primary_container"))
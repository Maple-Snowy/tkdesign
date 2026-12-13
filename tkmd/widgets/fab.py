"""MFab - M3 FAB (56dp, primary-container, elevation 3, radius 16)."""
from .._utils import hx, lerp, tohex
from .. import icons
from ..motion import Tween, DURATION, EASE
from ..ripple import ripple
from ..tokens import FAM
from ._base import MW

RADIUS = 16


class MFab(MW):
    def __init__(self, master, theme, glyph="+", size=56, on_click=None, **kw):
        self.glyph = glyph
        self.on_click = on_click
        self.state = "rest"
        self._amt = 0.0
        self._tw = Tween(self)
        super().__init__(master, theme, size, size, elevation=3, **kw)
        self.bind("<Enter>", lambda e: self._go(0.08))
        self.bind("<Leave>", lambda e: self._go(0.0))
        self.bind("<ButtonPress-1>", self._press)
        self.bind("<ButtonRelease-1>", self._release)

    def _radius(self):
        return RADIUS

    def _go(self, amt):
        start = self._amt
        self._tw.start(lambda p: self._set(start + (amt - start) * p),
                       DURATION["short4"], EASE["standard"])

    def _set(self, a):
        self._amt = a
        self.state = "hover" if a > 0.01 else "rest"
        self.redraw()

    def _press(self, e):
        ripple(self, e.x, e.y, self.theme.c("on_primary_container"), max_r=self.W)
        self._go(0.10)

    def _release(self, e):
        self._go(0.0)
        if self.on_click:
            self.on_click()

    def _draw(self):
        from .._utils import round_rect
        t = self.theme
        fill = t.c("primary_container")
        if self._amt > 0:
            fill = tohex(lerp(hx(fill), hx(t.c("primary")), self._amt))
        round_rect(self, 1, 1, self.W - 1, self.H - 1, RADIUS, fill=fill, bg=self.fill_bg())
        if icons.code(self.glyph) is not None:
            icons.draw(self, self.W / 2, self.H / 2, self.glyph, -28, t.c("on_primary_container"))
        else:
            self.create_text(self.W / 2, self.H / 2, text=self.glyph,
                             font=(FAM, -28, "bold"), fill=t.c("on_primary_container"))
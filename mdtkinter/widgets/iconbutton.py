"""MIconButton - MD3 icon button (40dp, icon 24, container variants, state layer)."""
from .._utils import round_rect, hx, lerp, tohex
from ..motion import Tween, DURATION, EASE
from ..ripple import ripple
from ..tokens import FAM
from ._base import MW


class MIconButton(MW):
    def __init__(self, master, theme, glyph, variant="standard", size=40,
                 on_click=None, selected=False, **kw):
        self.glyph = glyph
        self.variant = variant
        self.on_click = on_click
        self.selected = selected
        self._amt = 0.0
        self._tw = Tween(self)
        super().__init__(master, theme, size, size, **kw)
        self.bind("<Enter>", lambda e: self._go(0.08))
        self.bind("<Leave>", lambda e: self._go(0.0))
        self.bind("<ButtonPress-1>", self._press)
        self.bind("<ButtonRelease-1>", self._release)

    def _radius(self):
        return 12 if self.variant in ("filled", "tonal", "outlined") else self.W / 2

    def _go(self, a):
        start = self._amt
        self._tw.start(lambda p: self._set(start + (a - start) * p),
                       DURATION["short4"], EASE["standard"])

    def _set(self, a):
        self._amt = a
        self.redraw()

    def _press(self, e):
        ripple(self, e.x, e.y, self.theme.c("on_surface_variant"), max_r=self.W)

    def _release(self, e):
        if self.on_click:
            self.on_click()

    def _draw(self):
        t = self.theme
        v = self.variant
        if v == "filled":
            fill, fg = t.c("primary"), t.c("on_primary")
        elif v == "tonal":
            fill, fg = t.c("secondary_container"), t.c("on_secondary_container")
        elif v == "outlined":
            fill, fg = None, t.c("on_surface_variant")
        else:
            fill, fg = None, t.c("on_surface_variant" if not self.selected else "primary")
        if self._amt > 0:
            if fill:
                fill = tohex(lerp(hx(fill), hx(t.c("on_surface")), self._amt))
            else:
                base = t.c("surface")
                fill = tohex(lerp(hx(base), hx(t.c("on_surface")), self._amt))
        out = t.c("outline") if v == "outlined" else None
        round_rect(self, 1, 1, self.W - 1, self.H - 1, self._radius(), fill=fill,
                   outline=out, width=1)
        self.create_text(self.W / 2, self.H / 2, text=self.glyph, font=(FAM, -22), fill=fg)

"""MTabs - MD3 primary tabs (48dp, 3dp indicator, animated slide)."""
from .._utils import round_rect
from ..motion import Tween, DURATION, EASE, lerp
from ..tokens import font
from ._base import MW

H = 48


class MTabs(MW):
    def __init__(self, master, theme, labels, width=600, active=0, on_select=None, **kw):
        self.labels = list(labels)
        self.width = width
        self.active = active
        self.on_select = on_select
        self.tw = width // max(1, len(labels))
        self._pos = float(active)
        self._tw = Tween(self)
        super().__init__(master, theme, width, H, **kw)
        self.bind("<Button-1>", self._click)

    def _click(self, e):
        i = min(len(self.labels) - 1, max(0, int(e.x // self.tw)))
        if i != self.active:
            self.active = i
            start = self._pos
            self._tw.start(lambda p: self._setpos(lerp(start, i, p)),
                           DURATION["medium1"], EASE["emphasized"])
            if self.on_select:
                self.on_select(i)

    def _setpos(self, p):
        self._pos = p
        self.redraw()

    def _draw(self):
        t = self.theme
        ai = int(round(self._pos))
        for i, lab in enumerate(self.labels):
            x0 = i * self.tw
            if i == ai:
                round_rect(self, x0, 0, x0 + self.tw, H - 3, 8, fill=t.c("primary_container"))
                self.create_rectangle(x0, H - 11, x0 + self.tw, H - 3,
                                      fill=t.c("primary_container"), outline="")
                self.create_text(x0 + self.tw / 2, H / 2, text=lab, font=font("title-small"),
                                 fill=t.c("on_primary_container"))
            else:
                self.create_text(x0 + self.tw / 2, H / 2, text=lab, font=font("title-small"),
                                 fill=t.c("on_surface_variant"))
        ix0 = self._pos * self.tw
        self.create_rectangle(ix0, H - 3, ix0 + self.tw, H, fill=t.c("primary"), outline="")
        self.create_line(0, H - 1, self.W, H - 1, fill=t.c("outline_variant"), width=1)

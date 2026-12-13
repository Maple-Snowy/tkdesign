"""MTabs - MD3 primary tabs (48dp, 3dp indicator, animated slide, hover state)."""
from .._utils import round_rect, hx, tohex
from ..motion import Tween, DURATION, EASE, lerp, rgb_lerp
from ..tokens import font
from ._base import MW

H = 48


class MTabs(MW):
    def __init__(self, master, theme, labels, width=600, active=0, on_select=None, **kw):
        self.labels = list(labels)
        self.width = width
        self.active = active
        self.on_select = on_select
        self.hover = None
        self.tw = width // max(1, len(labels))
        self._pos = float(active)
        self._tw = Tween(self)
        super().__init__(master, theme, width, H, **kw)
        self.bind("<Button-1>", self._click)
        self.bind("<Motion>", self._motion)
        self.bind("<Leave>", self._leave)

    def _motion(self, e):
        i = min(len(self.labels) - 1, max(0, int(e.x // self.tw)))
        if i != self.hover:
            self.hover = i
            self.redraw()

    def _leave(self, e):
        if self.hover is not None:
            self.hover = None
            self.redraw()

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
            if i == self.hover and i != ai:
                # official: 8% state layer on the label area (on-surface 8%)
                fill = tohex(rgb_lerp(hx(t.c("surface")), hx(t.c("on_surface")), 0.08))
                round_rect(self, x0, 0, x0 + self.tw, H, 0, fill=fill)
            self.create_text(x0 + self.tw / 2, H / 2, text=lab, font=font("title-small"),
                             fill=t.c("primary" if i == ai else "on_surface_variant"))
        ix0 = self._pos * self.tw
        self.create_rectangle(ix0, H - 3, ix0 + self.tw, H, fill=t.c("primary"), outline="")
        self.create_line(0, H - 1, self.W, H - 1, fill=t.c("surface_variant"), width=1)

"""MProgress - MD3 linear progress (track 4dp surface-container-high, indicator primary)."""
from .._utils import round_rect
from ._base import MW


class MProgress(MW):
    def __init__(self, master, theme, value=0.5, indeterminate=False, width=300, **kw):
        self.value = value
        self.ind = indeterminate
        self.off = 0.0
        super().__init__(master, theme, width, 4, **kw)
        if indeterminate:
            self._move()

    def set(self, v):
        self.value = v
        self.redraw()

    def _move(self):
        self.off = (self.off + 0.03) % 1.4
        self.redraw()
        if self.ind:
            self.after(30, self._move)

    def _draw(self):
        t = self.theme
        round_rect(self, 0, 0, self.W, 4, 2, fill=t.c("surface_container_high"))
        if self.ind:
            s = self.off * self.W
            e = min(s + self.W * 0.4, self.W)
            if s < self.W:
                round_rect(self, s, 0, e, 4, 2, fill=t.c("primary"))
        else:
            iw = max(4, int(self.W * self.value))
            round_rect(self, 0, 0, iw, 4, 2, fill=t.c("primary"))

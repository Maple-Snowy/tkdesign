"""MCircularProgress - MD3 circular progress (stroke 4dp, AA ring)."""
from .._utils import progress_ring
from ._base import MW

STROKE = 4


class MCircularProgress(MW):
    def __init__(self, master, theme, value=0.5, size=48, indeterminate=False, **kw):
        self.value = value
        self.ind = indeterminate
        self.ang = 0
        super().__init__(master, theme, size, size, **kw)
        if indeterminate:
            self._spin()

    def _spin(self):
        self.ang = (self.ang + 8) % 360
        self.redraw()
        if self.ind:
            self.after(30, self._spin)

    def _draw(self):
        t = self.theme
        track = t.c("surface_container_high")
        if self.ind:
            progress_ring(self, 0, 0, self.W, STROKE, self.ang, 100, t.c("primary"),
                          track=track)
        else:
            progress_ring(self, 0, 0, self.W, STROKE, 0,
                          max(1, 360 * self.value), t.c("primary"), track=track)

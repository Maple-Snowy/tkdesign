"""MCircularProgress - MD3 circular progress (stroke 4dp, AA ring)."""
import tkinter as tk

from .._utils import progress_ring
from ._base import MW

STROKE = 4


class MCircularProgress(MW):
    def __init__(self, master, theme, value=0.5, size=40, indeterminate=False, **kw):
        self.value = value
        self.ind = indeterminate
        self.ang = 0
        self._job = None
        super().__init__(master, theme, size, size, **kw)
        self.bind("<Destroy>", self._cancel, add="+")
        if indeterminate:
            self._spin()

    def _cancel(self, _e=None):
        if self._job is not None:
            try:
                self.after_cancel(self._job)
            except Exception:
                pass
            self._job = None

    def _spin(self):
        try:
            self.ang = (self.ang + 8) % 360
            self.redraw()
            if self.ind:
                self._job = self.after(30, self._spin)
        except tk.TclError:
            self._job = None

    def _draw(self):
        t = self.theme
        track = t.c("surface_container_highest")
        if self.ind:
            progress_ring(self, 0, 0, self.W, STROKE, self.ang, 100, t.c("primary"),
                          track=track)
        else:
            progress_ring(self, 0, 0, self.W, STROKE, 0,
                          max(1, 360 * self.value), t.c("primary"), track=track)

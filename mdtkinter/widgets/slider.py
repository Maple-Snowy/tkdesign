"""MSlider - MD3 slider (track 4dp, handle 16dp at rest, 44dp while dragging).

Inactive track = surface-container-highest, active track = primary. The value
label shows while dragging or when show_value is set.
"""
from .._utils import round_rect, oval
from ..motion import Tween, DURATION, EASE, lerp
from ..tokens import font
from ._base import MW

HANDLE = 16          # resting
HANDLE_DRAG = 44     # while dragging (official active-handle)
H = 48


class MSlider(MW):
    def __init__(self, master, theme, value=0.5, minimum=0.0, maximum=1.0, width=300,
                 show_value=False, on_change=None, **kw):
        self.value = value
        self.min = minimum
        self.max = maximum
        self.show_value = show_value
        self.on_change = on_change
        self._hr = HANDLE
        self._drag = False
        self._tw = Tween(self)
        super().__init__(master, theme, width, H, **kw)
        self.bind("<Button-1>", self._press)
        self.bind("<B1-Motion>", self._set)
        self.bind("<ButtonRelease-1>", self._release)

    def _press(self, e):
        self._drag = True
        start = self._hr
        self._tw.start(lambda p: self._set_hr(lerp(start, HANDLE_DRAG, p)),
                       DURATION["short2"], EASE["standard_decelerate"])
        self._set(e)

    def _release(self, e):
        self._drag = False
        start = self._hr
        self._tw.start(lambda p: self._set_hr(lerp(start, HANDLE, p)),
                       DURATION["short3"], EASE["standard"])
        self.redraw()

    def _set_hr(self, r):
        self._hr = r
        self.redraw()

    def _set(self, e):
        x = e.x
        frac = max(0.0, min(1.0, (x - HANDLE_DRAG / 2) / (self.W - HANDLE_DRAG)))
        self.value = self.min + (self.max - self.min) * frac
        self.redraw()
        if self.on_change:
            self.on_change(self.value)

    def _draw(self):
        t = self.theme
        y = self.H / 2
        frac = (self.value - self.min) / (self.max - self.min) if self.max != self.min else 0
        tx = frac * (self.W - 2)
        round_rect(self, 1, y - 2, self.W - 1, y + 2, 2, fill=t.c("surface_container_highest"))
        if tx > 2:
            round_rect(self, 1, y - 2, tx, y + 2, 2, fill=t.c("primary"))
        r = self._hr / 2
        oval(self, tx - r, y - r, tx + r, y + r, fill=t.c("primary"), outline="")
        if self.show_value or self._drag:
            self.create_text(min(max(tx, 12), self.W - 12), 8,
                             text=str(round(self.value, 2)),
                             font=font("label-small"), fill=t.c("on_surface"))

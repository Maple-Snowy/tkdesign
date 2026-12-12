"""MSlider - MD3 slider (track 4dp, thumb 20dp, handle 8dp, draggable)."""
from .._utils import round_rect, oval
from ..tokens import font
from ._base import MW

THUMB, HANDLE = 20, 8


class MSlider(MW):
    def __init__(self, master, theme, value=0.5, minimum=0.0, maximum=1.0, width=300,
                 show_value=False, on_change=None, **kw):
        self.value = value
        self.min = minimum
        self.max = maximum
        self.show_value = show_value
        self.on_change = on_change
        super().__init__(master, theme, width, 44 if show_value else 32, **kw)
        self.bind("<Button-1>", lambda e: self._set(e.x))
        self.bind("<B1-Motion>", lambda e: self._set(e.x))

    def _set(self, x):
        frac = max(0.0, min(1.0, x / (self.W - 2)))
        self.value = self.min + (self.max - self.min) * frac
        self.redraw()
        if self.on_change:
            self.on_change(self.value)

    def _draw(self):
        t = self.theme
        y = (self.H - 12) if self.show_value else (self.H / 2)
        frac = (self.value - self.min) / (self.max - self.min) if self.max != self.min else 0
        tx = frac * (self.W - 2)
        round_rect(self, 1, y - 2, self.W - 1, y + 2, 2, fill=t.c("surface_container_high"))
        if tx > 2:
            round_rect(self, 1, y - 2, tx, y + 2, 2, fill=t.c("primary"))
        oval(self, tx - THUMB / 2, y - THUMB / 2, tx + THUMB / 2, y + THUMB / 2,
             fill=t.c("primary"), outline="")
        oval(self, tx - HANDLE / 2, y - HANDLE / 2, tx + HANDLE / 2, y + HANDLE / 2,
             fill=t.c("on_primary"), outline="", bg=t.c("primary"))
        if self.show_value:
            self.create_text(min(max(tx, 12), self.W - 12), 10, text=str(round(self.value, 2)),
                             font=font("label-small"), fill=t.c("on_surface"))

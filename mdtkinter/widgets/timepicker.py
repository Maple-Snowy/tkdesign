"""MTimePicker - MD3 time picker clock face (numbers, hour/minute hands, AM/PM)."""
import math
from .._utils import oval
from ..tokens import font
from ._base import MW

R = 92


class MTimePicker(MW):
    def __init__(self, master, theme, hour=3, minute=30, pm=False, size=220, on_change=None, **kw):
        self.hour = hour
        self.minute = minute
        self.pm = pm
        self.on_change = on_change
        self.cx = size / 2
        self.cy = size / 2
        super().__init__(master, theme, size, size + 44, **kw)
        self.bind("<ButtonRelease-1>", lambda e: self._pm())

    def _pm(self, e):
        self.pm = not self.pm
        self.redraw()
        if self.on_change:
            self.on_change(self.hour, self.minute, self.pm)

    def _pt(self, angle_deg, radius):
        a = math.radians(angle_deg - 90)
        return (self.cx + radius * math.cos(a), self.cy + radius * math.sin(a))

    def _draw(self):
        t = self.theme
        s = self.W
        oval(self, 2, 2, s - 2, s - 2, outline=t.c("outline"), width=2)
        for h in range(1, 13):
            nx, ny = self._pt(h * 30, R - 34)
            sel = (h % 12) == (self.hour % 12)
            if sel:
                # selected hour: primary circle (official 24dp)
                oval(self, nx - 14, ny - 14, nx + 14, ny + 14, fill=t.c("primary"), outline="")
                self.create_text(nx, ny, text=str(h), font=font("title-medium"),
                                 fill=t.c("on_primary"))
            else:
                self.create_text(nx, ny, text=str(h), font=font("title-medium"),
                                 fill=t.c("on_surface"))
        hx_, hy_ = self._pt((self.hour % 12) * 30 + self.minute * 0.5, R * 0.5)
        self.create_line(self.cx, self.cy, hx_, hy_, fill=t.c("primary"), width=4)
        mx_, my_ = self._pt(self.minute * 6, R * 0.75)
        self.create_line(self.cx, self.cy, mx_, my_, fill=t.c("primary"), width=2)
        oval(self, self.cx - 4, self.cy - 4, self.cx + 4, self.cy + 4,
             fill=t.c("primary"), outline="", bg=t.c("surface_container_low"))
        self.create_text(self.cx - 34, s + 22, text="AM", font=font("label-large"),
                         fill=t.c("primary" if not self.pm else "on_surface_variant"))
        self.create_text(self.cx + 34, s + 22, text="PM", font=font("label-large"),
                         fill=t.c("primary" if self.pm else "on_surface_variant"))

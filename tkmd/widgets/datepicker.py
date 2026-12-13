"""MDatePicker - MD3 date picker (month title, weekday header, day grid, selected circle)."""
import calendar
import datetime
from .._utils import oval
from ..tokens import font
from ._base import MW

CELL = 40
GRID_TOP = 64


class MDatePicker(MW):
    def __init__(self, master, theme, year=2026, month=12, day=12, width=320, on_select=None, **kw):
        self.year = year
        self.month = month
        self.sel = day
        self.on_select = on_select
        self.cw = (width - 16) / 7
        super().__init__(master, theme, width, GRID_TOP + CELL * 6 + 16, **kw)
        self.bind("<Button-1>", self._click)

    def _click(self, e):
        if e.y < GRID_TOP:
            return
        col = int((e.x - 8) / self.cw)
        row = int((e.y - GRID_TOP) / CELL)
        cal = calendar.monthcalendar(self.year, self.month)
        if 0 <= row < len(cal) and 0 <= col < 7:
            day = cal[row][col]
            if day:
                self.sel = day
                self.redraw()
                if self.on_select:
                    self.on_select(self.sel)

    def _draw(self):
        t = self.theme
        self.create_text(self.W / 2, 12, anchor="n", text=calendar.month_name[self.month] + " " + str(self.year),
                         font=font("title-medium"), fill=t.c("on_surface"))
        for i, w in enumerate(["S", "M", "T", "W", "T", "F", "S"]):
            self.create_text(8 + self.cw * i + self.cw / 2, 44, text=w,
                             font=font("label-medium"), fill=t.c("on_surface_variant"))
        cal = calendar.monthcalendar(self.year, self.month)
        for r in range(6):
            if r >= len(cal):
                break
            for c in range(7):
                day = cal[r][c]
                if day == 0:
                    continue
                cx = 8 + self.cw * c + self.cw / 2
                cy = GRID_TOP + CELL * r + CELL / 2
                if day == self.sel:
                    oval(self, cx - 18, cy - 18, cx + 18, cy + 18,
                         fill=t.c("primary"), outline="")
                    self.create_text(cx, cy, text=str(day), font=font("body-medium"),
                                     fill=t.c("on_primary"))
                elif (self.year, self.month, day) == (datetime.date.today().year,
                                                      datetime.date.today().month,
                                                      datetime.date.today().day):
                    # today indicator: 1dp outline ring (official spec)
                    oval(self, cx - 18, cy - 18, cx + 18, cy + 18,
                         outline=t.c("outline"), width=1)
                    self.create_text(cx, cy, text=str(day), font=font("body-medium"),
                                     fill=t.c("on_surface"))
                else:
                    self.create_text(cx, cy, text=str(day), font=font("body-medium"),
                                     fill=t.c("on_surface"))

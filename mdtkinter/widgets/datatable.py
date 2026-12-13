"""MDataTable - MD3 data table (header 56dp title-small, rows 52dp body-medium,
dividers 1dp surface-variant, optional selected row)."""
from ..tokens import font
from ._base import MW

HEADER_H = 56
ROW_H = 52


class MDataTable(MW):
    def __init__(self, master, theme, headers, rows, col_widths=None, width=520,
                 selected=None, **kw):
        self.headers = list(headers)
        self.rows = rows
        self.n = len(headers)
        self.col_widths = col_widths or [width // self.n] * self.n
        self.selected = selected
        super().__init__(master, theme, width, HEADER_H + ROW_H * len(rows), **kw)

    def _x(self, i):
        return sum(self.col_widths[:i])

    def _draw(self):
        t = self.theme
        self.create_rectangle(0, 0, self.W, self.H, fill=t.c("surface"), outline="")
        for i, htext in enumerate(self.headers):
            self.create_text(self._x(i) + 16, HEADER_H / 2, anchor="w", text=htext,
                              font=font("title-small"), fill=t.c("on_surface_variant"))
        self.create_line(0, HEADER_H, self.W, HEADER_H, fill=t.c("surface_variant"), width=1)
        for r, row in enumerate(self.rows):
            y0 = HEADER_H + ROW_H * r
            if self.selected is not None and r == self.selected:
                self.create_rectangle(0, y0, self.W, y0 + ROW_H,
                                      fill=t.c("surface_container_highest"), outline="")
            for i, cell in enumerate(row):
                self.create_text(self._x(i) + 16, y0 + ROW_H / 2, anchor="w", text=str(cell),
                                  font=font("body-medium"), fill=t.c("on_surface"))
            self.create_line(0, y0 + ROW_H, self.W, y0 + ROW_H,
                              fill=t.c("surface_variant"), width=1)
        for i in range(1, self.n):
            self.create_line(self._x(i), 0, self._x(i), self.H,
                              fill=t.c("surface_variant"), width=1)

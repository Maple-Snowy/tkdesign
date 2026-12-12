"""MBreadcrumbs - MD3 breadcrumbs (48dp, chevron separators, current = on-surface)."""
from ..tokens import font
from ._base import MW

H = 48


class MBreadcrumbs(MW):
    def __init__(self, master, theme, items, width=600, on_select=None, **kw):
        self.items = list(items)
        self.on_select = on_select
        self.hover = None
        self._x = self._layout()
        super().__init__(master, theme, width, H, **kw)
        self.bind("<Button-1>", self._click)

    def _layout(self):
        xs, x = [], 8
        for it in self.items:
            xs.append(x)
            x += len(it) * 8 + 18
        return xs

    def _click(self, e):
        for i in range(len(self.items) - 1):
            if self._x[i] <= e.x <= self._x[i + 1]:
                if self.on_select:
                    self.on_select(i)
                break

    def _draw(self):
        t = self.theme
        for i, it in enumerate(self.items):
            x = self._x[i]
            last = i == len(self.items) - 1
            self.create_text(x, H / 2, anchor="w", text=it, font=font("body-medium"),
                             fill=t.c("on_surface" if last else "on_surface_variant"))
            if not last:
                self.create_text(x + len(it) * 8 + 4, H / 2, anchor="w", text="\u203a",
                                 font=font("body-medium"), fill=t.c("on_surface_variant"))

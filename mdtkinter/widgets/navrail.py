"""MNavigationRail - MD3 navigation rail (80dp wide, 56x32 active pill)."""
from .._utils import round_rect
from ..ripple import ripple
from ..tokens import font
from ._base import MW

W_RAIL, PILL_W, PILL_H, GAP = 80, 56, 32, 72


class MNavigationRail(MW):
    def __init__(self, master, theme, items, height=None, active=0, on_select=None, **kw):
        self.items = items
        self.active = active
        self.on_select = on_select
        h = height or (len(items) * GAP + 40)
        super().__init__(master, theme, W_RAIL, h, **kw)
        self.bind("<Button-1>", self._click)

    def _click(self, e):
        i = min(len(self.items) - 1, max(0, int((e.y - 20) // GAP)))
        ripple(self, e.x, e.y, self.theme.c("on_secondary_container"), max_r=40)
        if i != self.active:
            self.active = i
            self.redraw()
            if self.on_select:
                self.on_select(i)

    def _draw(self):
        t = self.theme
        self.create_rectangle(0, 0, W_RAIL, self.H, fill=t.c("surface"), outline="")
        self.create_line(W_RAIL - 1, 0, W_RAIL - 1, self.H, fill=t.c("outline_variant"), width=1)
        for i, (label, icon) in enumerate(self.items):
            cy = 20 + i * GAP + PILL_H / 2
            act = i == self.active
            if act:
                round_rect(self, (W_RAIL - PILL_W) / 2, cy - PILL_H / 2,
                           (W_RAIL + PILL_W) / 2, cy + PILL_H / 2, 16,
                           fill=t.c("secondary_container"))
            self.create_text(W_RAIL / 2, cy, text=icon, font=("DejaVu Sans", -20),
                             fill=t.c("on_secondary_container" if act else "on_surface_variant"))
            self.create_text(W_RAIL / 2, cy + PILL_H / 2 + 12, text=label,
                             font=font("label-medium"),
                             fill=t.c("on_secondary_container" if act else "on_surface_variant"))

"""MNavigationRail - MD3 navigation rail (80dp wide, item 88dp,
active indicator = 32x40 secondary-container pill)."""
from .._utils import round_rect
from .. import icons
from ..ripple import ripple
from ..tokens import font
from ._base import MW

W_RAIL, PILL_W, PILL_H, GAP = 80, 32, 40, 88


class MNavigationRail(MW):
    def __init__(self, master, theme, items, height=None, active=0, on_select=None, **kw):
        self.items = items
        self.active = active
        self.on_select = on_select
        h = height or (len(items) * GAP)
        super().__init__(master, theme, W_RAIL, h, elevation=2, **kw)
        self.bind("<Button-1>", self._click)

    def _click(self, e):
        i = min(len(self.items) - 1, max(0, int(e.y // GAP)))
        ripple(self, e.x, e.y, self.theme.c("on_secondary_container"), max_r=40)
        if i != self.active:
            self.active = i
            self.redraw()
            if self.on_select:
                self.on_select(i)

    def _draw(self):
        t = self.theme
        self.create_rectangle(0, 0, W_RAIL, self.H, fill=t.c("surface_container"), outline="")
        for i, (label, icon) in enumerate(self.items):
            top = i * GAP
            icon_cy = top + 36
            act = i == self.active
            if act:
                round_rect(self, (W_RAIL - PILL_W) / 2, top + 16,
                           (W_RAIL + PILL_W) / 2, top + 16 + PILL_H, 16,
                           fill=t.c("secondary_container"))
            if icons.code(icon) is not None:
                icons.draw(self, W_RAIL / 2, icon_cy, icon, -22,
                           t.c("on_secondary_container" if act else "on_surface_variant"))
            else:
                self.create_text(W_RAIL / 2, icon_cy, text=icon, font=("DejaVu Sans", -22),
                                 fill=t.c("on_secondary_container" if act else "on_surface_variant"))
            self.create_text(W_RAIL / 2, top + 64, text=label,
                              font=font("label-medium"),
                              fill=t.c("secondary" if act else "on_surface_variant"))

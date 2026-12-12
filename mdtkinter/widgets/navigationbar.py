"""MNavigationBar - MD3 navigation bar (80dp, active item = 64x32 secondary-container pill)."""
from .._utils import round_rect
from ..ripple import ripple
from ..tokens import font
from ._base import MW

H, PILL_W, PILL_H = 80, 64, 32


class MNavigationBar(MW):
    def __init__(self, master, theme, items, width=480, active=0, on_select=None, **kw):
        self.items = items
        self.active = active
        self.on_select = on_select
        self.iw = width // len(items)
        super().__init__(master, theme, width, H, **kw)
        self.bind("<Button-1>", self._click)

    def _click(self, e):
        i = min(len(self.items) - 1, max(0, e.x // self.iw))
        ripple(self, e.x, e.y, self.theme.c("on_secondary_container"), max_r=56)
        if i != self.active:
            self.active = i
            self.redraw()
            if self.on_select:
                self.on_select(i)

    def _draw(self):
        t = self.theme
        self.create_rectangle(0, 0, self.W, H, fill=t.c("surface"), outline="")
        self.create_line(0, 0, self.W, 0, fill=t.c("outline_variant"), width=1)
        for i, (label, icon) in enumerate(self.items):
            cx = i * self.iw + self.iw / 2
            act = i == self.active
            if act:
                round_rect(self, cx - PILL_W / 2, 12, cx + PILL_W / 2, 12 + PILL_H, 16,
                           fill=t.c("secondary_container"))
                iconc = t.c("on_secondary_container")
            else:
                iconc = t.c("on_surface_variant")
            self.create_text(cx, 28, text=icon, font=("DejaVu Sans", -22), fill=iconc)
            self.create_text(cx, 62, text=label, font=font("label-medium"),
                             fill=t.c("on_secondary_container" if act else "on_surface_variant"))

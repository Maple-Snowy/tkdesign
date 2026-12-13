"""MList - MD3 list (one-line 56 / two-line 72, 24dp icon, body-large label)."""
from .._utils import round_rect, oval, hx, lerp, tohex
from .. import icons
from ..ripple import ripple
from ..tokens import font
from ._base import MW


class MList(MW):
    def __init__(self, master, theme, items, width=360, two_line=False, selected=None,
                 on_select=None, **kw):
        self.items = items
        self.two_line = two_line
        self.selected = selected
        self.on_select = on_select
        self.ih = 72 if two_line else 56
        self.hover = None
        super().__init__(master, theme, width, self.ih * len(items), **kw)
        self.bind("<Motion>", self._motion)
        self.bind("<ButtonRelease-1>", self._click)

    def _idx(self, y):
        return min(len(self.items) - 1, max(0, int(y // self.ih)))

    def _motion(self, e):
        i = self._idx(e.y)
        if i != self.hover:
            self.hover = i
            self.redraw()

    def _click(self, e):
        ripple(self, e.x, e.y, self.theme.c("on_surface_variant"), max_r=90)
        self.selected = self._idx(e.y)
        self.redraw()
        if self.on_select:
            self.on_select(self.selected)

    def _draw(self):
        t = self.theme
        for i, it in enumerate(self.items):
            y0 = i * self.ih
            title = it[0]
            secondary = it[1] if len(it) > 1 and it[1] else None
            icon = it[-1] if len(it) > 2 and it[2] else None
            cy = y0 + self.ih / 2
            if i == self.selected:
                self.create_rectangle(0, y0, self.W, y0 + self.ih,
                                      fill=t.c("secondary_container"), outline="")
            elif i == self.hover:
                self.create_rectangle(0, y0, self.W, y0 + self.ih,
                                      fill=tohex(lerp(hx(t.c("surface")), hx(t.c("on_surface")), 0.08)),
                                      outline="")
            x = 16
            if icon:
                if i in (self.selected, self.hover):
                    oval(self, x, cy - 20, x + 40, cy + 20,
                         fill=t.c("secondary_container"), outline="",
                         bg=t.c("secondary_container"))
                if icons.code(icon) is not None:
                    icons.draw(self, x + 20, cy, icon, -22, t.c("on_surface_variant"))
                else:
                    self.create_text(x + 20, cy, text=icon, font=("DejaVu Sans", -22),
                                     fill=t.c("on_surface_variant"))
                x += 40
            if secondary:
                self.create_text(x, cy - 11, anchor="w", text=title, font=font("body-large"),
                                 fill=t.c("on_surface"))
                self.create_text(x, cy + 12, anchor="w", text=secondary, font=font("body-medium"),
                                 fill=t.c("on_surface_variant"))
            else:
                self.create_text(x, cy, anchor="w", text=title, font=font("body-large"),
                                 fill=t.c("on_surface"))
            if i != len(self.items) - 1:
                self.create_line((56 if icon else 16), y0 + self.ih, self.W - 16, y0 + self.ih,
                                 fill=t.c("outline"), width=1)

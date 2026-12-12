"""MSearchBar - MD3 search bar (56dp, radius 28, surface_container_high)."""
from .._utils import round_rect, oval
from ..ripple import ripple
from ..tokens import FAM, font
from ._base import MW


class MSearchBar(MW):
    def __init__(self, master, theme, placeholder="Search", width=420, on_click=None, **kw):
        self.placeholder = placeholder
        self.on_click = on_click
        super().__init__(master, theme, width, 56, **kw)
        self.bind("<ButtonRelease-1>", self._click)

    def _radius(self):
        return 28

    def _click(self, e):
        ripple(self, e.x, e.y, self.theme.c("on_surface_variant"), max_r=self.W)
        if self.on_click:
            self.on_click()

    def _draw(self):
        t = self.theme
        round_rect(self, 0, 0, self.W, 56, 28, fill=t.c("surface_container_high"))
        # drawn magnifier: a glyph would fall back to a different symbol font
        oval(self, 19, 19, 33, 33, outline=t.c("on_surface_variant"), width=2)
        self.create_line(32, 32, 37, 37, fill=t.c("on_surface_variant"), width=2)
        self.create_text(56, 28, anchor="w", text=self.placeholder,
                         font=font("body-large"), fill=t.c("on_surface_variant"))

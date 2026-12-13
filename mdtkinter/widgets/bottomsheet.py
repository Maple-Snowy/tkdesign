"""MBottomSheet - MD3 modal bottom sheet (top corner 28, surface_container_low, elevation 1)."""
from .._utils import round_rect
from ..tokens import font
from ._base import MW

TOP_R = 28


class MBottomSheet(MW):
    def __init__(self, master, theme, title, body="", width=420, height=260, **kw):
        self.title = title
        self.body = body
        super().__init__(master, theme, width, height, elevation=1, **kw)

    def _radius(self):
        return TOP_R

    def _draw(self):
        t = self.theme
        round_rect(self, 1, 1, self.W - 1, self.H - 1, TOP_R,
                   fill=t.c("surface_container_low"), bg=self.fill_bg())
        self.create_rectangle(1, 1 + TOP_R, self.W - 1, self.H - 1,
                              fill=t.c("surface_container_low"), outline="")
        from ..elevation import mix
        round_rect(self, self.W / 2 - 16, 16, self.W / 2 + 16, 20, 2,
                   fill=mix(t.c("surface_container_low"), t.c("on_surface_variant"), 0.4))
        self.create_text(24, 44, anchor="nw", text=self.title,
                         font=font("title-large"), fill=t.c("on_surface"))
        if self.body:
            self.create_text(24, 84, anchor="nw", text=self.body,
                             font=font("body-medium"), fill=t.c("on_surface_variant"))
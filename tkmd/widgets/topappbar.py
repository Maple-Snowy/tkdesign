"""MTopAppBar - M3 top app bar (64dp, surface, optional elevation on scroll)."""
from ..tokens import FAM, font
from .. import icons
from ._base import MW

H = 64


class MTopAppBar(MW):
    def __init__(self, master, theme, title, width=760, leading=None, trailing=(),
                 center=False, on_leading=None, on_trailing=None, elevation=0, **kw):
        self.title = title
        self.leading = leading
        self.trailing = list(trailing)
        self.center = center
        self.on_leading = on_leading
        self.on_trailing = on_trailing
        super().__init__(master, theme, width, H, elevation=elevation, **kw)
        self.bind("<Button-1>", self._click)

    def _click(self, e):
        if self.leading and 16 <= e.x <= 56 and self.on_leading:
            self.on_leading()
        for i in range(len(self.trailing)):
            cx = self.W - 40 - i * 48
            if cx - 20 <= e.x <= cx + 20 and self.on_trailing and i < len(self.on_trailing) and self.on_trailing[i]:
                self.on_trailing[i]()

    def _draw(self):
        t = self.theme
        self.create_rectangle(0, 0, self.W, H, fill=t.c("surface"), outline="")
        if self.leading:
            if icons.code(self.leading) is not None:
                icons.draw(self, 36, H / 2, self.leading, -22, t.c("on_surface"))
            else:
                self.create_text(36, H / 2, text=self.leading, font=(FAM, -22), fill=t.c("on_surface"))
        if self.center:
            self.create_text(self.W / 2, H / 2, text=self.title, font=font("title-medium"),
                             fill=t.c("on_surface"))
        else:
            self.create_text(72 if self.leading else 24, H / 2, anchor="w", text=self.title,
                             font=font("title-large"), fill=t.c("on_surface"))
        for i, g in enumerate(self.trailing):
            if icons.code(g) is not None:
                icons.draw(self, self.W - 40 - i * 48, H / 2, g, -22, t.c("on_surface_variant"))
            else:
                self.create_text(self.W - 40 - i * 48, H / 2, text=g, font=(FAM, -22),
                                 fill=t.c("on_surface_variant"))

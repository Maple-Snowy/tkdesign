"""MTooltip - MD3 plain tooltip (radius 4, inverse_surface, body-small)."""
from .._utils import round_rect
from ..tokens import font
from ._base import MW


class MTooltip(MW):
    def __init__(self, master, theme, text, **kw):
        self.text = text
        w = 24 + len(text) * 7
        super().__init__(master, theme, w, 24, **kw)

    def _radius(self):
        return 4

    def _draw(self):
        t = self.theme
        round_rect(self, 0, 0, self.W, self.H, 4, fill=t.c("inverse_surface"))
        self.create_text(self.W / 2, self.H / 2, text=self.text,
                         font=font("body-small"), fill=t.c("inverse_on_surface"))

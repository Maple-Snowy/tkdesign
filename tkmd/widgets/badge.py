"""MBadge - MD3 badge (small 6dp dot / large 16dp count on error container)."""
from .._utils import oval
from ..tokens import font
from ._base import MW


class MBadge(MW):
    def __init__(self, master, theme, value=None, anchor_size=24, **kw):
        self.value = value
        big = value is not None
        w = max(16, 10 + len(str(value)) * 8) if big else 6
        super().__init__(master, theme, w, 16 if big else 6, **kw)

    def _draw(self):
        t = self.theme
        if self.value is None:
            oval(self, 0, 0, 6, 6, fill=t.c("error"), outline="")
        else:
            from .._utils import round_rect
            round_rect(self, 0, 0, self.W, 16, 8, fill=t.c("error"))
            self.create_text(self.W / 2, 8, text=str(self.value),
                             font=font("label-small"), fill=t.c("on_error"))

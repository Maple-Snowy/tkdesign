"""MDivider - MD3 divider (1dp, outline_variant, optional inset/full-bleed)."""
from ._base import MW


class MDivider(MW):
    def __init__(self, master, theme, width=300, inset=0, vertical=False, length=None, **kw):
        self.inset = inset
        self.vertical = vertical
        if vertical:
            super().__init__(master, theme, 1, length or 100, **kw)
        else:
            super().__init__(master, theme, width, 1, **kw)

    def _draw(self):
        c = self.theme.c("outline_variant")
        if self.vertical:
            self.create_line(0, 0, 0, self.H, fill=c, width=1)
        else:
            self.create_line(self.inset, 0, self.W - self.inset, 0, fill=c, width=1)

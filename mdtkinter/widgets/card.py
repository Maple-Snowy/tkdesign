"""MCard - MD3 card. Variants per spec:
  outlined  surface, 1dp outline_variant, elevation 0 (lifts to 1 on hover)
  elevated  surface_container_low, elevation 1 (lifts to 2 on hover)
  filled    surface_container_highest, elevation 0 (lifts to 1 on hover)
Corner radius = medium (12dp).
"""
from .._utils import round_rect
from ..tokens import font
from ._base import MW

RADIUS = 12  # md-sys-shape-corner-medium
_VARIANT = {
    "outlined": ("surface", True, 0, 1),
    "elevated": ("surface_container_low", False, 1, 2),
    "filled": ("surface_container_highest", False, 0, 1),
    "container": ("surface_container", True, 0, 1),   # legacy alias
}


class MCard(MW):
    def __init__(self, master, theme, width, height, level="outlined", outlined=None,
                 elevation=None, **kw):
        self.level = level if level in _VARIANT else "outlined"
        token, out, elev, hover_elev = _VARIANT[self.level]
        self._token = token
        self._hover_elev = hover_elev
        self.outlined = out if outlined is None else outlined
        self.elevation = elev if elevation is None else elevation
        super().__init__(master, theme, width, height, elevation=self.elevation,
                         pad_level=self._hover_elev, **kw)
        self._base = self.elevation
        self.bind("<Enter>", self._enter)
        self.bind("<Leave>", self._leave)

    def _radius(self):
        return RADIUS

    def _enter(self, e):
        if not self.theme.dark() and self._hover_elev != self.elevation:
            self.set_elevation(self._hover_elev)

    def _leave(self, e):
        if self.elevation != self._base:
            self.set_elevation(self._base)

    def _draw(self):
        round_rect(self, 1, 1, self.W - 1, self.H - 1, RADIUS,
                   fill=self.theme.c(self._token),
                   outline=(self.theme.c("outline_variant") if self.outlined else None),
                   width=1 if self.outlined else 0, bg=self.fill_bg())

    def text(self, x, y, s, role="body-medium", size=None, color=None, weight=None, anchor="nw"):
        f = font(role) if size is None else (font("body-medium")[0], -size,
                                             weight or "normal")
        if weight and size is None:
            f = (f[0], f[1], weight)
        self.create_text(x, y, anchor=anchor, text=s, font=f,
                         fill=color or self.theme.c("on_surface"))

    def add(self, child, x, y, **kw):
        self.create_window(x, y, anchor="nw", window=child, **kw)

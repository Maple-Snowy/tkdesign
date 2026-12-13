"""MSearchBar - MD3 search bar (56dp, full radius, surface-container-high,
elevation 3, trailing chevron)."""
from .._utils import round_rect, oval, hx, tohex
from ..motion import Tween, DURATION, EASE, lerp, rgb_lerp
from ..ripple import ripple
from ..tokens import font
from ._base import MW


class MSearchBar(MW):
    def __init__(self, master, theme, placeholder="Search", width=420, on_click=None, **kw):
        self.placeholder = placeholder
        self.on_click = on_click
        self._hover = 0.0
        self._tw = Tween(self)
        super().__init__(master, theme, width, 56, elevation=3, **kw)
        self.bind("<ButtonRelease-1>", self._click)
        self.bind("<Enter>", self._enter)
        self.bind("<Leave>", self._leave)

    def _radius(self):
        return 28

    def _enter(self, e):
        self._go(0.08)

    def _leave(self, e):
        self._go(0.0)

    def _go(self, a):
        start = self._hover
        self._tw.start(lambda p: self._set(lerp(start, a, p)),
                       DURATION["short4"], EASE["standard"])

    def _set(self, a):
        self._hover = a
        self.redraw()

    def _click(self, e):
        ripple(self, e.x, e.y, self.theme.c("on_surface_variant"), max_r=self.W)
        if self.on_click:
            self.on_click()

    def _draw(self):
        t = self.theme
        fill = t.c("surface_container_high")
        if self._hover:
            fill = tohex(rgb_lerp(hx(fill), hx(t.c("on_surface_variant")), self._hover))
        round_rect(self, 0, 0, self.W, 56, 28, fill=fill, bg=self.fill_bg())
        # drawn magnifier: a glyph would fall back to a different symbol font
        oval(self, 19, 19, 33, 33, outline=t.c("on_surface_variant"), width=2)
        self.create_line(32, 32, 37, 37, fill=t.c("on_surface_variant"), width=2)
        self.create_text(56, 28, anchor="w", text=self.placeholder,
                         font=font("body-large"), fill=t.c("on_surface_variant"))
        # trailing chevron, drawn not glyphed
        cx = self.W - 28
        self.create_line(cx - 4, 22, cx + 2, 28, fill=t.c("on_surface_variant"), width=2)
        self.create_line(cx + 2, 28, cx + 8, 22, fill=t.c("on_surface_variant"), width=2)

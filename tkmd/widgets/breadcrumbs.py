"""MBreadcrumbs - MD3 breadcrumbs (48dp, chevron 24, current = on-surface,
hover state layer)."""
from .._utils import hx, tohex
from ..motion import Tween, DURATION, EASE, lerp, rgb_lerp
from ..tokens import font
from ._base import MW

H = 48
PAD = 8
GAP = 26   # space taken by a chevron separator


class MBreadcrumbs(MW):
    def __init__(self, master, theme, items, width=600, on_select=None, **kw):
        self.items = list(items)
        self.on_select = on_select
        self.hover = None
        self._hover_amt = 0.0
        self._tw = Tween(self)
        self._x = self._layout()
        super().__init__(master, theme, width, H, **kw)
        self.bind("<Button-1>", self._click)
        self.bind("<Motion>", self._motion)
        self.bind("<Leave>", self._leave)

    def _layout(self):
        xs, x = [], PAD
        for it in self.items:
            xs.append((x, x + len(it) * 8))
            x += len(it) * 8 + GAP
        return xs

    def _idx(self, x):
        for i, (a, b) in enumerate(self._x):
            if a - 4 <= x <= b + 4:
                return i
        return None

    def _motion(self, e):
        i = self._idx(e.x)
        if i != self.hover:
            self.hover = i
            self._go(0.08 if i is not None and i != len(self.items) - 1 else 0.0)

    def _leave(self, e):
        self.hover = None
        self._go(0.0)

    def _go(self, a):
        start = self._hover_amt
        self._tw.start(lambda p: self._set(lerp(start, a, p)),
                       DURATION["short4"], EASE["standard"])

    def _set(self, a):
        self._hover_amt = a
        self.redraw()

    def _click(self, e):
        i = self._idx(e.x)
        if i is not None and i != len(self.items) - 1 and self.on_select:
            self.on_select(i)

    def _draw(self):
        t = self.theme
        for i, it in enumerate(self.items):
            a, b = self._x[i]
            last = i == len(self.items) - 1
            if i == self.hover and not last and self._hover_amt > 0:
                fill = tohex(rgb_lerp(hx(t.c("surface")), hx(t.c("on_surface")), self._hover_amt))
                from .._utils import round_rect
                round_rect(self, a - 8, H / 2 - 20, b + 8, H / 2 + 20, 20, fill=fill)
            self.create_text(a, H / 2, anchor="w", text=it, font=font("body-medium"),
                             fill=t.c("on_surface" if last else "on_surface_variant"))
            if not last:
                # vector chevron (24px slot), symbol fonts differ per platform
                cx = b + GAP / 2
                self.create_line(cx - 3, H / 2 - 5, cx + 3, H / 2,
                                 fill=t.c("on_surface_variant"), width=2)
                self.create_line(cx + 3, H / 2, cx - 3, H / 2 + 5,
                                 fill=t.c("on_surface_variant"), width=2)

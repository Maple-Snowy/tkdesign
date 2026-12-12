"""MCheckbox - MD3 checkbox (18dp, 2dp corner, state layer, focus ring)."""
from .._utils import round_rect, hx, tohex
from ..motion import Tween, DURATION, EASE, lerp, rgb_lerp
from ._base import MW

S = 18


class MCheckbox(MW):
    def __init__(self, master, theme, value=False, on_change=None, **kw):
        self.value = value
        self.on_change = on_change
        self._v = 1.0 if value else 0.0
        self.focus = False
        self._tw = Tween(self)
        super().__init__(master, theme, S, S, **kw)
        self.configure(takefocus=1)
        self.bind("<Button-1>", self._toggle)
        self.bind("<FocusIn>", lambda e: self._focus(True))
        self.bind("<FocusOut>", lambda e: self._focus(False))

    def _radius(self):
        return 2

    def _focus(self, b):
        self.focus = b
        self.redraw()

    def _toggle(self, e=None):
        self.value = not self.value
        target = 1.0 if self.value else 0.0
        start = self._v
        self._tw.start(lambda p: self._setv(lerp(start, target, p)),
                       DURATION["short4"], EASE["standard"])
        if self.on_change:
            self.on_change(self.value)

    def _setv(self, v):
        self._v = v
        self.redraw()

    def _draw(self):
        t = self.theme
        v = self._v
        if self.focus:
            round_rect(self, -3, -3, S + 3, S + 3, 5, outline=t.c("primary"), width=2)
        fill = tohex(rgb_lerp(hx(t.c("surface")), hx(t.c("primary")), v))
        round_rect(self, 0, 0, S, S, 2, fill=fill)
        if v < 1:
            oc = tohex(rgb_lerp(hx(t.c("outline")), hx(t.c("primary")), v))
            round_rect(self, 1, 1, S - 1, S - 1, 2, outline=oc, width=2)
        if v > 0:
            c1 = (7, 12)
            a = t.c("on_primary")

            def sc(p):
                return (c1[0] + (p[0] - c1[0]) * v, c1[1] + (p[1] - c1[1]) * v)
            self.create_line(*sc((4, 9)), *c1, fill=a, width=2)
            self.create_line(*c1, *sc((13, 5)), fill=a, width=2)

"""MRadio - MD3 radio button (20dp ring, 10dp dot, focus ring)."""
from .._utils import oval, hx, tohex
from ..motion import Tween, DURATION, EASE, lerp, rgb_lerp
from ._base import MW

S = 20


class MRadio(MW):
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

    def _focus(self, b):
        self.focus = b
        self.redraw()

    def _toggle(self, e=None):
        self.value = True
        start = self._v
        self._tw.start(lambda p: self._setv(lerp(start, 1.0, p)),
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
            oval(self, -2, -2, S + 2, S + 2, outline=t.c("primary"), width=2)
        ring = tohex(rgb_lerp(hx(t.c("outline")), hx(t.c("primary")), v))
        oval(self, 0, 0, S, S, outline=ring, width=2)
        if v > 0:
            r = lerp(0, 5, v)
            oval(self, 10 - r, 10 - r, 10 + r, 10 + r, fill=t.c("primary"), outline="")

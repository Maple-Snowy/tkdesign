"""MSwitch - MD3 switch (52x32, thumb 16->24dp, state layer, focus ring)."""
from .._utils import round_rect, oval, hx, tohex
from ..motion import Tween, DURATION, EASE, lerp, rgb_lerp
from ._base import MW


class MSwitch(MW):
    def __init__(self, master, theme, value=True, on_change=None, **kw):
        self.value = value
        self.on_change = on_change
        self._v = 1.0 if value else 0.0
        self.focus = False
        self._tw = Tween(self)
        super().__init__(master, theme, 52, 32, **kw)
        self.configure(takefocus=1)
        self.bind("<Button-1>", self._toggle)
        self.bind("<FocusIn>", lambda e: self._focus(True))
        self.bind("<FocusOut>", lambda e: self._focus(False))

    def _radius(self):
        return 16

    def _focus(self, b):
        self.focus = b
        self.redraw()

    def _toggle(self, e=None):
        self.value = not self.value
        target = 1.0 if self.value else 0.0
        start = self._v
        self._tw.start(lambda p: self._setv(lerp(start, target, p)),
                       DURATION["medium1"], EASE["emphasized"])
        if self.on_change:
            self.on_change(self.value)

    def _setv(self, v):
        self._v = v
        self.redraw()

    def _draw(self):
        t = self.theme
        v = self._v
        if self.focus:
            round_rect(self, -3, -3, 55, 35, 19, outline=t.c("primary"), width=2)
        track = tohex(rgb_lerp(hx(t.c("surface_container_high")), hx(t.c("primary")), v))
        round_rect(self, 0, 0, 52, 32, 16, fill=track)
        if v < 1:
            oc = tohex(rgb_lerp(hx(t.c("outline")), hx(t.c("primary")), v))
            round_rect(self, 1, 1, 51, 31, 15, outline=oc, width=2)
        size = lerp(16, 24, v)
        cx = lerp(16, 36, v)
        thc = tohex(rgb_lerp(hx(t.c("outline")), hx(t.c("on_primary")), v))
        oval(self, cx - size / 2, 16 - size / 2, cx + size / 2, 16 + size / 2,
             fill=thc, outline="", bg=track)

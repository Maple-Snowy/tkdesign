"""MRadio - MD3 radio button (20dp icon on a 48dp touch target).

Unselected ring = on-surface-variant, selected = primary with 10dp dot.
Hover: 40dp circular state layer (on-surface 8%). Focus: 3dp secondary ring.
"""
from .._utils import oval, hx, tohex
from ..motion import Tween, DURATION, EASE, lerp, rgb_lerp
from ..tokens import FOCUS_INDICATOR
from ._base import MW

S = 20
CANVAS = 48
STATE_R = 20


class MRadio(MW):
    def __init__(self, master, theme, value=False, on_change=None, **kw):
        self.value = value
        self.on_change = on_change
        self._v = 1.0 if value else 0.0
        self._hover = 0.0
        self.focus = False
        self._tw = Tween(self)
        super().__init__(master, theme, CANVAS, CANVAS, **kw)
        self.configure(takefocus=1)
        self.bind("<Button-1>", self._toggle)
        self.bind("<Enter>", self._enter)
        self.bind("<Leave>", self._leave)
        self.bind("<FocusIn>", lambda e: self.focus_set(True))
        self.bind("<FocusOut>", lambda e: self.focus_set(False))

    def _enter(self, e):
        self._go_hover(0.08)

    def _leave(self, e):
        self._go_hover(0.0)

    def _go_hover(self, a):
        start = self._hover
        self._tw.start(lambda p: self._set_hover(lerp(start, a, p)),
                       DURATION["short4"], EASE["standard"])

    def _set_hover(self, a):
        self._hover = a
        self.redraw()

    def focus_set(self, b):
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
        cx, cy = CANVAS / 2, CANVAS / 2
        sc = t.c("on_primary") if v > 0.5 else t.c("on_surface")
        if self._hover:
            oval(self, cx - STATE_R, cy - STATE_R, cx + STATE_R, cy + STATE_R,
                 fill=totex(rgb_lerp(hx(t.c("surface")), hx(sc), self._hover)))
        if self.focus:
            r = S / 2 + FOCUS_INDICATOR["outer_offset"] + FOCUS_INDICATOR["thickness"] / 2
            oval(self, cx - r, cy - r, cx + r, cy + r,
                 outline=t.c("secondary"), width=FOCUS_INDICATOR["thickness"])
        ring = tohex(rgb_lerp(hx(t.c("on_surface_variant")), hx(t.c("primary")), v))
        oval(self, cx - S / 2, cy - S / 2, cx + S / 2, cy + S / 2, outline=ring, width=2)
        if v > 0:
            r = lerp(0, 5, v)
            oval(self, cx - r, cy - r, cx + r, cy + r, fill=t.c("primary"), outline="")

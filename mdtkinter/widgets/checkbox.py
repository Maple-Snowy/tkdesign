"""MCheckbox - MD3 checkbox.

18dp box, 2dp corner, on a 48dp touch target with the 40dp circular state
layer (hover 8%). Unselected outline = on-surface-variant; selected = primary
with on-primary check. Focus indicator: 3dp secondary ring, 2dp offset.
"""
from .._utils import round_rect, oval, hx, tohex
from ..motion import Tween, DURATION, EASE, lerp, rgb_lerp
from ..tokens import FOCUS_INDICATOR
from ._base import MW

S = 18
CANVAS = 48
STATE_R = 20          # 40dp state-layer circle


class MCheckbox(MW):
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

    def _radius(self):
        return 2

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
        cx, cy = CANVAS / 2, CANVAS / 2
        sc = t.c("on_primary") if v > 0.5 else t.c("on_surface")
        if self._hover:
            oval(self, cx - STATE_R, cy - STATE_R, cx + STATE_R, cy + STATE_R,
                 fill=totex(rgb_lerp(hx(t.c("surface")), hx(sc), self._hover)))
        if self.focus:
            r = 2 + FOCUS_INDICATOR["outer_offset"] + FOCUS_INDICATOR["thickness"] / 2
            round_rect(self, cx - S / 2 - r, cy - S / 2 - r, cx + S / 2 + r, cy + S / 2 + r,
                       2 + FOCUS_INDICATOR["outer_offset"] + FOCUS_INDICATOR["thickness"] / 2,
                       outline=t.c("secondary"), width=FOCUS_INDICATOR["thickness"])
        x0, y0 = cx - S / 2, cy - S / 2
        fill = tohex(rgb_lerp(hx(t.c("surface")), hx(t.c("primary")), v))
        round_rect(self, x0, y0, x0 + S, y0 + S, 2, fill=fill)
        if v < 1:
            oc = tohex(rgb_lerp(hx(t.c("on_surface_variant")), hx(t.c("primary")), v))
            round_rect(self, x0 + 1, y0 + 1, x0 + S - 1, y0 + S - 1, 2, outline=oc, width=2)
        if v > 0:
            c1 = (cx - 1, cy + 1)

            def scp(p):
                return (c1[0] + (p[0] - c1[0]) * v, c1[1] + (p[1] - c1[1]) * v)
            a = t.c("on_primary")
            self.create_line(*scp((cx - 4, cy - 2)), *c1, fill=a, width=2)
            self.create_line(*c1, *scp((cx + 5, cy - 6)), fill=a, width=2)

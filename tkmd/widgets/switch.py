"""MSwitch - MD3 switch (52x32 track, thumb 16 -> 24dp).

Unselected track = surface-container-highest with a 2dp outline and an
outline-coloured thumb; selected track = primary with an on-primary thumb.
Focus: 3dp secondary ring, 2dp offset. Canvas is padded for the focus ring.
"""
from .._utils import round_rect, oval, hx, tohex
from ..motion import Tween, DURATION, EASE, lerp, rgb_lerp
from ..tokens import FOCUS_INDICATOR
from ._base import MW

TW, TH = 52, 32
PADX, PADY = 6, 6


class MSwitch(MW):
    def __init__(self, master, theme, value=True, on_change=None, **kw):
        self.value = value
        self.on_change = on_change
        self._v = 1.0 if value else 0.0
        self.focus = False
        self._tw = Tween(self)
        super().__init__(master, theme, TW + 2 * PADX, TH + 2 * PADY, **kw)
        self.configure(takefocus=1)
        self.bind("<Button-1>", self._toggle)
        self.bind("<FocusIn>", lambda e: self.focus_set(True))
        self.bind("<FocusOut>", lambda e: self.focus_set(False))

    def _radius(self):
        return 16

    def focus_set(self, b):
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
        ox, oy = PADX, PADY
        if self.focus:
            r = 16 + FOCUS_INDICATOR["outer_offset"] + FOCUS_INDICATOR["thickness"] / 2
            round_rect(self, ox - r + 8, oy - r + 4, ox + TW - 8 + r, oy + TH - 4 + r, r,
                       outline=t.c("secondary"), width=FOCUS_INDICATOR["thickness"])
        track = tohex(rgb_lerp(hx(t.c("surface_container_highest")), hx(t.c("primary")), v))
        round_rect(self, ox, oy, ox + TW, oy + TH, 16, fill=track)
        if v < 1:
            oc = tohex(rgb_lerp(hx(t.c("outline")), hx(t.c("primary")), v))
            round_rect(self, ox + 1, oy + 1, ox + TW - 1, oy + TH - 1, 15, outline=oc, width=2)
        size = lerp(16, 24, v)
        cx = lerp(ox + 16, ox + 36, v)
        thc = tohex(rgb_lerp(hx(t.c("outline")), hx(t.c("on_primary")), v))
        oval(self, cx - size / 2, oy + 16 - size / 2, cx + size / 2, oy + 16 + size / 2,
             fill=thc, outline="", bg=track)

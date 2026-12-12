"""MChip - MD3 chips.

mode:
  "assist"      outlined, leading icon, no selection
  "filter"      outlined -> secondary_container + check when selected (default)
  "input"       outlined, trailing dismiss glyph
  "suggestion"  tonal fill, no outline
"""
from .._utils import round_rect, hx, tohex
from ..motion import Tween, DURATION, EASE, rgb_lerp
from ..ripple import ripple
from ..tokens import font
from ._base import MW

RADIUS = 8


class MChip(MW):
    def __init__(self, master, theme, text, selected=False, mode="filter",
                 icon=None, on_change=None, **kw):
        self.text = text
        self.selected = selected
        self.mode = mode
        self.icon = icon
        self.on_change = on_change
        self._v = 1.0 if selected else 0.0
        self._tw = Tween(self)
        lead = 26 if (icon or mode == "filter") else 12
        trail = 26 if mode == "input" else 12
        w = lead + len(text) * 8 + trail + 8
        self._lead, self._trail = lead, trail
        super().__init__(master, theme, w, 32, **kw)
        self.bind("<ButtonRelease-1>", self._toggle)

    def _radius(self):
        return RADIUS

    def _toggle(self, e):
        if self.mode in ("assist", "input"):
            return
        ripple(self, e.x, e.y, self.theme.c("on_surface_variant"), max_r=self.W * 0.7)
        self.selected = not self.selected
        target = 1.0 if self.selected else 0.0
        start = self._v
        self._tw.start(lambda p: self._setv(start + (target - start) * p),
                       DURATION["short4"], EASE["standard"])
        if self.on_change:
            self.on_change(self.selected)

    def _setv(self, v):
        self._v = v
        self.redraw()

    def _draw(self):
        t = self.theme
        v = self._v if self.mode == "filter" else 0.0
        fg = t.c("on_surface_variant")
        if self.mode == "suggestion":
            round_rect(self, 0, 0, self.W, 32, RADIUS, fill=t.c("surface_container"))
        elif v > 0:
            bg = tohex(rgb_lerp(hx(t.c("surface")), hx(t.c("secondary_container")), v))
            round_rect(self, 0, 0, self.W, 32, RADIUS, fill=bg,
                       outline=t.c("secondary_container"), width=1)
        else:
            round_rect(self, 1, 1, self.W - 1, 31, RADIUS, outline=t.c("outline"), width=1)
        if not self.mode == "filter" and not self.icon:
            pass
        if self.mode == "filter" and v > 0:
            c1 = (self._lead - 4, 16)

            def sc(p):
                return (c1[0] + (p[0] - c1[0]) * v, c1[1] + (p[1] - c1[1]) * v)
            self.create_line(*sc((c1[0] - 4, 15)), *sc((c1[0], 20)), fill=fg, width=2)
            self.create_line(*sc((c1[0], 20)), *sc((c1[0] + 6, 12)), fill=fg, width=2)
        elif self.icon:
            self.create_text(self._lead - 6, 16, text=self.icon, font=("DejaVu Sans", -18), fill=fg)
        self.create_text(self._lead + (self.W - self._lead - self._trail) / 2, 16,
                         text=self.text, font=font("label-large"), fill=fg)
        if self.mode == "input":
            self.create_text(self.W - self._trail + 4, 16, text="\u2715",
                             font=font("label-medium"), fill=fg)

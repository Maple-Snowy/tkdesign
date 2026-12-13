"""MChip - MD3 chips.

mode:
  "assist"      flat outline (outline-variant), leading icon 18 primary
  "filter"      outline -> secondary_container + check when selected (default)
  "input"       flat outline, trailing dismiss glyph
  "suggestion"  elevated: surface-container-low, level 1
h32, corner small (8dp), label-large.
"""
from .._utils import round_rect, hx, tohex
from .. import icons
from ..motion import Tween, DURATION, EASE, rgb_lerp
from ..ripple import ripple
from ..tokens import font, STATE
from ._base import MW

RADIUS = 8
H = 32


class MChip(MW):
    def __init__(self, master, theme, text, selected=False, mode="filter",
                 icon=None, on_change=None, **kw):
        self.text = text
        self.selected = selected
        self.mode = mode
        self.icon = icon
        self.on_change = on_change
        self._v = 1.0 if selected else 0.0
        self._hover = 0.0
        self._tw = Tween(self)
        lead = 26 if (icon or mode == "filter") else 12
        trail = 26 if mode == "input" else 12
        w = lead + len(text) * 8 + trail + 8
        self._lead, self._trail = lead, trail
        elev = 1 if mode == "suggestion" else 0
        super().__init__(master, theme, w, H, elevation=elev, **kw)
        self.bind("<ButtonRelease-1>", self._toggle)
        self.bind("<Enter>", self._enter)
        self.bind("<Leave>", self._leave)

    def _radius(self):
        return RADIUS

    def _enter(self, e):
        self._go_hover(STATE["hover"])

    def _leave(self, e):
        self._go_hover(0.0)

    def _go_hover(self, a):
        start = self._hover
        self._tw.start(lambda p: self._set_hover(start + (a - start) * p),
                       DURATION["short4"], EASE["standard"])

    def _set_hover(self, a):
        self._hover = a
        self.redraw()

    def _state_color(self):
        t = self.theme
        if self.mode == "filter" and self._v > 0.5:
            return t.c("on_secondary_container")
        return t.c("on_surface_variant")

    def _toggle(self, e):
        if self.mode in ("assist", "input"):
            return
        ripple(self, e.x, e.y, self._state_color(), max_r=self.W * 0.7)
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
        sc = self._state_color()
        if self.mode == "suggestion":
            base = t.c("surface_container_low")
            if self._hover:
                base = tohex(rgb_lerp(hx(base), hx(sc), self._hover))
            round_rect(self, 0, 0, self.W, H, RADIUS, fill=base, bg=self.fill_bg())
            fg = t.c("on_surface_variant")
        elif v > 0:
            # selected: secondary-container, no outline (official)
            base = tohex(rgb_lerp(hx(t.c("surface")), hx(t.c("secondary_container")), v))
            if self._hover:
                base = tohex(rgb_lerp(hx(base), hx(sc), self._hover))
            round_rect(self, 0, 0, self.W, H, RADIUS, fill=base)
            fg = tohex(rgb_lerp(hx(t.c("on_surface_variant")),
                                hx(t.c("on_secondary_container")), v))
        else:
            fill = tohex(rgb_lerp(hx(t.c("surface")), hx(sc), self._hover)) if self._hover else ""
            round_rect(self, 1, 1, self.W - 1, H - 1, RADIUS, fill=fill,
                       outline=t.c("outline_variant"), width=1)
            fg = t.c("on_surface_variant")
        if self.mode == "filter" and v > 0:
            c1 = (self._lead - 4, 16)

            def scp(p):
                return (c1[0] + (p[0] - c1[0]) * v, c1[1] + (p[1] - c1[1]) * v)
            self.create_line(*scp((c1[0] - 4, 15)), *scp((c1[0], 20)), fill=fg, width=2)
            self.create_line(*scp((c1[0], 20)), *scp((c1[0] + 6, 12)), fill=fg, width=2)
        elif self.icon:
            ic = t.c("on_secondary_container") if (self.mode == "filter" and v > 0.5) else t.c("primary")
            if icons.code(self.icon) is not None:
                icons.draw(self, self._lead - 6, 16, self.icon, -18, ic)
            else:
                self.create_text(self._lead - 6, 16, text=self.icon, font=("DejaVu Sans", -18), fill=ic)
        self.create_text(self._lead + (self.W - self._lead - self._trail) / 2, 16,
                         text=self.text, font=font("label-large"), fill=fg)
        if self.mode == "input":
            if icons.font(-16) is not None:
                icons.draw(self, self.W - self._trail + 4, 16, "close", -16, fg)
            else:
                self.create_text(self.W - self._trail + 4, 16, text="\u2715",
                                 font=font("label-medium"), fill=fg)

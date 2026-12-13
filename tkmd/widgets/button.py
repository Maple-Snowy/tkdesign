"""MButton - MD3 button (filled / tonal / outlined / text).

All standard MD3 buttons are 40dp tall (Material 3 button spec,
Compose M3 ButtonDefaults.MinHeight = 40.dp), fully rounded, and hug
their content: 24dp horizontal padding (12dp for text buttons).
Filled and tonal sit at elevation level 0 and lift to level 1 on
hover; outlined and text stay flat. Pass width=/height= to override.
"""
import tkinter.font as tkfont

from .._utils import round_rect, hx, tohex
from ..motion import Tween, DURATION, EASE, rgb_lerp
from ..ripple import ripple
from ..tokens import font, STATE, FOCUS_INDICATOR
from ._base import MW

FOCUS_TH = FOCUS_INDICATOR["thickness"]
FOCUS_OFF = FOCUS_INDICATOR["outer_offset"]


class MButton(MW):
    def __init__(self, master, theme, text, variant="filled", on_click=None,
                 width=None, height=None, disabled=False, **kw):
        self.text = text
        self.variant = variant
        self.on_click = on_click
        self.disabled = disabled
        self._amt = 0.0
        self.focus = False
        self._tw = Tween(self)
        if height is None:
            height = 40
        if width is None:
            # official: hug content + 24dp horizontal padding (12dp text)
            ft = font("label-large")
            fam, px = ft[0], ft[1]
            m = tkfont.Font(master, family=fam, size=px)
            width = m.measure(text) + (12 if variant == "text" else 24) * 2
        pad = 1 if variant in ("filled", "tonal") else (2 if variant == "elevated" else 0)
        rest = 1 if variant == "elevated" else 0
        super().__init__(master, theme, width, height, elevation=rest, pad_level=pad, **kw)
        self.configure(takefocus=0 if disabled else 1)
        if not disabled:
            self.bind("<Enter>", self._enter)
            self.bind("<Leave>", self._leave)
            self.bind("<ButtonPress-1>", self._press)
            self.bind("<ButtonRelease-1>", self._rel)
            self.bind("<FocusIn>", lambda e: self._focus(True))
            self.bind("<FocusOut>", lambda e: self._focus(False))

    def _radius(self):
        return self.H / 2

    # -- state ---------------------------------------------------------------
    def _state_color(self):
        t = self.theme
        if self.variant == "filled":
            return t.c("on_primary")
        if self.variant == "tonal":
            return t.c("on_secondary_container")
        return t.c("primary")

    def _lift_to(self, on):
        if self.variant == "filled" or self.variant == "tonal":
            lvl = 1 if on else 0
        elif self.variant == "elevated":
            lvl = 2 if on else 1
        else:
            return
        if lvl != self.elevation and not self.theme.dark():
            self.set_elevation(lvl)

    def _enter(self, e):
        self._go(STATE["hover"])
        self._lift_to(True)

    def _leave(self, e=None):
        self._lift_to(False)
        self._go(STATE["focus"] if self.focus else 0.0)

    def _focus(self, b):
        self.focus = b
        self._go(STATE["focus"] if b else 0.0)

    def _go(self, amt):
        start = self._amt
        self._tw.start(lambda p: self._set(start + (amt - start) * p),
                       DURATION["short4"], EASE["standard"])

    def _set(self, a):
        self._amt = a
        self.redraw()

    def _press(self, e):
        self._go(STATE["pressed"])
        ripple(self, e.x, e.y, self._state_color(), max_r=self.W)

    def _rel(self, e):
        self._go(STATE["focus"] if self.focus else STATE["hover"])
        if self.on_click:
            self.on_click()

    def _over(self, frac):
        t = self.theme
        return tohex(rgb_lerp(hx(t.c("surface")), hx(t.c("on_surface")), frac))

    def _colors(self):
        t = self.theme
        if self.disabled:
            # official: container = on-surface @10%, content = on-surface @38%
            fg = self._over(0.38)
            if self.variant in ("filled", "tonal"):
                return (self._over(0.10), fg, None)
            return (None, fg, self._over(0.10) if self.variant == "outlined" else None)
        if self.variant == "filled":
            base, fg = t.c("primary"), t.c("on_primary")
        elif self.variant == "tonal":
            base, fg = t.c("secondary_container"), t.c("on_secondary_container")
        elif self.variant == "elevated":
            base, fg = t.c("surface_container_low"), t.c("on_surface")
        else:
            base, fg = None, t.c("primary")
        if base and self._amt > 0:
            base = tohex(rgb_lerp(hx(base), hx(self._state_color()), self._amt))
        out = t.c("outline") if self.variant == "outlined" else None
        return base, fg, out

    def _draw(self):
        base, fg, out = self._colors()
        round_rect(self, 0, 0, self.W, self.H, self.H / 2, fill=base, outline=out,
                   width=1 if out else 0)
        if self.focus and not self.disabled:
            # the focus indicator is drawn inside the container: a canvas cannot
            # paint outside its own bounds, so an outer ring would be cut in half
            # on every edge instead of framing the button
            inset = FOCUS_TH / 2.0 + 0.5
            r = self.H / 2 - inset
            round_rect(self, inset, inset, self.W - inset, self.H - inset,
                       r, outline=self.theme.c("secondary"), width=FOCUS_TH)
        self.create_text(self.W / 2, self.H / 2, text=self.text,
                         font=font("label-large"), fill=fg)

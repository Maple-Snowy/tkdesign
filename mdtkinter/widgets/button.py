"""MButton - MD3 button (40dp, full radius, state layer, ripple)."""
from .._utils import round_rect, hx, lerp, tohex
from ..motion import Tween, DURATION, EASE, rgb_lerp
from ..ripple import ripple
from ..tokens import font
from ._base import MW


class MButton(MW):
    def __init__(self, master, theme, text, variant="filled", on_click=None,
                 width=120, height=40, disabled=False, **kw):
        self.text = text
        self.variant = variant
        self.on_click = on_click
        self.disabled = disabled
        self._amt = 0.0
        self.focus = False
        self._tw = Tween(self)
        super().__init__(master, theme, width, height, **kw)
        self.configure(takefocus=0 if disabled else 1)
        if not disabled:
            self.bind("<Enter>", lambda e: self._go(0.08))
            self.bind("<Leave>", lambda e: self._leave)
            self.bind("<ButtonPress-1>", self._press)
            self.bind("<ButtonRelease-1>", self._rel)
            self.bind("<FocusIn>", lambda e: self._focus(True))
            self.bind("<FocusOut>", lambda e: self._focus(False))

    def _radius(self):
        return self.H / 2

    def _leave(self, e=None):
        if not self.focus:
            self._go(0.0)

    def _focus(self, b):
        self.focus = b
        self._go(0.10 if b else 0.0)

    def _go(self, amt):
        start = self._amt
        self._tw.start(lambda p: self._set(start + (amt - start) * p),
                       DURATION["short4"], EASE["standard"])

    def _set(self, a):
        self._amt = a
        self.redraw()

    def _press(self, e):
        self._go(0.10)
        col = self.theme.c("on_primary") if self.variant in ("filled", "tonal") else self.theme.c("primary")
        ripple(self, e.x, e.y, col, max_r=self.W)

    def _rel(self, e):
        self._go(0.10 if self.focus else 0.0)
        if self.on_click:
            self.on_click()

    def _over(self, frac):
        t = self.theme
        return tohex(lerp(hx(t.c("surface")), hx(t.c("on_surface")), frac))

    def _colors(self):
        t = self.theme
        if self.disabled:
            fg = self._over(0.38)
            if self.variant in ("filled", "tonal"):
                return (self._over(0.12), fg, None)
            return (None, fg, self._over(0.12) if self.variant == "outlined" else None)
        if self.variant == "filled":
            base, fg = t.c("primary"), t.c("on_primary")
        elif self.variant == "tonal":
            base, fg = t.c("primary_container"), t.c("on_primary_container")
        else:
            base, fg = None, t.c("primary")
        if base and self._amt > 0:
            base = tohex(rgb_lerp(hx(base), hx(t.c("primary")), self._amt))
        out = t.c("outline") if self.variant == "outlined" else None
        return base, fg, out

    def _draw(self):
        base, fg, out = self._colors()
        round_rect(self, 0, 0, self.W, self.H, self.H / 2, fill=base, outline=out,
                   width=1 if out else 0)
        if self.focus and not self.disabled:
            round_rect(self, -2, -2, self.W + 2, self.H + 2, self.H / 2 + 2,
                       outline=self.theme.c("primary"), width=2)
        self.create_text(self.W / 2, self.H / 2, text=self.text,
                         font=font("label-large"), fill=fg)

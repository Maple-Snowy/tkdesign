"""Theme manager: holds the active scheme palette, registers widgets, applies/switches.

Decoupled from widgets via a registration protocol: widgets call theme.register()
and implement _theme_changed(); Theme never imports any widget.

Three schemes:
  "light"  MD3 baseline light  (surface #FEF7FF - never pure white)
  "dark"   MD3 baseline dark   (surface #141218 - never pure black)
  "black"  true-black / AMOLED (surface #000000, elevation via neutral overlays)
"""
from .tokens import SCHEMES
from . import icons as _icons

ORDER = ("light", "dark", "black")


class Theme:
    def __init__(self, root, mode="light", bg_token="background"):
        self.root = root
        self.mode = mode if mode in SCHEMES else "light"
        self.bg_token = bg_token
        self.widgets = []
        self.container = None
        self.pal = SCHEMES[self.mode]
        _icons.ensure(root)
        self.apply()

    def c(self, name):
        """Return the active value for a color token name."""
        return self.pal[name]

    def apply(self):
        self.pal = SCHEMES[self.mode]
        self.root.configure(bg=self.c(self.bg_token))
        if self.container is not None:
            self.container.configure(bg=self.c(self.bg_token))
        for w in list(self.widgets):
            try:
                w._theme_changed()
            except Exception:
                pass

    def register(self, w):
        self.widgets.append(w)

    def dark(self):
        """True when the scheme is a dark one (dark or black)."""
        return self.mode != "light"

    def set_mode(self, mode):
        if mode in SCHEMES and mode != self.mode:
            self.mode = mode
            self.apply()

    def toggle(self):
        """Cycle light -> dark -> black -> light."""
        self.mode = ORDER[(ORDER.index(self.mode) + 1) % len(ORDER)]
        self.apply()

"""Theme manager for tkfd: scheme palette, compositing, registration.

Two schemes - the official WinUI 3 light and dark palettes. (No "black"
scheme: WinUI 3 has no AMOLED variant of these token sets.)

tkinter has no alpha channel, so semi-transparent token colours are
composited against the scheme background here and handed out as solid
hex; widgets that need to blend over a *different* surface (a state
overlay on a card) can ask for the raw (r, g, b, a) with rgba().
"""
from . import tokens
from . import icons as _icons


def _comp(c, bg):
    """Composite (r, g, b, a) over a background (r, g, b)."""
    if c[3] >= 255:
        return (c[0], c[1], c[2])
    a = c[3] / 255.0
    return tuple(int(bg[i] * (1.0 - a) + c[i] * a + 0.5) for i in range(3))


def _hex(c):
    return "#%02x%02x%02x" % c


class Theme:
    def __init__(self, root, mode="light", container=None):
        self.root = root
        self.mode = mode if mode in tokens.SCHEMES else "light"
        self.container = container
        self.widgets = []
        self.focused = None
        self.pal = tokens.SCHEMES[self.mode]
        self.bg_token = tokens.BG[self.mode]
        _icons.ensure(root)
        self.apply()

    # ---- colour access ------------------------------------------------------
    def bg(self):
        return self.c(self.bg_token)

    def c(self, role):
        """Solid hex for a role, composited over the scheme background."""
        c = self.pal.get(role)
        if c is None:
            return self.bg()
        return _hex(_comp(c, self._bg_rgb))

    def rgba(self, role):
        """Raw (r, g, b, a) for a role."""
        return self.pal.get(role, (0, 0, 0, 0))

    def blend(self, top_role, bottom_hex):
        """Composite a role over an arbitrary surface colour (hex)."""
        c = self.pal.get(top_role)
        if c is None:
            return bottom_hex
        b = (int(bottom_hex[1:3], 16), int(bottom_hex[3:5], 16), int(bottom_hex[5:7], 16))
        return _hex(_comp(c, b))

    # ---- lifecycle -----------------------------------------------------------
    def apply(self):
        self.pal = tokens.SCHEMES[self.mode]
        self.bg_token = tokens.BG[self.mode]
        bg_raw = self.pal.get(self.bg_token, (0, 0, 0, 255))
        self._bg_rgb = (bg_raw[0], bg_raw[1], bg_raw[2])
        try:
            self.root.configure(bg=self.bg())
        except Exception:
            pass
        if self.container is not None:
            try:
                self.container.configure(bg=self.bg())
            except Exception:
                pass
        for w in list(self.widgets):
            try:
                w._theme_changed()
            except Exception:
                pass

    def register(self, w):
        if w not in self.widgets:
            self.widgets.append(w)

    def dark(self):
        return self.mode == "dark"

    def set_mode(self, mode):
        if mode in tokens.SCHEMES and mode != self.mode:
            self.mode = mode
            self.apply()

    def toggle(self):
        self.mode = "dark" if self.mode == "light" else "light"
        self.apply()

    # ---- focus ---------------------------------------------------------------
    def focus(self, w):
        """Mark w as the focus-visual holder (WinUI shows it on pointer + key)."""
        if self.focused is not w:
            old, self.focused = self.focused, w
            if old is not None:
                try:
                    old._set_focus(False)
                except Exception:
                    pass
            if w is not None:
                try:
                    w._set_focus(True)
                except Exception:
                    pass


def _hex_to_rgb(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))

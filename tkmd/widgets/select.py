"""MSelect - MD3 outlined select (56dp, 4dp corner, menu popup, elevation 2 menu)."""
import tkinter as tk
from .._utils import round_rect
from ..tokens import font
from ._base import MW


class MSelect(MW):
    def __init__(self, master, theme, label, options, value=None, width=280, height=56,
                 on_change=None, **kw):
        self.label = label
        self.options = list(options)
        self.value = value if value in options else None
        self.on_change = on_change
        super().__init__(master, theme, width, height, **kw)
        self.bind("<Button-1>", self._open)

    def _radius(self):
        return 4

    def _choose(self, i, v, pop):
        self.value = v
        self.redraw()
        if self.on_change:
            self.on_change(v)
        pop.destroy()

    def _open(self, e):
        from .menu import MMenu
        t = self.theme
        pop = tk.Toplevel(self)
        pop.overrideredirect(True)
        pop.configure(bg=t.c("surface_container"))
        pop.geometry("+%d+%d" % (self.winfo_rootx(), self.winfo_rooty() + self.H))
        m = MMenu(pop, t, self.options, width=self.W,
                  on_select=lambda i, v: self._choose(i, v, pop))
        m.pack()
        m.play_open()

    def _label_w(self):
        import tkinter.font as tkfont
        return tkfont.Font(font=font("body-small")).measure(self.label + "  ")

    def _draw(self):
        t = self.theme
        round_rect(self, 1, 1, self.W - 1, self.H - 1, 4, outline=t.c("outline"), width=1)
        if self.label:
            # label floats on the top border, same as the outlined text field
            self.create_rectangle(11, 0, 11 + self._label_w() + 10, 7,
                                  fill=t.c("surface"), outline="")
            self.create_text(16, 3, anchor="w", text=self.label, font=font("body-small"),
                             fill=t.c("on_surface_variant"))
        self.create_text(16, self.H / 2 + 2, anchor="w", text=(self.value or ""),
                         font=font("body-large"), fill=t.c("on_surface"))
        # drawn rather than a glyph: symbol fonts differ per platform
        cx = self.W - 22
        cy = self.H / 2 + 1
        self.create_polygon(cx - 5, cy - 3, cx + 5, cy - 3, cx, cy + 3,
                            fill=t.c("on_surface_variant"), outline="")
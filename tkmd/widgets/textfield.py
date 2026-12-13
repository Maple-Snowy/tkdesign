"""MTextField - MD3 outlined text field.

56dp container, 4dp corner, body-large 16 input, body-small 12 label that
floats from the vertical centre onto the top border when focused or filled.
Border is 1dp outline -> 2dp primary on focus.
"""
import tkinter as tk
import tkinter.font as tkfont

from .._utils import round_rect
from ..tokens import font
from ._base import MW


class MTextField(MW):
    def __init__(self, master, theme, label="", placeholder="", value="", width=300, height=56, **kw):
        self.label = label
        self.placeholder = placeholder
        self.focus = False
        self._value = value
        super().__init__(master, theme, width, height, **kw)
        self.entry = tk.Entry(self, bd=0, highlightthickness=0, font=font("body-large"),
                              bg=self.theme.c("surface"), fg=self.theme.c("on_surface"),
                              insertbackground=self.theme.c("primary"))
        self.entry.bind("<FocusIn>", lambda e: self._set_focus(True))
        self.entry.bind("<FocusOut>", lambda e: self._set_focus(False))
        self.entry.bind("<KeyRelease>", lambda e: self.redraw())
        if self._value:
            self.entry.insert(0, self._value)
        self.bind("<Button-1>", self._on_click)
        self.redraw()

    def _radius(self):
        return 4

    def _on_click(self, _e=None):
        # the embedded Entry is unmapped while the label still sits on the
        # input line, and an unmapped window never receives FocusIn: float the
        # label first, then focus, so a plain click starts editing.
        self.focus = True
        self.redraw()
        self.after_idle(self._focus_entry)

    def _focus_entry(self):
        if getattr(self, "entry", None) is not None:
            try:
                self.entry.focus_set()
            except tk.TclError:
                pass

    def _set_focus(self, b):
        self.focus = b
        self.redraw()

    def _theme_changed(self):
        super()._theme_changed()
        self.entry.configure(bg=self.theme.c("surface"), fg=self.theme.c("on_surface"),
                             insertbackground=self.theme.c("primary"))

    def _floated(self):
        e = getattr(self, "entry", None)
        return bool(self.focus or (e is not None and e.get()))

    def _label_w(self):
        return tkfont.Font(font=font("body-small")).measure(self.label + "  ") if self.label else 0

    def _draw(self):
        t = self.theme
        floated = self._floated()
        col = t.c("primary") if self.focus else t.c("outline")
        if getattr(self, "entry", None) is not None:
            win = self.create_window(16, 18, anchor="nw", window=self.entry)
            # an embedded Tk widget always paints above canvas items, so hide it
            # while the label still occupies the input line
            if not floated:
                self.itemconfigure(win, state="hidden")
        round_rect(self, 1, 1, self.W - 1, self.H - 1, 4, outline=col,
                   width=3 if self.focus else 1)
        if self.label:
            if floated:
                lw = self._label_w()
                self.create_rectangle(11, 0, 11 + lw + 10, 7,
                                      fill=t.c("surface"), outline="")
                self.create_text(16, 3, anchor="w", text=self.label,
                                 font=font("body-small"),
                                 fill=t.c("primary") if self.focus else t.c("on_surface_variant"))
            else:
                self.create_text(16, self.H / 2, anchor="w", text=self.label,
                                 font=font("body-large"), fill=t.c("on_surface_variant"))

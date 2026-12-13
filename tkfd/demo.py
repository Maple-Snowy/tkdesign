"""tkfd single-page gallery (python3 -m tkfd).

A scrollable one-page walkthrough of every control in both schemes.
"""
import tkinter as tk

from . import Theme, tokens
from .widgets import (
    MButton, MToggleSwitch, MCheckBox, MRadioButton, RadioGroup,
    MTextBox, MSlider, MCard, MProgressBar, MProgressRing,
    MenuFlyout, ContentDialog, MInfoBar,
)


class _SectionHeader(tk.Canvas):
    def __init__(self, master, theme, text):
        self.theme = theme
        self._text = text
        super(_SectionHeader, self).__init__(master, bg=theme.bg(),
                                             height=30, highlightthickness=0)
        theme.register(self)
        f = tokens.font(self.theme, "body_strong")
        self.create_text(0, 15, text=text, anchor="w", font=f,
                         fill=theme.c("TextFillColorPrimary"))

    def _theme_changed(self):
        self.configure(bg=self.theme.bg())
        self.delete("all")
        f = tokens.font(self.theme, "body_strong")
        self.create_text(0, 15, text=self.text, anchor="w", font=f,
                         fill=self.theme.c("TextFillColorPrimary"))

    @property
    def text(self):
        return self._text

    @text.setter
    def text(self, v):
        self._text = v


class _ThemedCanvas(tk.Canvas):
    def __init__(self, master, theme, **kw):
        self.theme = theme
        super(_ThemedCanvas, self).__init__(master, bg=theme.bg(),
                                            highlightthickness=0, **kw)
        theme.register(self)

    def _theme_changed(self):
        self.configure(bg=self.theme.bg())


class _ThemedFrame(tk.Frame):
    def __init__(self, master, theme, **kw):
        self.theme = theme
        super(_ThemedFrame, self).__init__(master, bg=theme.bg(), **kw)
        theme.register(self)

    def _theme_changed(self):
        self.configure(bg=self.theme.bg())


def _section(parent, theme, title, height=40):
    h = _SectionHeader(parent, theme, title)
    h.pack(fill="x", pady=(18, 6))
    row = _ThemedFrame(parent, theme, height=height)
    row.pack(fill="x")
    row.configure(height=height)
    return row


def build_gallery(root, theme):
    wrap = _ThemedCanvas(root, theme)
    scroll = tk.Scrollbar(root, orient="vertical", command=wrap.yview)
    inner = _ThemedFrame(wrap, theme, width=560)
    win_id = wrap.create_window(0, 0, window=inner, anchor="nw")
    wrap.configure(yscrollcommand=scroll.set)
    wrap.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")
    wrap.bind("<Configure>", lambda e: wrap.itemconfigure(win_id, width=e.width))
    inner.bind("<Configure>", lambda e: wrap.configure(scrollregion=wrap.bbox("all")))

    t = _ThemedCanvas(inner, theme, height=52)
    t.pack(fill="x")
    f_title = tokens.font(theme, "title")
    t.create_text(0, 26, text="tkfd - Fluent for Tk", anchor="w", font=f_title,
                  fill=theme.c("TextFillColorPrimary"))

    row = _section(inner, theme, "Button", 40)
    MButton(row, theme, "Default", on_click=lambda: None).place(x=0, y=0)
    MButton(row, theme, "Standard", variant="standard").place(x=110, y=0)
    MButton(row, theme, "Translucent", variant="transparent").place(x=220, y=0)
    MButton(row, theme, "Accent", variant="accent").place(x=330, y=0)
    MButton(row, theme, "Disabled", enabled=False).place(x=430, y=0)

    row = _section(inner, theme, "ToggleSwitch", 56)
    MToggleSwitch(row, theme, "Notifications", value=True).place(x=0, y=0)
    MToggleSwitch(row, theme, "Off", value=False).place(x=0, y=28)

    row = _section(inner, theme, "CheckBox / RadioButton", 60)
    MCheckBox(row, theme, "Checked", value=True).place(x=0, y=0)
    MCheckBox(row, theme, "Unchecked").place(x=0, y=28)
    grp = RadioGroup()
    MRadioButton(row, theme, "Option A", value=True, group=grp).place(x=220, y=0)
    MRadioButton(row, theme, "Option B", group=grp).place(x=220, y=28)

    row = _section(inner, theme, "TextBox", 84)
    MTextBox(row, theme, placeholder="Enter text...", value="Hello Fluent").place(x=0, y=0)
    MTextBox(row, theme, placeholder="Disabled", enabled=False).place(x=0, y=44)

    row = _section(inner, theme, "Slider", 40)
    MSlider(row, theme, value=40, width=360).place(x=0, y=10)

    row = _section(inner, theme, "Progress", 84)
    MProgressBar(row, theme, width=360, value=0.4).place(x=0, y=0)
    MProgressBar(row, theme, width=360).place(x=0, y=16)
    MProgressRing(row, theme, size=20).place(x=0, y=44)
    MProgressRing(row, theme, size=32, value=0.6).place(x=40, y=40)

    row = _section(inner, theme, "Card", 92)
    MCard(row, theme, title="Card title", subtitle="Card subtitle",
          width=360, height=84).place(x=0, y=0)

    row = _section(inner, theme, "InfoBar", 128)
    MInfoBar(row, theme, severity="success", title="Saved", width=360).place(x=0, y=0)
    MInfoBar(row, theme, severity="error", title="Upload failed",
             message="Check your connection and retry.", width=360).place(x=0, y=64)

    row = _section(inner, theme, "Menu / Dialog / Theme", 40)
    MButton(row, theme, "Menu...", on_click=lambda: _open_menu(root, theme)).place(x=0, y=0)
    MButton(row, theme, "Dialog...", on_click=lambda: _open_dialog(theme)).place(x=100, y=0)
    MButton(row, theme, "Toggle theme", on_click=theme.toggle).place(x=200, y=0)
    return wrap


def _open_menu(root, theme):
    MenuFlyout(theme, [
        {"text": "New item", "icon": "+"},
        {"text": "Rename", "icon": "~"},
        {"sep": True},
        {"text": "Delete", "icon": "x"},
    ], width=180).show_at(root.winfo_pointerx() - 60, root.winfo_rooty() + 240)


def _open_dialog(theme):
    ContentDialog(theme, title="Confirm",
                  body="This is a WinUI 3 styled content dialog.",
                  primary_text="OK", secondary_text="Cancel").show(block=True)


def main():
    root = tk.Tk()
    root.geometry("1140x720")
    root.minsize(560, 480)
    theme = Theme(root)
    build_gallery(root, theme)
    root.mainloop()


if __name__ == "__main__":
    main()

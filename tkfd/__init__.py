"""tkfd - a Fluent Design (WinUI 3) theme for Tk.

Independently implemented companion to tkmd: same canvas-rasterisation
technique, but every token value, state colour, geometry and animation
parameter comes from the official WinUI 3 framework theme resources -
no shared code with tkmd by design.

    import tkinter as tk
    import tkfd

    root = tk.Tk()
    theme = tkfd.Theme(root)
    tkfd.MButton(root, theme, "Click me").pack(padx=16, pady=16)
    root.mainloop()
"""
__version__ = "0.1.0"

from . import tokens
from .theme import Theme
from .widgets import (
    MW, MButton, MToggleSwitch, MCheckBox, MRadioButton, RadioGroup,
    MTextBox, MSlider, MCard, MProgressBar, MProgressRing,
    MMenu, MenuFlyout, ContentDialog, MTooltip, MInfoBar,
)

__all__ = [
    "__version__", "tokens", "Theme",
    "MW", "MButton", "MToggleSwitch", "MCheckBox", "MRadioButton", "RadioGroup",
    "MTextBox", "MSlider", "MCard", "MProgressBar", "MProgressRing",
    "MMenu", "MenuFlyout", "ContentDialog", "MTooltip", "MInfoBar",
]

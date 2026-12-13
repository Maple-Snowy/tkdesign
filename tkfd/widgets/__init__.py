"""tkfd.widgets - Fluent (WinUI 3) widgets for Tk.

Every widget is an MW canvas: theme-registered, dp-sized, re-rendered on
scheme change, with the official WinUI 3 state colours, geometry and
motion. No widget imports another widget, so this module is the only
aggregation point.
"""
from ._base import MW
from .button import MButton
from .toggle_switch import MToggleSwitch
from .checkbox import MCheckBox
from .radio import MRadioButton, RadioGroup
from .textbox import MTextBox
from .slider import MSlider
from .card import MCard
from .progress import MProgressBar, MProgressRing
from .menu import MMenu, MenuFlyout
from .dialog import ContentDialog
from .tooltip import MTooltip
from .infobar import MInfoBar

__all__ = [
    "MW",
    "MButton", "MToggleSwitch", "MCheckBox", "MRadioButton", "RadioGroup",
    "MTextBox", "MSlider", "MCard", "MProgressBar", "MProgressRing",
    "MMenu", "MenuFlyout", "ContentDialog", "MTooltip", "MInfoBar",
]

"""tkmd - zero-dependency Material Design 3 (MD3) theme + hand-drawn widgets for tkinter.

Part of the tkdesign project (home of the MD3 theme ``tkmd``; the Fluent
theme ``tkfd`` will live alongside it as an independent package). The two
theme packages share no code by design.

Only the Python standard library is used. Rounded corners are canvas arcs;
elevation is a real baked shadow (elevation.py) or a 1px outline + surface step;
motion uses the MD3 easing tokens (motion.py).
"""
from .tokens import (LIGHT, DARK, RADII, FAM, SCHEMES, TYPE, ELEVATION, font,
                     SCALE, set_scale, get_scale, STATE, FOCUS_INDICATOR)
from ._utils import round_rect, hx, lerp, tohex
from . import motion
from .motion import EASE, DURATION, Tween, cubic_bezier
from .ripple import ripple
from . import elevation
from . import surface
from .theme import Theme
from .widgets import (
    MW, MButton, MIconButton, MCard, MSwitch, MCheckbox, MRadio, MProgress,
    MCircularProgress, MTextField, MSelect, MSearchBar, MFab, MExtendedFab,
    MChip, MTopAppBar, MTabs, MSegmentedButton, MSlider, MMenu, MMenuFlyout, MDialog,
    MNavigationBar, MNavigationRail, MList, MDataTable, MBreadcrumbs,
    MBottomSheet, MDatePicker, MTimePicker, MDivider, MBadge, MTooltip, snackbar,
)

__version__ = "0.6.0"
__all__ = [
    "LIGHT", "DARK", "RADII", "FAM", "SCHEMES", "TYPE", "ELEVATION", "font",
    "STATE", "FOCUS_INDICATOR",
    "round_rect", "hx", "lerp", "tohex",
    "motion", "EASE", "DURATION", "Tween", "cubic_bezier", "ripple", "elevation",
    "Theme", "MW",
    "MButton", "MIconButton", "MCard", "MSwitch", "MCheckbox", "MRadio",
    "MProgress", "MCircularProgress", "MTextField", "MSelect", "MSearchBar",
    "MFab", "MExtendedFab", "MChip", "MTopAppBar", "MTabs", "MSegmentedButton",
    "MSlider", "MMenu", "MMenuFlyout", "MDialog", "MNavigationBar", "MNavigationRail", "MList",
    "MDataTable", "MBreadcrumbs", "MBottomSheet", "MDatePicker", "MTimePicker",
    "MDivider", "MBadge", "MTooltip", "snackbar",
]
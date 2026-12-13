"""Fluent (WinUI 3) design tokens.

Every colour value is the official token colour from the WinUI 3
framework theme resources (microsoft-ui-xaml, release/2.9cbs,
dev/CommonStyles/Common_themeresources_any.xaml), 8-digit AARRGGBB
where alpha < FF. Theme.c() composites semi-transparent roles over
the scheme background before handing them to tkinter.

Accent: the framework derives SystemAccentColorLight1..3 / Dark1..3
from the system accent. The WinUI default accent is #0078D4 (light)
and #4CC2FF (dark); tints use the Windows accent algorithm (HSL,
lightness +/-0.1/0.2/0.3)."""

ACCENT = {"light": "#0078D4", "dark": "#4CC2FF"}

ACCENT_TINTS = {
    "light": {"light1": "#0894FF", "light2": "#3BAAFF", "light3": "#6EC0FF", "dark1": "#005BA1", "dark2": "#003E6E", "dark3": "#00213B"},
    "dark": {"light1": "#7FD3FF", "light2": "#B2E5FF", "light3": "#E5F6FF", "dark1": "#19B1FF", "dark2": "#0097E5", "dark3": "#0075B2"},
}

# role -> (light, dark) AARRGGBB; official values
_RAW = {
    "AccentFillColorDisabled": ("#37000000", "#28FFFFFF"),
    "AccentTextFillColorDisabled": ("#5C000000", "#5DFFFFFF"),
    "CardBackgroundFillColorDefault": ("#B3FFFFFF", "#0DFFFFFF"),
    "CardBackgroundFillColorSecondary": ("#80F6F6F6", "#08FFFFFF"),
    "CardStrokeColorDefault": ("#0F000000", "#19000000"),
    "CardStrokeColorDefaultSolid": ("#EBEBEB", "#1C1C1C"),
    "ControlAltFillColorDisabled": ("#00FFFFFF", "#00FFFFFF"),
    "ControlAltFillColorQuarternary": ("#18000000", "#12FFFFFF"),
    "ControlAltFillColorSecondary": ("#06000000", "#19000000"),
    "ControlAltFillColorTertiary": ("#0F000000", "#0BFFFFFF"),
    "ControlAltFillColorTransparent": ("#00FFFFFF", "#00FFFFFF"),
    "ControlFillColorDefault": ("#B3FFFFFF", "#0FFFFFFF"),
    "ControlFillColorDisabled": ("#4DF9F9F9", "#0BFFFFFF"),
    "ControlFillColorInputActive": ("#FFFFFF", "#B31E1E1E"),
    "ControlFillColorSecondary": ("#80F9F9F9", "#15FFFFFF"),
    "ControlFillColorTertiary": ("#4DF9F9F9", "#08FFFFFF"),
    "ControlFillColorTransparent": ("#00FFFFFF", "#00FFFFFF"),
    "ControlOnImageFillColorDefault": ("#C9FFFFFF", "#B31C1C1C"),
    "ControlOnImageFillColorDisabled": ("#00FFFFFF", "#1E1E1E"),
    "ControlOnImageFillColorSecondary": ("#F3F3F3", "#1A1A1A"),
    "ControlOnImageFillColorTertiary": ("#EBEBEB", "#131313"),
    "ControlSolidFillColorDefault": ("#FFFFFF", "#454545"),
    "ControlStrokeColorDefault": ("#0F000000", "#12FFFFFF"),
    "ControlStrokeColorForStrongFillWhenOnImage": ("#59FFFFFF", "#6B000000"),
    "ControlStrokeColorOnAccentDefault": ("#14FFFFFF", "#14FFFFFF"),
    "ControlStrokeColorOnAccentDisabled": ("#0F000000", "#33000000"),
    "ControlStrokeColorOnAccentSecondary": ("#66000000", "#23000000"),
    "ControlStrokeColorOnAccentTertiary": ("#37000000", "#37000000"),
    "ControlStrokeColorSecondary": ("#29000000", "#18FFFFFF"),
    "ControlStrongFillColorDefault": ("#72000000", "#8BFFFFFF"),
    "ControlStrongFillColorDisabled": ("#51000000", "#3FFFFFFF"),
    "ControlStrongStrokeColorDefault": ("#72000000", "#8BFFFFFF"),
    "ControlStrongStrokeColorDisabled": ("#37000000", "#28FFFFFF"),
    "DividerStrokeColorDefault": ("#0F000000", "#15FFFFFF"),
    "FocusStrokeColorInner": ("#B3FFFFFF", "#B3000000"),
    "FocusStrokeColorOuter": ("#E4000000", "#FFFFFF"),
    "LayerFillColorAlt": ("#FFFFFF", "#0DFFFFFF"),
    "LayerFillColorDefault": ("#80FFFFFF", "#4C3A3A3A"),
    "LayerOnAccentAcrylicFillColorDefault": ("#40FFFFFF", "#09FFFFFF"),
    "LayerOnAcrylicFillColorDefault": ("#40FFFFFF", "#09FFFFFF"),
    "LayerOnMicaBaseAltFillColorDefault": ("#B3FFFFFF", "#733A3A3A"),
    "LayerOnMicaBaseAltFillColorSecondary": ("#0A000000", "#0FFFFFFF"),
    "LayerOnMicaBaseAltFillColorTertiary": ("#F9F9F9", "#2C2C2C"),
    "LayerOnMicaBaseAltFillColorTransparent": ("#00000000", "#00FFFFFF"),
    "SmokeFillColorDefault": ("#4D000000", "#4D000000"),
    "SolidBackgroundFillColorBase": ("#F3F3F3", "#202020"),
    "SolidBackgroundFillColorBaseAlt": ("#DADADA", "#0A0A0A"),
    "SolidBackgroundFillColorQuarternary": ("#FFFFFF", "#2C2C2C"),
    "SolidBackgroundFillColorSecondary": ("#EEEEEE", "#1C1C1C"),
    "SolidBackgroundFillColorTertiary": ("#F9F9F9", "#282828"),
    "SolidBackgroundFillColorTransparent": ("#00F3F3F3", "#00202020"),
    "SubtleFillColorDisabled": ("#00FFFFFF", "#00FFFFFF"),
    "SubtleFillColorSecondary": ("#09000000", "#0FFFFFFF"),
    "SubtleFillColorTertiary": ("#06000000", "#0AFFFFFF"),
    "SubtleFillColorTransparent": ("#00FFFFFF", "#00FFFFFF"),
    "SurfaceStrokeColorDefault": ("#66757575", "#66757575"),
    "SurfaceStrokeColorFlyout": ("#0F000000", "#33000000"),
    "SurfaceStrokeColorInverse": ("#15FFFFFF", "#0F000000"),
    "SystemFillColorAttentionBackground": ("#80F6F6F6", "#08FFFFFF"),
    "SystemFillColorCaution": ("#9D5D00", "#FCE100"),
    "SystemFillColorCautionBackground": ("#FFF4CE", "#433519"),
    "SystemFillColorCritical": ("#C42B1C", "#FF99A4"),
    "SystemFillColorCriticalBackground": ("#FDE7E9", "#442726"),
    "SystemFillColorNeutral": ("#72000000", "#8BFFFFFF"),
    "SystemFillColorNeutralBackground": ("#06000000", "#08FFFFFF"),
    "SystemFillColorSolidAttentionBackground": ("#F7F7F7", "#2E2E2E"),
    "SystemFillColorSolidNeutral": ("#8A8A8A", "#9D9D9D"),
    "SystemFillColorSolidNeutralBackground": ("#F3F3F3", "#2E2E2E"),
    "SystemFillColorSuccess": ("#0F7B0F", "#6CCB5F"),
    "SystemFillColorSuccessBackground": ("#DFF6DD", "#393D1B"),
    "TextFillColorDisabled": ("#5C000000", "#5DFFFFFF"),
    "TextFillColorInverse": ("#FFFFFF", "#E4000000"),
    "TextFillColorPrimary": ("#E4000000", "#FFFFFF"),
    "TextFillColorSecondary": ("#9E000000", "#C5FFFFFF"),
    "TextFillColorTertiary": ("#72000000", "#87FFFFFF"),
    "TextOnAccentFillColorDisabled": ("#FFFFFF", "#87FFFFFF"),
    "TextOnAccentFillColorPrimary": ("#FFFFFF", "#000000"),
    "TextOnAccentFillColorSecondary": ("#B3FFFFFF", "#80000000"),
    "TextOnAccentFillColorSelectedText": ("#FFFFFF", "#FFFFFF"),
}

# roles wired to SystemAccentColor tints in the framework XAML
_ACCENT_ROLES = {
    "AccentFillColorDefault": ("light2", "dark2"),
    "AccentFillColorSecondary": ("light2", "dark2"),
    "AccentFillColorTertiary": ("light2", "dark2"),
    "AccentTextFillColorPrimary": ("dark2", "light2"),
    "AccentTextFillColorSecondary": ("dark3", "light3"),
    "AccentTextFillColorTertiary": ("dark1", "light1"),
    "SystemFillColorAttention": ("light2", "dark2"),
    "SystemFillColorSolidAttentionBackground": ("dark2", "light2"),
}


# ---------------------------------------------------------------------------
# theme assembly
# ---------------------------------------------------------------------------
def _scheme(mode):
    """role -> (r, g, b, a) for one mode, accent roles resolved."""
    out = {}
    for role, (l, d) in _RAW.items():
        v = l if mode == "light" else d
        if v:
            if len(v) == 9:  # AARRGGBB
                out[role] = (int(v[3:5], 16), int(v[5:7], 16), int(v[7:9], 16), int(v[1:3], 16))
            else:             # RRGGBB
                out[role] = (int(v[1:3], 16), int(v[3:5], 16), int(v[5:7], 16), 255)
        else:
            out[role] = (0, 0, 0, 0)
    for role, (lk, dk) in _ACCENT_ROLES.items():
        key = lk if mode == "light" else dk
        if key is None:
            continue
        c = ACCENT_TINTS[mode][key]
        out[role] = (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255)
    out["AccentFillColorSecondary"] = _with_a(out["AccentFillColorDefault"], 0.9)
    out["AccentFillColorTertiary"] = _with_a(out["AccentFillColorDefault"], 0.8)
    out["AccentFillColorDisabled"] = _with_a(out["AccentFillColorDefault"], 0.16)
    out["AccentTextFillColorDisabled"] = _with_a(out["AccentTextFillColorPrimary"], 0.36)
    return out


def _with_a(c, alpha):
    return (c[0], c[1], c[2], int(255 * alpha))


SCHEMES = {"light": _scheme("light"), "dark": _scheme("dark")}

# roles defined in the framework compiled resources (not in the source XAML)
SCHEMES["light"]["ControlElevationBorder"] = (0, 0, 0, 51)      # #33000000
SCHEMES["light"]["TextControlElevationBorder"] = (0, 0, 0, 51)
SCHEMES["light"]["TextControlElevationBorderFocused"] = SCHEMES["light"]["AccentFillColorDefault"]
SCHEMES["dark"]["ControlElevationBorder"] = (255, 255, 255, 51)  # #33FFFFFF
SCHEMES["dark"]["TextControlElevationBorder"] = (255, 255, 255, 51)
SCHEMES["dark"]["TextControlElevationBorderFocused"] = SCHEMES["dark"]["AccentFillColorDefault"]

# the token each scheme's root/window background takes
BG = {"light": "SolidBackgroundFillColorBase", "dark": "SolidBackgroundFillColorBase"}

# ---------------------------------------------------------------------------
# typography - Fluent 2 scale (WinUI 3 TextBlock styles)
# ---------------------------------------------------------------------------
TYPE = {
    "caption": (12, "normal"),
    "body": (14, "normal"),
    "body_strong": (14, "bold"),
    "body_large": (16, "normal"),
    "body_large_strong": (16, "bold"),
    "subtitle": (20, "bold"),
    "subtitle_strong": (20, "bold"),
    "title": (28, "bold"),
    "title_large": (40, "bold"),
    "display": (68, "normal"),
}

# Font family stack: Segoe UI Variable is the WinUI font; fallbacks keep the
# metrics sane off Windows. Pick the first family tkinter can resolve.
FONT_STACK = ("Segoe UI Variable Text", "Segoe UI", "Helvetica Neue", "DejaVu Sans", "Noto Sans")

# ---------------------------------------------------------------------------
# shape
# ---------------------------------------------------------------------------
CORNER = {
    "control": 4,       # ControlCornerRadius
    "overlay": 8,       # OverlayCornerRadius (flyouts, dialogs, cards)
    "checkbox": 3,      # CheckBox/RadioButton box
    "toggle_knob": 6,   # 12px knob
    "slider_thumb": 10,
}

# ---------------------------------------------------------------------------
# focus visual (WinUI 3 two-ring focus)
# ---------------------------------------------------------------------------
FOCUS = {
    "outer_thickness": 1,
    "outer_offset": 2,
    "inner_thickness": 1,
    "inner_offset": 1,
    "outer": "FocusStrokeColorOuter",
    "inner": "FocusStrokeColorInner",
}

# ---------------------------------------------------------------------------
# elevation (WinUI dp values; see elevation.recipe)
# ---------------------------------------------------------------------------
ELEVATION = {
    "none": 0,
    "card": 2,
    "card_hover": 4,
    "tooltip": 8,
    "flyout": 32,
    "dialog": 32,
    "navigation": 32,
}

# ---------------------------------------------------------------------------
# state roles (which token drives which state)
# ---------------------------------------------------------------------------
STATE = {
    "rest": "ControlFillColorDefault",
    "hover": "ControlFillColorSecondary",
    "pressed": "ControlFillColorTertiary",
    "disabled": "ControlFillColorDisabled",
    "alt_rest": "ControlAltFillColorSecondary",
    "alt_hover": "ControlAltFillColorTertiary",
    "alt_pressed": "ControlAltFillColorQuarternary",
    "alt_disabled": "ControlAltFillColorDisabled",
}

# ---------------------------------------------------------------------------
# device scale (set by Theme or set_scale before building widgets)
# ---------------------------------------------------------------------------
SCALE = 1.0


def font(theme, role, scale=None):
    """tkinter font tuple for a type role."""
    from . import tokens as _t
    size, weight = TYPE[role]
    fam = _pick_family(theme.root)
    if not _has_variable(fam) and weight == "bold":
        return (fam, int(round(size * (scale or _t.SCALE))), "bold")
    return (fam, int(round(size * (scale or _t.SCALE))), "normal")


import tkinter.font as _tkfont


_FAMILY_OK = {}
_VARIABLE_OK = {}


def _pick_family(root):
    try:
        for fam in FONT_STACK:
            if fam not in _FAMILY_OK:
                _FAMILY_OK[fam] = fam in _tkfont.families(root)
            if _FAMILY_OK[fam]:
                return fam
    except Exception:
        pass
    return FONT_STACK[-1]


def _has_variable(fam):
    if fam not in _VARIABLE_OK:
        _VARIABLE_OK[fam] = "Variable" in fam
    return _VARIABLE_OK[fam]


def set_scale(s):
    global SCALE
    SCALE = float(s)

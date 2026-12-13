"""Selection box state colours for CheckBox / RadioButton.

Raw per-theme values from CheckBox_themeresources.xaml (the RadioButton
uses the same box treatment):
  unchecked  fill  #CCFFFFFF / #CCFFFFFF,  border #45000000 / #CCFFFFFF
  hover      fill  #DEFFFFFF / #DEFFFFFF,  border #70000000 / #DEFFFFFF
  pressed    fill  #FF000000 / #FFFFFFFF,  border = fill, glyph inverted
  disabled   fill  #66CACACA / #66FFFFFF,  border #26000000 / #66FFFFFF
  checked    fill  AccentFillColorDefault, glyph TextOnAccentFillColorPrimary
"""
_LIGHT = {
    "off":      ((255, 255, 255, 204), (0, 0, 0, 69)),
    "hover":    ((255, 255, 255, 222), (0, 0, 0, 112)),
    "pressed":  ((0, 0, 0, 255), (0, 0, 0, 255)),
    "disabled": ((202, 202, 202, 102), (0, 0, 0, 38)),
}
_DARK = {
    "off":      ((255, 255, 255, 204), (255, 255, 255, 204)),
    "hover":    ((255, 255, 255, 222), (255, 255, 255, 222)),
    "pressed":  ((255, 255, 255, 255), (255, 255, 255, 255)),
    "disabled": ((255, 255, 255, 102), (255, 255, 255, 102)),
}


def box_colors(theme, state):
    """(fill_rgba, stroke_rgba) for a box state, accent-aware for pressed-light."""
    table = _DARK if theme.dark() else _LIGHT
    fill, stroke = table[state]
    return fill, stroke


def glyph_color(theme, state, checked):
    """Check/dot glyph colour for the state."""
    if state == "disabled":
        return theme.rgba("TextFillColorDisabled")
    if state == "pressed":
        return theme.rgba("TextFillColorPrimary") if theme.dark() else (255, 255, 255, 255)
    if checked:
        return theme.rgba("TextOnAccentFillColorPrimary")
    return (0, 0, 0, 0)


def state_of(w):
    """Map widget hover/pressed/enabled flags to a box state name."""
    if not w.enabled:
        return "disabled"
    if w._pressed:
        return "pressed"
    if w._hover:
        return "hover"
    return "off"

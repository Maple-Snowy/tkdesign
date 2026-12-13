"""Material Design 3 design tokens (color + shape). Pure data, no imports."""

LIGHT = {
    "primary": "#6750A4", "on_primary": "#FFFFFF",
    "primary_container": "#EADDFF", "on_primary_container": "#21005D",
    "secondary": "#625B71", "on_secondary": "#FFFFFF",
    "secondary_container": "#E8DEF8", "on_secondary_container": "#1D192B",
    "tertiary": "#7D5260", "on_tertiary": "#FFFFFF",
    "tertiary_container": "#FFD8E4", "on_tertiary_container": "#31111D",
    "error": "#B3261E", "on_error": "#FFFFFF",
    "error_container": "#F9DEDC", "on_error_container": "#410E0B",
    "surface": "#FEF7FF", "on_surface": "#1D1B20",
    "surface_variant": "#E7E0EC", "on_surface_variant": "#49454F",
    "surface_container": "#F3EDF7", "surface_container_high": "#ECE6F0",
    "surface_container_lowest": "#FFFFFF", "surface_container_low": "#F7F2FA",
    "surface_container_highest": "#E6E0E9",
    "surface_bright": "#FEF7FF", "surface_dim": "#DED8E1",
    "outline": "#79747E", "outline_variant": "#CAC4D0",
    "background": "#FEF7FF", "on_background": "#1D1B20",
    "inverse_surface": "#313033", "inverse_on_surface": "#F4EFF4", "inverse_primary": "#D0BCFF",
    "scrim": "#000000", "shadow": "#000000",
}

DARK = {
    "primary": "#D0BCFF", "on_primary": "#381E72",
    "primary_container": "#4F378B", "on_primary_container": "#EADDFF",
    "secondary": "#CCC2DC", "on_secondary": "#332D41",
    "secondary_container": "#4A4458", "on_secondary_container": "#E8DEF8",
    "tertiary": "#EFB8C8", "on_tertiary": "#492532",
    "tertiary_container": "#633B48", "on_tertiary_container": "#FFD8E4",
    "error": "#F2B8B5", "on_error": "#601410",
    "error_container": "#8C1D18", "on_error_container": "#F9DEDC",
    "surface": "#141218", "on_surface": "#E6E0E9",
    "surface_variant": "#49454F", "on_surface_variant": "#CAC4D0",
    "surface_container": "#211F26", "surface_container_high": "#2B2930",
    "surface_container_lowest": "#0F0D13", "surface_container_low": "#1D1B20",
    "surface_container_highest": "#36343B",
    "surface_bright": "#3B383E", "surface_dim": "#141218",
    "outline": "#938F99", "outline_variant": "#49454F",
    "background": "#141218", "on_background": "#E6E0E9",
    "inverse_surface": "#E6E1E5", "inverse_on_surface": "#313033", "inverse_primary": "#D0BCFF",
    "scrim": "#000000", "shadow": "#000000",
}

# True-black ("AMOLED") variant. MD3 baseline dark uses #141218, but Google apps
# also ship a pure-black mode for OLED panels: background drops to #000000 and the
# elevation hierarchy is carried by neutral surface-container overlays instead.
BLACK = dict(DARK)
BLACK.update({
    "surface": "#000000", "background": "#000000",
    "surface_dim": "#000000", "surface_bright": "#1B1B1B",
    "surface_container_lowest": "#000000", "surface_container_low": "#0A0A0A",
    "surface_container": "#111111", "surface_container_high": "#1A1A1A",
    "surface_container_highest": "#232323",
})

SCHEMES = {"light": LIGHT, "dark": DARK, "black": BLACK}

# Corner radii (dp) per MD3 shape scale.
# MD3 type scale: role -> (size, weight, line-height)
TYPE = {
    "display-large":  (57, "normal", 64),
    "display-medium": (45, "normal", 52),
    "display-small":  (36, "normal", 44),
    "headline-large":  (32, "normal", 40),
    "headline-medium": (28, "normal", 36),
    "headline-small":  (24, "normal", 32),
    "title-large":    (22, "normal", 28),
    "title-medium":   (16, "bold", 24),
    "title-small":    (14, "bold", 20),
    "body-large":     (16, "normal", 24),
    "body-medium":    (14, "normal", 20),
    "body-small":     (12, "normal", 16),
    "label-large":    (14, "bold", 20),
    "label-medium":   (12, "bold", 16),
    "label-small":    (11, "bold", 16),
}

# MD3 elevation: component -> level
ELEVATION = {
    "flat": 0, "card": 1, "card-raised": 3, "menu": 2, "dialog": 3,
    "fab": 3, "sheet": 1, "snackbar": 3, "appbar": 2, "appbar-flat": 0,
}


# Device scale factor: MD3 sizes are dp, screens are px. Set 2.0 on a HiDPI
# display (or for crisp screenshots) and every widget renders at 2x.
SCALE = 1.0


def set_scale(s):
    global SCALE
    SCALE = max(0.5, float(s))
    return SCALE


def get_scale():
    return SCALE


def font(role="body-medium", family=None, scale=1.0):
    """Return a Tk font tuple for an MD3 type role."""
    size, weight, _lh = TYPE.get(role, TYPE["body-medium"])
    fam = family or FAM
    px = -max(1, int(round(size * scale * SCALE)))
    return (fam, px, weight) if weight != "normal" else (fam, px)


RADII = {"xs": 4, "s": 8, "m": 12, "l": 16, "xl": 28}

# Typeface family; falls back to DejaVu Sans (Roboto when installed).
FAM = "DejaVu Sans"
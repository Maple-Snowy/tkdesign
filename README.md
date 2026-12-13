# tkdesign

Zero-dependency **design-system themes + hand-drawn widgets for tkinter**.

One project, multiple independent theme packages - each a complete,
self-contained control set with no shared code between themes:

| Package | Theme | Status |
|---|---|---|
| `tkmd/` | Material Design 3 (Google) | v0.6.0 - 31 components, spec-matched, true-alpha shapes/shadows, official Material Symbols icons |
| `tkfd/` | Fluent Design / WinUI 3 (Microsoft) | v0.2.0 - 15 components, token-matched, true-alpha shapes/shadows, official Fluent System Icons |
| `demo/` | multi-page interactive demo app (MD3 + Fluent) | runs on `tkmd` + `tkfd` |

The two theme packages intentionally share **no** components or internals: if a
widget's logic is identical in both systems, it is simply implemented twice.
This keeps the themes free to diverge as their specs evolve.

```
tkdesign/
├── tkmd/          Material Design 3 theme (tokens, motion, SDF raster, 31 widgets)
├── tkfd/          Fluent/WinUI 3 theme (tokens, motion, SDF raster, 15 widgets)
├── demo/          multi-page GUI demo app; imports tkmd, owns no control code
│   └── main.py
├── tools/         smoke.py / winshot.py / bench.py
├── reference/     spec source clones (gitignored): Google Material + Microsoft Fluent
└── .github/       CI: py3.8-3.13 x linux/windows
```

## tkmd - Material Design 3 for tkinter

Drop it on an existing Tk app and it looks like Material 3: real MD3 tokens,
SDF anti-aliased shapes, baked soft shadows, MD3 motion curves and ripple, in
light / dark / true-black. Pure Python standard library - no Pillow, no
CustomTkinter, nothing to install.

- **31 components** - one file each, no shared mega-module.
- **No third-party deps** - standard library only, at build time and run time.
- **Anti-aliased** - shapes are baked from a signed distance field, because the
  Tk canvas has no AA on X11; edges stay smooth from 6dp to 500dp.
- **Real alpha** - every baked shape and shadow carries an alpha channel, so it
  composites against what is actually underneath. A rounded control no longer
  shows square corner patches, and a shadow is not a tinted rectangle.
- **Shadows belong to the surface** - a widget that is placed on a canvas does
  not reserve a shadow margin (a widget is its own window, so that margin could
  only be an opaque square covering its neighbours); the canvas paints the
  shadow underneath it instead (`tkmd/surface.py`).
- **Real shadows** - the official two MD3 layers (key 30% + ambient 15%) from
  an `erf()` distance field, premultiplied per pixel, no square corners, no
  Pillow. Dark/black schemes draw no shadow - elevation is tonal there.
- **Full token system** - 34 colour roles, 15 type roles, 9 shape steps, the full
  16-step duration scale, 3px/2dp focus indicator, state-layer opacities.
- **Three schemes** - light `#FEF7FF` (never pure white), dark `#141218` (never
  pure black) and true black `#000000` for OLED panels.
- **Motion** - real cubic-bezier solving, a tween engine, and ripple feedback.

Spec conformance details: `SPEC.md`.

## tkfd - Fluent Design (WinUI 3) for tkinter

The WinUI 3 companion. Every token value, state colour, geometry and animation
parameter is taken from the official framework theme resources
(microsoft-ui-xaml, release/2.9cbs): 79 core colours in light and dark,
`ControlCornerRadius 4` / `OverlayCornerRadius 8`, the 83 ms brush transition,
133 ms standard motion on the WinUI easing curve, and the exact
`DropShadowRecipe` (directional + ambient layers, light/dark opacities) used
by every WinUI `DropShadowEffect`.

- **15 components** - Button (default / standard / translucent), ToggleSwitch,
  CheckBox, RadioButton, TextBox, Slider, Card, ProgressBar, ProgressRing,
  MenuFlyout, ContentDialog, Tooltip, InfoBar.
- **Official state behaviour** - 83 ms fill cross-fade, the inverted solid
  press state of the selection boxes, the 20 px toggle-knob slide, the
  2000 ms two-segment indeterminate progress cycle with the WinUI spline,
  and the two-ring focus visual.
- **Shadows in both schemes** - like WinUI, the dark scheme still casts
  (with the higher 0.26 / 0.37 opacities).

```python
import tkinter as tk
import tkfd

root = tk.Tk()
theme = tkfd.Theme(root)          # light | dark
b = tkfd.MButton(root, theme, "Save")
b.pack(padx=16, pady=16)
root.mainloop()
```

Gallery: `python3 -m tkfd`.

## Requirements

| | |
|---|---|
| Python | 3.8 - 3.13 (CI-tested on Linux and Windows) |
| Tk | 8.6+ (`tkinter`, bundled with CPython) |
| Third-party packages | none, at any point |

Icons use the official **Material Symbols** (Google, OFL) and **Fluent System
Icons** (Microsoft, MIT) fonts bundled in `assets/fonts/`. Each package ships
an `icons` module (`tkmd.icons` / `tkfd.icons`) that maps official icon names
to font codepoints; `Theme` auto-registers the bundled font on startup
(best effort: if no writable font directory is available, widgets fall back
to plain-text glyphs). Pass official icon names (e.g. `"menu"`, `"check"`,
`"settings"`) to `MTopAppBar`, `MIconButton`, `MFab`, `MChip`, `MList`,
`MNavigationBar`, `MNavigationRail` and friends.

## Demo app

A multi-page, fully interactive application with **dropdown menus** in the
top bar for engine selection (Material / Fluent) and scheme selection, plus
live re-theming and snackbar / dialog / menu feedback. The demo directory contains **no control
code** - every widget is imported from `tkmd/` or `tkfd/` through a thin
factory adapter (`demo/kit.py`); components that do not exist in the active
engine render a dashed placeholder card, so all 10 pages keep a stable
layout in both engines.

```sh
python demo/main.py                 # Material, light scheme
python demo/main.py --engine fd     # Fluent (WinUI 3), light
python demo/main.py --mode dark     # dark scheme
python demo/main.py --mode black    # true-black (Material only; Fluent maps to dark)
python demo/main.py --scale 2.0     # HiDPI
# headless: xvfb-run -a python demo/main.py
```

Pages: Buttons & FAB - Inputs - Selection - Chips - Cards & Lists - Data table -
Navigation - Overlays & Menus - Pickers - Theme & Tokens.

There is also a single-canvas library gallery: `python3 -m tkmd`.

## Screenshots

The multi-page demo app (`demo/main.py`) - top row: Material Design 3
(tkmd), bottom row: Fluent / WinUI 3 (tkfd) - captured headlessly with
`xvfb-run -a` + ImageMagick `import`:

```sh
xvfb-run -a -s "-screen 0 1140x760x24" python demo/main.py --engine md
xvfb-run -a -s "-screen 0 1140x760x24" python demo/main.py --engine fd --mode dark
```

| | light | dark |
|---|---|---|
| Material Design 3 (tkmd) | ![md light](demo/preview/md_light.png) | ![md dark](demo/preview/md_dark.png) |
| Fluent / WinUI 3 (tkfd) | ![fd light](demo/preview/fd_light.png) | ![fd dark](demo/preview/fd_dark.png) |

## Performance

Measured with `python tools/bench.py` on a 2020-class CPU:

| Operation | Cost |
|---|---|
| rounded shape, 18x18 | 0.08 ms |
| rounded shape, 52x32 | 0.12 ms |
| rounded shape, 540x76 | 2.35 ms |
| same shape again (cache hit) | 0.00 ms |
| shadow, level 3 (540x76) | 148 ms |
| full 40-widget demo, first paint | 1.16 s |

Shapes and shadows are baked once and cached per (size, radius, colour, level),
so a busy screen stays at Tk's native frame rate after the first paint.

## Quick start

```python
import tkinter as tk
import tkmd as m

root = tk.Tk()
th = m.Theme(root, "light")          # light | dark | black
c = tk.Canvas(root, bg=th.c("background"), highlightthickness=0)
c.pack(fill="both", expand=True)

m.MTopAppBar(c, th, "My app", width=900).place(x=0, y=0)
b = m.MButton(c, th, "Save", variant="filled",
              on_click=lambda: m.snackbar(th, "Saved", action="Undo"))
b.place(x=24, y=100)

root.mainloop()
```

## Reference sources

`reference/` (gitignored) holds the spec source this project is matched
against: Google's Material Web + Material Components Android, and Microsoft's
microsoft-ui-xaml (main + release/2.9cbs WinUI 3 control tree) + WinUI-Gallery.

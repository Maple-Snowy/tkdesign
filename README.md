# mdtkinter

Zero-dependency Material Design 3 theme + hand-drawn widgets for **tkinter**.

- **No third-party deps** - only the Python standard library (tkinter).
- **Hand-drawn** - rounded corners via canvas arcs (vector, recolorable, scalable); no bitmaps.
- **Typed + shaped** - 15 type roles, 6 shape steps, 34 colour roles.
- **Three schemes** - light `#FEF7FF` (never pure white), dark `#141218` (never pure black), and true-black `#000000` for OLED.
- **Animated** - MD3 motion: cubic-bezier easing, tween engine, ripple feedback.
- **Real elevation** - soft shadows baked per-pixel (no Pillow), plus the full surface-tier hierarchy.
- **Type scale** - all 15 MD3 type roles, no hardcoded font sizes.

## Layout

```
mdtkinter/
|-- __init__.py        # public API (re-exports everything)
|-- tokens.py          # color / type / shape / elevation tokens (pure data)
|-- _utils.py          # round_rect / hx / lerp / tohex (no theme import)
|-- motion.py          # MD3 easing curves + Tween (after()-driven frames)
|-- ripple.py          # ripple(): expanding fading circle (stipple opacity)
|-- raster.py          # SDF anti-aliased shapes baked to PhotoImage
|-- elevation.py       # baked soft shadows (erf edge, cached PhotoImage)
|-- theme.py           # Theme: palette, widget registry, apply/toggle
|-- demo.py            # runnable showcase (all components)
|-- __main__.py        # python -m mdtkinter
`-- widgets/           # one file per control
    |-- __init__.py     # re-exports all widgets
    |-- _base.py        # MW: theme registry + shadow margin + redraw contract
    |-- button.py       # MButton          filled/tonal/outlined/text
    |-- iconbutton.py   # MIconButton      standard/filled/tonal/outlined
    |-- segmented.py    # MSegmentedButton pill, selected + check
    |-- fab.py          # MFab             56dp, elev 3
    |-- extendedfab.py  # MExtendedFab     56dp tall, icon + label
    |-- card.py         # MCard            outlined/elevated/filled
    |-- chip.py         # MChip            assist/filter/input/suggestion
    |-- switch.py       # MSwitch          52x32, thumb 16->24
    |-- checkbox.py     # MCheckbox        18dp, radius 2
    |-- radio.py        # MRadio           20 ring / 10 dot
    |-- slider.py       # MSlider          track 4, thumb 20, handle 8
    |-- progress.py     # MProgress        linear 4dp
    |-- circular.py     # MCircularProgress stroke 4
    |-- textfield.py    # MTextField       56dp, floating label
    |-- select.py       # MSelect          56dp + menu popup
    |-- searchbar.py    # MSearchBar       56dp, radius 28
    |-- topappbar.py    # MTopAppBar       64dp, title-large
    |-- tabs.py         # MTabs            48dp, 3dp indicator
    |-- menu.py         # MMenu            radius 4, item 40, elev 2
    |-- dialog.py       # MDialog          radius 28, elev 3
    |-- bottomsheet.py  # MBottomSheet     radius 28 top, elev 1
    |-- tooltip.py      # MTooltip         inverse-surface, radius 4
    |-- snackbar.py     # snackbar()       slide in/out, elev 3
    |-- navigationbar.py# MNavigationBar  80dp, pill 64x32
    |-- navrail.py      # MNavigationRail 80dp wide, pill 56x32
    |-- list.py         # MList            56 / 72 dp rows
    |-- datatable.py    # MDataTable       row 56, header label-medium
    |-- breadcrumbs.py  # MBreadcrumbs     48dp, chevron
    |-- datepicker.py   # MDatePicker      month grid, selected circle
    |-- timepicker.py   # MTimePicker      clock face + AM/PM
    |-- divider.py      # MDivider         1dp outline-variant
    `-- badge.py        # MBadge           dot 6 / count 16
```

## Schemes

| Mode | surface / background | Notes |
|---|---|---|
| `light` | `#FEF7FF` | MD3 baseline light. The canvas is never pure white. |
| `dark` | `#141218` | MD3 baseline dark. Not black; elevation reads through surface-container tiers. |
| `black` | `#000000` | True-black / AMOLED. Hierarchy comes from neutral overlays (`#0A0A0A` → `#232323`), since a black shadow on black is invisible. |

```python
th = Theme(root, "black")      # or "light" / "dark"
th.set_mode("dark")            # switch directly
th.toggle()                    # cycle light -> dark -> black -> light
```

## Foundations

Full point-by-point conformance table: [SPEC.md](SPEC.md).

### Typography

All 15 MD3 type roles live in `tokens.TYPE` and are used through `font(role)`;
no widget hardcodes a pixel size.

```python
from mdtkinter import font
label = font("label-large")   # ("DejaVu Sans", -14, "bold")
scale = font("headline-small", scale=0.9)   # for the dialog enter animation
```

### Anti-aliasing

Tk's canvas does not anti-alias arcs or ovals on X11, so 18-56dp shapes came out
visibly stepped. Every rounded rect, circle and progress ring is therefore baked
in `raster.py` from a signed distance field: exact per-pixel coverage, premultiplied
against the surface colour underneath. Blending uses a 64-step LUT per
(foreground, background) pair, so a bake costs ~1ms at 18x18 and ~4ms at 52x32.

```python
from mdtkinter._utils import round_rect, oval, progress_ring
round_rect(c, 0, 0, 120, 40, 8, fill=th.c("primary_container"))
oval(c, 10, 10, 30, 30, outline=th.c("outline"), width=2)
progress_ring(c, 0, 0, 48, 4, start=0, span=270, color=th.c("primary"))
```

When a shape sits on a coloured surface (switch thumb on the track, list icon on
a selected row) pass `bg=` with that colour, otherwise the edge blends toward the
canvas background and leaves a halo.

### Elevation (real shadows)

Tk canvas items have no alpha channel, so shadows are **baked into a PhotoImage**
in `elevation.py`: signed distance field of the rounded rect, an `erf()` soft edge
(the same falloff a gaussian blur gives, but O(1) per pixel), premultiplied against
the known surface colour. Built once per (size, radius, level, surface) and cached.

| Level | sigma | dy | peak opacity | used by |
|---|---|---|---|---|
| 1 | 3.0 | 0.5 | 0.12 | elevated card, bottom sheet |
| 2 | 5.0 | 1.0 | 0.11 | menu |
| 3 | 8.0 | 2.0 | 0.13 | FAB, dialog, snackbar |

`MW(..., elevation=N)` grows the canvas by the shadow margin and shifts every
drawing call automatically, so subclasses keep drawing in local coordinates and
`place(x=..., y=...)` still refers to the visual box.

```python
card = MCard(c, th, 360, 120, level="elevated")   # elevation 1
dlg  = MDialog(c, th, "Confirm")                  # elevation 3 by default
```

On dark surfaces the shadow is invisible (black on near-black) - that matches
MD3, where dark elevation is carried by the surface-container tiers instead.
## Quick start

```python
import tkinter as tk
import mdtkinter as m

root = tk.Tk()
th = m.Theme(root, "dark")        # "light" | "dark"

c = tk.Canvas(root, width=400, height=300, bg=th.c("background"))
c.pack()

m.MButton(c, th, "Save", variant="filled", on_click=lambda: print("ok")).place(x=20, y=20)
m.MCard(c, th, 360, 120).place(x=20, y=80)
sw = m.MSwitch(c, th, True, on_change=lambda v: print("switch", v)); sw.place(x=20, y=220)
m.MTextField(c, th, label="Name").place(x=200, y=200)

th.toggle()    # switch the whole app light<->dark
root.mainloop()
```

## Run the demo

```
python3 -m mdtkinter                       # interactive
python3 -m mdtkinter --mode dark           # start dark
xvfb-run -a python3 -m mdtkinter --shot out.png   # headless screenshot
```

## Motion

Every animation uses the official MD3 motion tokens, implemented in `motion.py` as real
cubic-bezier solving (Newton iteration + bisection), not a lookup approximation:

| Token | Curve |
|---|---|
| `standard`, `emphasized` | `cubic-bezier(0.2, 0, 0, 1)` |
| `emphasized_decelerate` | `cubic-bezier(0.05, 0.7, 0.1, 1)` |
| `emphasized_accelerate` | `cubic-bezier(0.3, 0, 0.8, 0.15)` |
| `linear` | (0, 0, 1, 1) |

Durations: `short2` 150ms, `short4` 200ms, `medium1` 250ms, `medium2` 300ms, `long1` 400ms.

### What animates

| Component | Property | Duration / curve |
|---|---|---|
| `MButton` | state layer 0 -> 8% hover / 10% press | 200ms standard |
| `MSwitch` | thumb 16dp -> 24dp, track surface -> primary | 250ms emphasized |
| `MCheckbox` | fill + 2-segment check draw-on | 200ms standard |
| `MRadio` | inner dot 0 -> 5dp | 200ms standard |
| `MChip` | surface -> secondary-container + check | 200ms standard |
| `MTabs` | indicator slides between tabs | 250ms emphasized |
| `MDialog` | `play_enter()`: scale 0.92 -> 1.0 | 200ms decelerate |
| `MMenu` | `play_open()`: scale 0.96 -> 1.0 from anchor | 150ms decelerate |
| `snackbar` | slides up 16px in, down out | 200ms decel / accel |
| `MCircularProgress` | indeterminate spin | continuous |
| `ripple()` | expanding fading circle (stipple opacity) | 450ms decelerate |

### Using it

```python
from mdtkinter import Tween, EASE, DURATION, ripple

tw = Tween(canvas)
tw.start(lambda p: set_alpha(p), DURATION["medium1"], EASE["emphasized"])
ripple(canvas, x, y, theme.c("primary"), max_r=64)   # self-removing
```

Widgets implement `redraw()` (clear + repaint) rather than bare `_draw()`, so animation
frames never leave trails. Ripple items are lowered beneath the label so text stays readable.

### Verification

```
poc/anim_demo.py    # each control sampled at t = 0/.25/.5/.75/1 + easing curves
poc/ripple_shot.py  # five ripples at different ages in one frame
poc/motion_test.py  # live Tk loop: frame count, monotonicity, end state
```

## Adding a widget

Create `mdtkinter/widgets/mywidget.py`:

```python
from .._utils import round_rect
from ..tokens import FAM
from ._base import MW

class MyWidget(MW):
    def __init__(self, master, theme, **kw):
        super().__init__(master, theme, 100, 40, **kw)

    def _draw(self):
        t = self.theme
        round_rect(self, 0, 0, self.W, self.H, 8, fill=t.c("primary_container"))
```

Then add `from .mywidget import MyWidget` to `widgets/__init__.py` and to the
top-level `__init__.py`.
# MD3 spec conformance

Point-by-point comparison against Google Material Design 3 (material-web +
material-components-android token baselines). "Spec" values are dp unless noted.

## Foundations

| Area | MD3 spec | Implementation | Status |
|---|---|---|---|
| Color roles | 26 core roles per scheme | 34 roles incl. all surface tiers, inverse, scrim, shadow | ✅ |
| Schemes | light `#FEF7FF` / dark `#141218` / true-black `#000000` | all three, `Theme.toggle()` cycles | ✅ |
| Surface tiers | lowest/low/base/high/highest + bright/dim | all present, exact baseline hex | ✅ |
| Type scale | 15 roles, 400/500 weight | `TYPE` table + `font(role)` | ✅ |
| Shape scale | 4 / 8 / 12 / 16 / 28 / full | `RADII`, per-component | ✅ |
| Elevation | levels 0-5 | `elevation.py`: baked erf shadow, cached | ✅ |
| State layers | hover 8%, focus 10%, press 10%, drag 16% | hover/press/focus implemented | ✅ |
| Motion | 5 durations + 4 easing curves | `motion.py`, real cubic-bezier solve | ✅ |
| Device density | dp -> px scale factor | `set_scale()`, widgets author in dp, events delivered in dp | ✅ |
| Anti-aliasing | smooth shape edges | `raster.py`: SDF coverage baked to PhotoImage | ✅ |
| Shape transparency | shapes must not erase what is behind them | uncovered pixels stay transparent, so a fill never punches a hole in its own shadow | ✅ |
| Ripple | expanding fade | `ripple.py`, stipple fade | ⚠️ no true alpha, approximated |
| Focus indicator | 2dp primary ring | Button/Switch/Check/Radio | ✅ |

## Components

| Component | MD3 spec | Implementation | Status |
|---|---|---|---|
| Button | h40, radius full, label-large | ✅ same | ✅ |
| FAB | 56, radius 16, primary-container, elev 3 | ✅ same | ✅ |
| Extended FAB | h56, radius 16, icon+label, elev 3 | ✅ same | ✅ |
| Icon button | 40, icon 24, radius full/12 | ✅ same | ✅ |
| Segmented button | h40, outline, selected secondary-container+check | ✅ same | ✅ |
| Card | radius 4, outlined/elevated/filled | ✅ all three variants | ✅ |
| Checkbox | 18, radius 2 | ✅ | ✅ |
| Radio | 20 ring, 10 dot | ✅ | ✅ |
| Switch | 52x32, thumb 16->24 | ✅ | ✅ |
| Chip | h32, radius 8, 4 variants | ✅ assist/filter/input/suggestion | ✅ |
| Text field | h56, radius 4, floating label, body-large 16 | ✅ same | ✅ |
| Select | h56, radius 4, menu popup | ✅ same | ✅ |
| Search bar | h56, radius 28, surface-container-high | ✅ same | ✅ |
| Slider | track 4, thumb 20, handle 8 | ✅ same | ✅ |
| Progress linear | track 4, radius 2 | ✅ determinate+indeterminate | ✅ |
| Progress circular | stroke 4 | ✅ determinate+indeterminate | ✅ |
| Tabs | h48, indicator 3, active primary-container | ✅ same | ✅ |
| Top app bar | h64, title-large | ✅ same | ✅ |
| Navigation bar | h80, pill 64x32 | ✅ same | ✅ |
| Navigation rail | w80, pill 56x32 | ✅ same | ✅ |
| List | 56 one-line / 72 two-line | ✅ same | ✅ |
| Divider | 1dp outline-variant | ✅ inset support | ✅ |
| Badge | dot 6 / count 16 | ✅ both | ✅ |
| Menu | radius 4, item 40, elev 2 | ✅ same | ✅ |
| Dialog | radius 28, elev 3, min-w 280 | ✅ same | ✅ |
| Bottom sheet | radius 28 top, elev 1 | ✅ same | ✅ |
| Snackbar | radius 4, inverse-surface, elev 3 | ✅ same | ✅ |
| Tooltip (plain) | radius 4, inverse-surface | ✅ same | ✅ |
| Data table | row 56 | ✅ same | ✅ |
| Date picker | day cell 40, selected = primary circle | ✅ same | ✅ |
| Time picker | clock face, AM/PM | ✅ same | ✅ |
| Breadcrumbs | h48, chevron | ✅ | ✅ |

## Deliberate deviations

| Item | Why |
|---|---|
| Ripple opacity | Tk canvas has no alpha; approximated with 4-step stipple. No API exists for true per-pixel alpha on a canvas item. |
| Shadow alpha | Same constraint, solved by baking with PhotoImage (real per-pixel values, premultiplied on the known surface colour). |
| Fonts | No bundled typeface; uses the system `DejaVu Sans`. Set `FAM` in tokens.py to change globally. |
| RTL | Not implemented (no bidi layout in Tk canvas). |
| Density | Only default density; no compact mode. |

## Not implemented (out of core scope)

Data table sorting/pagination, date range picker, time input field, rich tooltip,
carousel, bottom app bar, banner, drawer, side sheet, and adaptive layouts.
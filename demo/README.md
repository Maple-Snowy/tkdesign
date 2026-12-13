# tkmd studio

A standard, self-contained, **multi-page interactive demo application** for
[tkmd](https://github.com/Maple-Snowy/tkmd) - Material Design 3 for
Python tkinter, rendered with zero third-party dependencies (pure hand-drawn
Canvas, SDF-baked two-layer official shadows, MD3 motion).

## Run

Requires Python 3.8+ with Tk (the system Tk on Windows/macOS; `python3-tk` on
Debian/Ubuntu).

```sh
python main.py                 # light scheme
python main.py --mode dark     # dark scheme
python main.py --mode black    # true-black (AMOLED)
python main.py --scale 2.0     # HiDPI
```

On Linux without a display server: `xvfb-run -a python main.py`.

## Layout

```
tkmd studio
+--------------------------------------------------------+
| top app bar (64dp)                            | gear    |
+----------------+---------------------------------------+
| PAGES          | content page (876x656)               |
|  Buttons & FAB |                                      |
|  Inputs       |  every control, live interaction      |
|  Selection    |                                      |
|  Chips        |                                      |
|  Cards & Lists|                                      |
|  Data table   |                                      |
|  Navigation   |                                      |
|  Overlays     |                                      |
|  Pickers      |                                      |
|  Theme & Tokens                                      |
+----------------+---------------------------------------+
```

## Pages & controls covered

| Page | Controls |
| --- | --- |
| Buttons & FAB | MButton (filled/tonal/outlined/text/elevated/disabled), MIconButton (4 variants), MBadge, MSegmentedButton, MFab, MExtendedFab |
| Inputs | MTextField (floating label), MSelect (menu popup), MSearchBar, MSlider, MProgress, MCircularProgress |
| Selection | MCheckbox, MRadio, MSwitch - all fire on_change snackbars |
| Chips | MChip assist / filter (toggle) / input (clear) / suggestion |
| Cards & Lists | MCard (outlined/elevated), MList (two-line, selectable), MDivider |
| Data table | MDataTable, MBadge, MTooltip |
| Navigation | MTabs (animated 3dp indicator), MNavigationBar, MNavigationRail, MBreadcrumbs |
| Overlays & Menus | MMenu, MBottomSheet, MDialog (triggered, on_action), snackbar with action |
| Pickers | MDatePicker, MTimePicker, MTopAppBar (centered) |
| Theme & Tokens | live scheme switching (light/dark/black), palette preview |

## Files

```
main.py        entry point + multi-page app shell
tkmd/     the bundled library (36 modules, no dependencies)
README.md      this file
requirements.txt  (nothing to install - standard library only)
```

# tkdesign studio

A standard, self-contained, **multi-page interactive demo application** with
**dropdown menus** in the top bar to pick the engine and the colour scheme:

- **MD** - [tkmd](https://github.com/Maple-Snowy/tkdesign) Material Design 3
- **FD** - [tkfd](https://github.com/Maple-Snowy/tkdesign) Fluent Design (WinUI 3)

Both render with zero third-party dependencies (pure hand-drawn Canvas,
two-layer official shadows, official motion curves). Switching engines
rebuilds every page; switching schemes re-themes it live. The demo owns no
control code - every widget comes from `tkmd/` / `tkfd/` through `kit.py`, a
thin factory adapter; components missing in the active engine render a
dashed placeholder card.

## Run

Requires Python 3.8+ with Tk (the system Tk on Windows/macOS; `python3-tk` on
Debian/Ubuntu). Run from the repository root so the `tkmd` / `tkfd` packages
are importable.

```sh
python demo/main.py                 # Material, light scheme
python demo/main.py --engine fd     # Fluent (WinUI 3), light
python demo/main.py --mode dark     # dark scheme
python demo/main.py --mode black    # true-black (Material only; Fluent maps to dark)
python demo/main.py --scale 2.0     # HiDPI
```

On Linux without a display server: `xvfb-run -a python demo/main.py`.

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
main.py          entry point + multi-page app shell
kit.py           engine kit: unified factory API over tkmd / tkfd
tkmd/            the Material library (36 modules, no dependencies)
tkfd/            the Fluent library (WinUI 3, no dependencies)
README.md        this file
requirements.txt (nothing to install - standard library only)
```

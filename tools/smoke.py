"""Headless smoke test: build every component, exercise the state changes.

Runs on any OS that has a display (use xvfb-run on Linux).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkinter as tk

import mdtkinter as m


def main():
    root = tk.Tk()
    root.withdraw()
    failures = []
    for mode in ("light", "dark", "black"):
        th = m.Theme(root, mode)
        c = tk.Canvas(root, width=400, height=300)
        c.pack()
        th.container = c
        widgets = [
            m.MButton(c, th, "ok"),
            m.MButton(c, th, "tonal", variant="tonal"),
            m.MIconButton(c, th, "+", variant="filled"),
            m.MCard(c, th, 200, 80, level="elevated"),
            m.MChip(c, th, "chip", selected=True),
            m.MSwitch(c, th, True),
            m.MCheckbox(c, th, True),
            m.MRadio(c, th, True),
            m.MSlider(c, th, 0.4, show_value=True),
            m.MProgress(c, th, 0.5),
            m.MCircularProgress(c, th, 0.5),
            m.MTextField(c, th, label="Name"),
            m.MSelect(c, th, "Pick", ["a", "b"], value="a"),
            m.MSearchBar(c, th, "Search"),
            m.MFab(c, th, "+"),
            m.MExtendedFab(c, th, "Go"),
            m.MTopAppBar(c, th, "Title", width=300),
            m.MTabs(c, th, ["a", "b"], width=300),
            m.MSegmentedButton(c, th, ["a", "b"], width=200),
            m.MMenu(c, th, ["x", "y"], width=160),
            m.MDialog(c, th, "T", body="b", width=240, height=140),
            m.MNavigationBar(c, th, [("A", "+")], width=300),
            m.MNavigationRail(c, th, [("A", "+")]),
            m.MList(c, th, [("row", "sub")], width=300),
            m.MDataTable(c, th, ["a", "b"], [["1", "2"]], width=300),
            m.MBreadcrumbs(c, th, ["a", "b"], width=300),
            m.MBottomSheet(c, th, "Sheet", width=260, height=160),
            m.MDatePicker(c, th, 2026, 12, 12),
            m.MTimePicker(c, th, 3, 30),
            m.MDivider(c, th, width=200),
            m.MBadge(c, th, 3),
            m.MTooltip(c, th, "tip"),
        ]
        for w in widgets:
            try:
                w.redraw()
                w._theme_changed()
            except Exception as exc:
                failures.append("%s / %s: %r" % (mode, w.__class__.__name__, exc))
        # state changes
        try:
            widgets[5]._toggle(None)
            widgets[6]._toggle(None)
            widgets[16]._click(type("E", (), {"x": 10, "y": 10})())
            root.update()
        except Exception as exc:
            failures.append("%s / interaction: %r" % (mode, exc))
    try:
        m.snackbar(m.Theme(root, "light"), "hello", ms=10)
        root.update()
    except Exception as exc:
        failures.append("snackbar: %r" % (exc,))
    root.destroy()

    if failures:
        print("FAIL (%d)" % len(failures))
        for f in failures:
            print("  -", f)
        return 1
    print("smoke OK - all components built in all three schemes")
    return 0


if __name__ == "__main__":
    sys.exit(main())

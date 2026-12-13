#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Demo engine kit - a unified factory API over tkmd and tkfd.

The demo app owns page layout but no control code. This module is the thin
adapter that maps the demo unified calls onto whichever theme engine is
active (Material Design 3 or Fluent/WinUI 3). Components that exist in only
one engine render a placeholder card in the other, so every page keeps a
stable layout across engines.
"""

ROLES = {
    "title":     ("on_surface", "TextFillColorPrimary"),
    "variant":   ("on_surface_variant", "TextFillColorSecondary"),
    "section":   ("primary", "TextFillColorPrimary"),
    "accent":    ("primary", "AccentFillColorDefault"),
    "container": ("secondary_container", "SubtleFillColorSecondary"),
}

FONTS = {
    "label-small":  ("label-small", "caption"),
    "body-small":   ("body-small", "caption"),
    "body-medium":  ("body-medium", "body"),
    "label-large":  ("label-large", "body_strong"),
    "title-small":  ("title-small", "body_strong"),
    # 16dp in MD3; WinUI's nearest *size* is Body Large Strong, not Title (28)
    "title-medium": ("title-medium", "body_large_strong"),
}

BUTTON_STYLE = {
    "standard": ("standard", "default"),
    "filled":   ("filled", "default"),
    "tonal":    ("tonal", "accent"),
    "outlined": ("outlined", "standard"),
    "text":     ("text", "transparent"),
    "elevated": ("elevated", "default"),
}


class MDKit(object):
    name = "md"
    schemes = ("light", "dark", "black")
    label = "Material"

    def __init__(self, root, scheme):
        import tkmd as m
        self.m = m
        self.theme = m.Theme(root, scheme)
        self.on_static = None

    def bg(self):
        return self.theme.c("background")

    def c(self, alias):
        return self.theme.c(ROLES[alias][0])

    def crole(self, role):
        return self.theme.c(role)

    def font(self, alias):
        from tkmd.tokens import font
        return font(self.theme, FONTS[alias][0])

    def version(self):
        return "tkmd " + self.m.__version__

    def scheme(self):
        return self.theme.mode

    def set_scheme(self, scheme):
        self.theme.set_mode(scheme)

    def palette(self):
        return ["primary", "secondary", "tertiary", "surface_container_high"]

    def about(self):
        import sys as _s
        return ("tkmd %s - Material Design 3 for tkinter  |  Python %s"
                % (self.m.__version__, _s.version.split()[0]),
                "Pure standard library, zero dependencies - two-layer official",
                "MD3 shadows, 3px/2dp focus indicator, MD3 motion.",
                "Schemes: light / dark / true black. HiDPI: --scale 2.0")

    def button(self, c, x, y, text, style="filled", on_click=None, enabled=True):
        kw = {"disabled": not enabled} if not enabled else {}
        w = self.m.MButton(c, self.theme, text, variant=BUTTON_STYLE[style][0],
                           on_click=on_click, **kw)
        w.place(x=x, y=y)
        return w

    def icon_name(self, spec):
        return spec[0] if self.name == "md" else spec[1]

    def icon_code(self, name):
        pkg = self.m if self.name == "md" else self.f
        return pkg.icons.code(name)

    def icon_draw(self, w, x, y, name, size, fill, anchor="center"):
        pkg = self.m if self.name == "md" else self.f
        return pkg.icons.draw(w, x, y, name, size, fill, anchor)

    def icon_button(self, c, x, y, glyph, style="standard", on_click=None):
        w = self.m.MIconButton(c, self.theme, self.icon_name(glyph), variant=BUTTON_STYLE[style][0],
                               on_click=on_click)
        w.place(x=x, y=y)
        return w

    def badge(self, c, x, y, n=None):
        w = self.m.MBadge(c, self.theme, n) if n is not None else self.m.MBadge(c, self.theme)
        w.place(x=x, y=y)
        return w

    def fab(self, c, x, y, on_click):
        w = self.m.MFab(c, self.theme, "add", on_click=on_click)
        w.place(x=x, y=y)
        return w

    def extended_fab(self, c, x, y, text, glyph, on_click):
        w = self.m.MExtendedFab(c, self.theme, text, self.icon_name(glyph), on_click=on_click)
        w.place(x=x, y=y)
        return w

    def segmented(self, c, x, y, options, width, selected, on_select):
        w = self.m.MSegmentedButton(c, self.theme, options, width=width,
                                    selected=selected, on_select=on_select)
        w.place(x=x, y=y)
        return w

    def checkbox(self, c, x, y, label, value, on_change=None):
        w = self.m.MCheckbox(c, self.theme, value, on_change=on_change)
        w.place(x=x, y=y)
        self._plain_label(c, x + 64, y + 18, label)
        return w

    def radio(self, c, x, y, label, value, on_change=None, group="default"):
        w = self.m.MRadio(c, self.theme, value, on_change=on_change)
        w.place(x=x, y=y)
        self._plain_label(c, x + 64, y + 18, label)
        return w

    def switch(self, c, x, y, label, value, on_change=None):
        w = self.m.MSwitch(c, self.theme, value, on_change=on_change)
        w.place(x=x, y=y)
        self._plain_label(c, x + 64, y + 18, label)
        return w

    def text_field(self, c, x, y, label, placeholder="", value="", width=360):
        w = self.m.MTextField(c, self.theme, label=label, placeholder=placeholder,
                              value=value, width=width)
        w.place(x=x, y=y)
        return w

    def select(self, c, x, y, label, options, value, width, on_change):
        w = self.m.MSelect(c, self.theme, label, options, value=value,
                           width=width, on_change=on_change)
        w.place(x=x, y=y)
        return w

    def search_bar(self, c, x, y, text, width, on_click):
        w = self.m.MSearchBar(c, self.theme, text, width=width, on_click=on_click)
        w.place(x=x, y=y)
        return w

    def slider(self, c, x, y, fraction, width=700, on_change=None):
        w = self.m.MSlider(c, self.theme, fraction, show_value=True, width=width)
        w.place(x=x, y=y)
        return w

    def progress(self, c, x, y, fraction, width=380):
        if fraction is None:
            w = self.m.MProgress(c, self.theme, indeterminate=True, width=width)
        else:
            w = self.m.MProgress(c, self.theme, fraction, width=width)
        w.place(x=x, y=y)
        return w

    def ring(self, c, x, y, fraction, size=40):
        if fraction is None:
            w = self.m.MCircularProgress(c, self.theme, indeterminate=True, size=size)
        else:
            w = self.m.MCircularProgress(c, self.theme, fraction, size=size)
        w.place(x=x, y=y)
        return w

    def card(self, c, x, y, w, h, title, subtitle, level="outlined"):
        card = self.m.MCard(c, self.theme, w, h, level=level)
        card.text(20, 24, title, role="title-small")
        card.text(20, 52, subtitle, role="body-medium",
                  color=self.c("variant"))
        card.place(x=x, y=y)
        return card

    def menu_preview(self, c, x, y, items, on_select=None):
        w = self.m.MMenu(c, self.theme, items, width=220, selected=2,
                         on_select=on_select)
        w.place(x=x, y=y)
        return w

    def bottom_sheet(self, c, x, y, title, body, w, h):
        w = self.m.MBottomSheet(c, self.theme, title, body=body, width=w, height=h)
        w.place(x=x, y=y)
        return w

    def tabs(self, c, x, y, options, width, active, on_select):
        w = self.m.MTabs(c, self.theme, options, width=width, active=active,
                         on_select=on_select)
        w.place(x=x, y=y)
        return w

    def nav_bar(self, c, x, y, items, width, active, on_select):
        w = self.m.MNavigationBar(c, self.theme, [(l, self.icon_name(g)) for l, g in items],
                                  width=width,
                                  active=active, on_select=on_select)
        w.place(x=x, y=y)
        return w

    def nav_rail(self, c, x, y, items, active, on_select):
        w = self.m.MNavigationRail(c, self.theme, [(l, self.icon_name(g)) for l, g in items],
                                   active=active,
                                   on_select=on_select)
        w.place(x=x, y=y)
        return w

    def breadcrumbs(self, c, x, y, items, width, on_select):
        w = self.m.MBreadcrumbs(c, self.theme, items, width=width, on_select=on_select)
        w.place(x=x, y=y)
        return w

    def list_view(self, c, x, y, rows, width, selected, on_select):
        w = self.m.MList(c, self.theme, [(t, s, self.icon_name(g)) for t, s, g in rows],
                         width=width, two_line=True,
                         selected=selected, on_select=on_select)
        w.place(x=x, y=y)
        return w

    def table(self, c, x, y, header, rows, width):
        w = self.m.MDataTable(c, self.theme, header, rows, width=width)
        w.place(x=x, y=y)
        return w

    def date_picker(self, c, x, y, py, mo, d, width, on_select):
        w = self.m.MDatePicker(c, self.theme, py, mo, d, width=width, on_select=on_select)
        w.place(x=x, y=y)
        return w

    def time_picker(self, c, x, y, h, mi, pm, size, on_change):
        w = self.m.MTimePicker(c, self.theme, h, mi, pm, size=size, on_change=on_change)
        w.place(x=x, y=y)
        return w

    def top_bar_preview(self, c, x, y, title, width, center=False):
        w = self.m.MTopAppBar(c, self.theme, title, width=width, leading="menu",
                              trailing=("more_vert",), center=center)
        w.place(x=x, y=y)
        return w

    def divider(self, c, x, y, width):
        w = self.m.MDivider(c, self.theme, width=width)
        w.place(x=x, y=y)
        return w

    def tooltip(self, c, x, y, text):
        w = self.m.MTooltip(c, self.theme, text)
        w.place(x=x, y=y)
        return w

    def hover_fill(self):
        return self.m.elevation.mix(self.bg(), self.c("title"), 0.08)

    def chip(self, c, x, y, text, mode="assist", icon=None, selected=False):
        kw = {"mode": mode}
        if icon is not None:
            kw["icon"] = self.icon_name(icon)
        if selected:
            kw["selected"] = True
        w = self.m.MChip(c, self.theme, text, **kw)
        w.place(x=x, y=y)
        return w

    def scrim(self, canvas, dismiss=None):
        return self.m.surface.scrim(canvas, dismiss=dismiss)

    def clear_scrim(self, canvas):
        return self.m.surface.clear_scrim(canvas)

    def dialog(self, app, title, body, actions, host=None):
        # a canvas host lets the dialog carry a real shadow instead of the opaque
        # margin that a Frame master forces on it
        master = host if host is not None else app.container
        d = self.m.MDialog(master, self.theme, title, body=body,
                           actions=actions, width=340, height=160,
                           on_action=lambda a: (app.snack("dialog: " + a),
                                                app._close_dialog()))
        # the panel shows its canvas through its rounded corners: over a dimmed
        # page it has to use the dimmed surface, or the corners glare
        frac = getattr(host, "_md_scrim_fraction", None) if host is not None else None
        if frac:
            d.set_backdrop(self.m.surface.dimmed(self.bg(), frac))
        return d

    def snack(self, app, msg, action=None):
        if action:
            self.m.snackbar(self.theme, msg, action=action,
                            on_action=lambda: self.m.snackbar(self.theme,
                                                              "Action: " + action))
        else:
            self.m.snackbar(self.theme, msg)

    def menu_flyout(self, items, on_select=None, width=170, host=None):
        return _KitFlyout("md", self.m.MMenuFlyout(self.theme, items, width=width,
                                                   host=host), on_select)

    def _plain_label(self, c, x, y, text):
        return c.create_text(x, y, anchor="w", text=text,
                             font=self.font("body-medium"), fill=self.c("title"))


class FDKit(object):
    name = "fd"
    schemes = ("light", "dark")
    label = "Fluent"

    def __init__(self, root, scheme):
        import tkfd as f
        self.f = f
        self.theme = f.Theme(root, scheme)
        self._radio_groups = {}
        self.on_static = None

    def bg(self):
        return self.theme.bg()

    def c(self, alias):
        role = ROLES[alias][1]
        return self.theme.c(role) if role else self.bg()

    def crole(self, role):
        return self.theme.c(role)

    def font(self, alias):
        from tkfd import tokens as ft
        return ft.font(self.theme, FONTS[alias][1])

    def version(self):
        return "tkfd " + self.f.__version__

    def scheme(self):
        return self.theme.mode

    def set_scheme(self, scheme):
        self.theme.set_mode(scheme)

    def palette(self):
        return ["AccentFillColorDefault", "ControlFillColorSecondary",
                "CardBackgroundFillColorDefault", "SolidBackgroundFillColorTertiary"]

    def about(self):
        import sys as _s
        return ("tkfd %s - Fluent Design (WinUI 3) for tkinter  |  Python %s"
                % (self.f.__version__, _s.version.split()[0]),
                "Tokens, geometry and motion taken from the official WinUI 3",
                "framework theme resources; 83ms brush + 133ms standard motion,",
                "DropShadowRecipe shadows in both schemes.",
                "Schemes: light / dark. HiDPI: --scale 2.0")

    def button(self, c, x, y, text, style="filled", on_click=None, enabled=True):
        w = self.f.MButton(c, self.theme, text, variant=BUTTON_STYLE[style][1],
                           on_click=on_click, enabled=enabled)
        w.place(x=x, y=y)
        return w

    def icon_name(self, spec):
        return spec[0] if self.name == "md" else spec[1]

    def icon_code(self, name):
        pkg = self.m if self.name == "md" else self.f
        return pkg.icons.code(name)

    def icon_draw(self, w, x, y, name, size, fill, anchor="center"):
        pkg = self.m if self.name == "md" else self.f
        return pkg.icons.draw(w, x, y, name, size, fill, anchor)

    def icon_button(self, c, x, y, glyph, style="standard", on_click=None):
        return self._placeholder(c, x, y, "Icon", 44, 44, caption=False)

    def badge(self, c, x, y, n=None):
        return self._placeholder(c, x, y, "Badge", 120)

    def fab(self, c, x, y, on_click):
        return self._placeholder(c, x, y, "FAB", 104, 56, caption=False)

    def extended_fab(self, c, x, y, text, glyph, on_click):
        return self._placeholder(c, x, y, "Extended FAB", 148, 56)

    def segmented(self, c, x, y, options, width, selected, on_select):
        return self._placeholder(c, x, y, "Segmented button", width)

    def checkbox(self, c, x, y, label, value, on_change=None):
        return self.f.MCheckBox(c, self.theme, text=label, value=value,
                                on_change=on_change)

    def radio(self, c, x, y, label, value, on_change=None, group="default"):
        g = self._radio_groups.get(group)
        if g is None:
            g = self.f.RadioGroup()
            self._radio_groups[group] = g
        return self.f.MRadioButton(c, self.theme, text=label, value=value,
                                   on_change=on_change, group=g)

    def switch(self, c, x, y, label, value, on_change=None):
        return self.f.MToggleSwitch(c, self.theme, text=label, value=value,
                                    on_change=on_change)

    def text_field(self, c, x, y, label, placeholder="", value="", width=360):
        if label:
            self._plain_label(c, x + 2, y - 2, label)
        w = self.f.MTextBox(c, self.theme, placeholder=placeholder,
                            value=value, width=width)
        w.place(x=x, y=y)
        return w

    def select(self, c, x, y, label, options, value, width, on_change):
        return self._placeholder(c, x, y, "ComboBox / Select", width)

    def search_bar(self, c, x, y, text, width, on_click):
        w = self.f.MTextBox(c, self.theme, placeholder=text, width=width)
        w.place(x=x, y=y)
        return w

    def slider(self, c, x, y, fraction, width=700, on_change=None):
        v = 0.0 if fraction is None else fraction * 100.0
        w = self.f.MSlider(c, self.theme, minimum=0, maximum=100, value=v,
                           width=width)
        w.place(x=x, y=y - 10)
        return w

    def progress(self, c, x, y, fraction, width=380):
        w = self.f.MProgressBar(c, self.theme, width=width, value=fraction)
        w.place(x=x, y=y)
        return w

    def ring(self, c, x, y, fraction, size=40):
        w = self.f.MProgressRing(c, self.theme, size=size, value=fraction)
        w.place(x=x, y=y - (size - 20) / 2.0)
        return w

    def card(self, c, x, y, w, h, title, subtitle, level="outlined"):
        return self.f.MCard(c, self.theme, title=title, subtitle=subtitle,
                            width=w, height=h)

    def menu_preview(self, c, x, y, items, on_select=None):
        its = []
        for i, it in enumerate(items):
            if isinstance(it, dict):
                d = dict(it)
            else:
                d = {"text": it, "icon": ""}
            d["on_click"] = (lambda i=i: on_select(i)) if on_select else None
            its.append(d)
        w = self.f.MMenu(c, self.theme, its, width=220)
        w.place(x=x, y=y)
        return w

    def bottom_sheet(self, c, x, y, title, body, w, h):
        return self._placeholder(c, x, y, "Bottom sheet", w)

    def tabs(self, c, x, y, options, width, active, on_select):
        return self._placeholder(c, x, y, "Tabs", width)

    def nav_bar(self, c, x, y, items, width, active, on_select):
        return self._placeholder(c, x, y, "Navigation bar", width)

    def nav_rail(self, c, x, y, items, active, on_select):
        return self._placeholder(c, x, y, "Navigation rail", 96)

    def breadcrumbs(self, c, x, y, items, width, on_select):
        return self._placeholder(c, x, y, "Breadcrumbs", width)

    def list_view(self, c, x, y, rows, width, selected, on_select):
        return self._placeholder(c, x, y, "List (two-line 72dp)", width)

    def table(self, c, x, y, header, rows, width):
        return self._placeholder(c, x, y, "Data table", width)

    def date_picker(self, c, x, y, py, mo, d, width, on_select):
        return self._placeholder(c, x, y, "Date picker", width)

    def time_picker(self, c, x, y, h, mi, pm, size, on_change):
        return self._placeholder(c, x, y, "Time picker", size)

    def top_bar_preview(self, c, x, y, title, width, center=False):
        return self._placeholder(c, x, y, "Top app bar (centered)", width)

    def divider(self, c, x, y, width):
        return c.create_line(x, y + 0.5, x + width, y + 0.5,
                             fill=self.crole("DividerStrokeColorDefault"))

    def tooltip(self, c, x, y, text):
        w = self.f.MTooltip(self.theme, text, c, x, y)
        if hasattr(w, "place"):
            w.place(x=x, y=y)
        return w

    def hover_fill(self):
        return self.f.elevation.mix(self.bg(), self.c("title"), 0.08)

    def chip(self, c, x, y, text, mode="assist", icon=None, selected=False):
        return self._placeholder(c, x, y, "Chip (%s)" % mode, 180)

    def scrim(self, canvas, dismiss=None):
        """No-op: tkfd's ContentDialog carries its own smoke layer."""
        return 0

    def clear_scrim(self, canvas):
        return None

    def dialog(self, app, title, body, actions, host=None):
        primary = actions[1] if len(actions) > 1 else "OK"
        secondary = actions[0] if len(actions) > 1 else None
        return self.f.ContentDialog(
            self.theme, title=title, body=body,
            primary_text=primary, secondary_text=secondary,
            on_primary=lambda: (app.snack("dialog: " + primary),
                                app._close_dialog()),
            on_secondary=lambda: (app.snack("dialog: " + secondary),
                                  app._close_dialog()))

    def snack(self, app, msg, action=None):
        bar = self.f.MInfoBar(app.container, self.theme, severity="info",
                              title=msg, width=420, dismissible=False)
        bar.place(x=app.container_w - 436, y=app.container_h - 56)
        bar.after(4000, lambda: bar.destroy() if bar.winfo_exists() else None)

    def menu_flyout(self, items, on_select=None, width=170, host=None):
        its = []
        for i, it in enumerate(items):
            its.append({"text": it, "icon": "",
                        "on_click": (lambda i=i, it=it: on_select(i, it))
                        if on_select else None})
        import tkfd.elevation as f_elev
        import tkfd.tokens as f_tok
        pad = f_elev.pad_for(f_tok.ELEVATION["flyout"])
        max_x = self.theme.root.winfo_screenwidth() - (width + 2 * pad) - 2
        return _KitFlyout("fd", self.f.MenuFlyout(self.theme, its, width=width),
                          on_select, max_x=max_x)

    def _plain_label(self, c, x, y, text):
        return c.create_text(x, y, anchor="w", text=text,
                             font=self.font("body-medium"), fill=self.c("title"))

    def _placeholder(self, c, x, y, name, w=220, h=56, caption=True, alt=None):
        """Say what WinUI uses instead of this control.

        A dashed grey card reading "pending in this engine" made the Fluent
        pages look half-built, and next to controls that do exist it read as a
        bug. Naming the WinUI equivalent is the honest presentation and keeps
        the page rhythm, because it occupies the same slot the control would.
        """
        alt = alt if alt is not None else self.ALT.get(name)
        if alt is None and name.startswith("Chip ("):
            alt = self.ALT.get("Chip")
        if not caption:
            # a small slot (icon button, FAB): keep the footprint, drop the prose
            box = c.create_rectangle(x, y, x + w, y + h, outline=self.c("variant"),
                                     dash=(3, 3))
            if self.on_static:
                self.on_static(c, box, "alias", "variant")
            c.create_text(x + w / 2.0, y + h / 2.0, anchor="c", text=name,
                          font=self.font("label-small"), fill=self.c("variant"))
            return None
        t1 = c.create_text(x, y + 10, anchor="w", text=name,
                           font=self.font("body-medium"), fill=self.c("title"))
        if self.on_static:
            self.on_static(c, t1, "alias", "title")
        if alt:
            t2 = c.create_text(x, y + 30, anchor="w", text="WinUI: " + alt,
                               font=self.font("label-small"), fill=self.c("variant"))
            if self.on_static:
                self.on_static(c, t2, "alias", "variant")
        return None

    # WinUI has no 1:1 equivalent for these; the value is what Windows uses.
    ALT = {
        "Icon": "a Button with an icon, or AppBarButton",
        "Badge": "InfoBadge",
        "FAB": "no equivalent - use an accent AppBarButton",
        "Extended FAB": "no equivalent - use an accent Button",
        "Segmented button": "SelectorBar / RadioButtons",
        "ComboBox / Select": "ComboBox",
        "Bottom sheet": "Flyout or ContentDialog",
        "Tabs": "TabView / Pivot",
        "Navigation bar": "NavigationView (Top)",
        "Navigation rail": "NavigationView (Left)",
        "Breadcrumbs": "BreadcrumbBar",
        "List (two-line 72dp)": "ListView / ItemsView",
        "Data table": "ListView with columns, or the DataGrid",
        "Date picker": "CalendarDatePicker",
        "Time picker": "TimePicker",
        "Top app bar (centered)": "NavigationView header / CommandBar",
        "Tooltip": "ToolTip",
        "Chip": "ToggleButton (filter), or a Button",
    }
    def _fit_font(self, text, w):
        import tkinter.font as tkfont
        for alias in ("label-small", "body-small"):
            f = self.font(alias)
            try:
                if tkfont.Font(font=f).measure(text) <= max(24, w - 8):
                    return f
            except Exception:
                return f
        return self.font("label-small")


ENGINES = {"md": MDKit, "fd": FDKit}


def make_engine(name, root, scheme):
    return ENGINES[name](root, scheme)


def map_scheme(name, scheme):
    cls = ENGINES[name]
    if scheme in cls.schemes:
        return scheme
    return "dark" if name == "fd" else "light"


class _KitFlyout(object):
    """Unified popup controller over MD MMenuFlyout / FD MenuFlyout."""

    def __init__(self, kind, ctrl, on_select, max_x=None):
        self._kind = kind
        self._c = ctrl
        self._on = on_select
        self._max_x = max_x

    def show_at(self, x, y):
        if self._max_x is not None:
            x = min(x, self._max_x)
        if self._kind == "md":
            self._c.show_at(x, y, self._on)
        else:
            self._c.show_at(x, y)

    def hide(self):
        self._c.hide()

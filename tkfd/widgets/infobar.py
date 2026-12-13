"""InfoBar - the WinUI 3 status message bar.

Official treatment:
  * 4 px corner radius, 1px border in the severity colour
  * background SystemFillColor<Severity>Background
  * 16 px severity icon, severity-coloured, title body-strong,
    message body, close button on the right (SubtleFillColorSecondary hover)
"""
import tkinter as tk

from .. import tokens
from .. import icons
from .._utils import round_rect
from ._base import MW


_SEV = {
    "info":    ("SystemFillColorNeutral", "SystemFillColorNeutralBackground"),
    "success": ("SystemFillColorSuccess", "SystemFillColorSuccessBackground"),
    "warning": ("SystemFillColorCaution", "SystemFillColorCautionBackground"),
    "error":   ("SystemFillColorCritical", "SystemFillColorCriticalBackground"),
}


class MInfoBar(MW):
    def __init__(self, master, theme, severity="info", title="", message="",
                 width=360, dismissible=True, on_dismiss=None, **kw):
        self.severity = severity if severity in _SEV else "info"
        self.title = title
        self.message = message
        self.dismissible = dismissible
        self.on_dismiss = on_dismiss
        self._closed = False
        self._hover_x = None
        h = 40 if not message else 56
        super(MInfoBar, self).__init__(master, theme, width, h, **kw)
        self.bind("<ButtonRelease-1>", self._on_click)

    def close(self):
        if not self._closed:
            self._closed = True
            try:
                self.destroy()
            except Exception:
                pass
            if self.on_dismiss:
                self.on_dismiss()

    def _on_click(self, e):
        if self.dismissible and self._hover_x is not None and abs(e.x - self._hover_x) < 10:
            self.close()

    def _radius(self):
        return tokens.CORNER["control"]

    def _draw(self):
        theme = self.theme
        sev_role, bg_role = _SEV[self.severity]
        cx = self.W - 16
        cy = 14
        self._hover_x = cx
        round_rect(self, 0, 0, self.W, self.H, self._radius(),
                   fill=theme.c(bg_role), outline=theme.c(sev_role), width=1,
                   bg=self.fill_bg())
        # severity icon: official WinUI 3 severity glyph on the colour disc
        icol = theme.c(sev_role)
        self.create_oval(10, 10, 26, 26, fill=icol)
        name = {"info": "info", "success": "checkmark", "warning": "warning",
                "error": "error_circle"}[self.severity]
        if icons.font(-11) is not None:
            icons.draw(self, 18, 18, name, -11, theme.c(bg_role))
        else:
            f = tokens.font(self.theme, "caption")
            init = {"info": "i", "success": "\u2713", "warning": "!", "error": "x"}[self.severity]
            self.create_text(18, 18.5, text=init, font=f, fill=theme.c(bg_role))
        if self.title:
            ft = tokens.font(self.theme, "body_strong")
            self.create_text(34, 14 + 7, text=self.title, anchor="nw", font=ft,
                             fill=theme.c("TextFillColorPrimary"))
        if self.message:
            fm = tokens.font(self.theme, "body")
            self.create_text(34, 32 + 7, text=self.message, anchor="nw", font=fm,
                             fill=theme.c("TextFillColorSecondary"))
        if self.dismissible:
            # close glyph (x)
            self.create_line(cx - 4, cy - 4, cx + 4, cy + 4,
                             fill=theme.c("TextFillColorSecondary"), width=1)
            self.create_line(cx - 4, cy + 4, cx + 4, cy - 4,
                             fill=theme.c("TextFillColorSecondary"), width=1)

"""ContentDialog - the WinUI 3 modal dialog.

Official treatment:
  * smoke layer over the app (30% black in light, 40% in dark)
  * centred card, min width 320, OverlayCornerRadius 8, elevation 32,
    background SolidBackgroundFillColorTertiary + 1px ControlStrokeColorDefault
  * title subtitle style (20 semibold), body 14, buttons bottom-right
  * WinUI 3 dialog buttons are the neutral default button style (not accent)
"""
import tkinter as tk

from .. import tokens
from ..elevation import pad_for, build
from .._utils import round_rect, hx, tohex
from .button import MButton


SMOKE = {"light": (0, 0, 0, 77), "dark": (0, 0, 0, 102)}


class ContentDialog(object):
    def __init__(self, theme, title="", body="", primary_text="OK",
                 secondary_text=None, on_primary=None, on_secondary=None, width=320):
        self.theme = theme
        self.title = title
        self.body = body
        self.primary_text = primary_text
        self.secondary_text = secondary_text
        self.on_primary = on_primary
        self.on_secondary = on_secondary
        self.width = width
        self._win = None
        self._smoke = None
        self._buttons = []

    def _card_h(self):
        # count the lines the body will actually occupy: an estimate from
        # the character count under-measured and let the button row ride up
        # over the last line of text
        lines = max(1, len(self._wrap(self.body, self.width - 48)))
        top = 24 + 20 + 10          # title block
        return top + lines * 20 + 16 + 36 + 20

    def show(self, block=True):
        if self._win is not None:
            return
        root = self.theme.root
        root.update_idletasks()
        rw, rh = root.winfo_width(), root.winfo_height()
        # smoke
        smoke = SMOKE[self.theme.mode]
        a = smoke[3] / 255.0
        bg = hx(root.cget("bg"))
        smoke_hex = tohex(tuple(int(bg[i] * (1 - a)) for i in range(3)))
        self._smoke = tk.Canvas(root, width=rw, height=rh, bg=smoke_hex,
                                highlightthickness=0)
        self._smoke.place(x=0, y=0)
        self._smoke.bind("<Button-1>", lambda e: None)
        # card
        pad = pad_for(tokens.ELEVATION["dialog"])
        cw, ch = self.width, self._card_h()
        s = tokens.SCALE
        win = tk.Toplevel(root)
        win.overrideredirect(True)
        try:
            win.attributes("-topmost", True)
        except Exception:
            pass
        bg_hex = smoke_hex       # margin matches the smoke, not the surface
        cv = tk.Canvas(win, width=(cw + 2 * pad) * s, height=(ch + 2 * pad) * s,
                       bg=bg_hex, highlightthickness=0)
        cv.pack()
        img, _p = build(cw * s, ch * s, tokens.CORNER["overlay"] * s,
                        tokens.ELEVATION["dialog"], bg_hex, self.theme.dark(),
                        pad=pad, s=s)
        if img is not None:
            tk.Canvas.create_image(cv, 0, 0, anchor="nw", image=img)
        round_rect(cv, pad, pad, pad + cw * s, pad + ch * s,
                   tokens.CORNER["overlay"] * s,
                   fill=self.theme.c("SolidBackgroundFillColorTertiary"),
                   outline=self.theme.c("ControlStrokeColorDefault"),
                   width=int(s), bg=bg_hex)
        f_title = tokens.font(self.theme, "subtitle", s)
        cv.create_text(pad + 24 * s, pad + 24 * s + 10 * s, text=self.title,
                       anchor="nw", font=f_title,
                       fill=self.theme.c("TextFillColorPrimary"))
        f_body = tokens.font(self.theme, "body", s)
        y = 24 + 20 + 10
        for line in self._wrap(self.body, self.width - 48):
            cv.create_text(pad + 24 * s, pad + (y + 10) * s, text=line, anchor="nw",
                           font=f_body, fill=self.theme.c("TextFillColorSecondary"))
            y += 20
        # buttons (inside the card: offset by the shadow pad)
        btn_w, btn_h, gap = 80, 32, 8
        bx = cw - 24 - btn_w
        by = ch - 20 - btn_h
        if self.secondary_text:
            b2 = MButton(cv, self.theme, self.secondary_text, variant="transparent",
                         width=btn_w, height=btn_h, scale=s,
                         on_click=lambda: self._close(self.on_secondary))
            b2.place(x=int((pad + bx - gap - btn_w) * s), y=int((pad + by) * s))
            self._buttons.append(b2)
        b1 = MButton(cv, self.theme, self.primary_text, width=btn_w, height=btn_h, scale=s,
                     on_click=lambda: self._close(self.on_primary))
        b1.place(x=int((pad + bx) * s), y=int((pad + by) * s))
        self._buttons.append(b1)
        win.geometry("+%d+%d" % (rw // 2 - (cw * s + 2 * pad) // 2 + pad,
                                 rh // 2 - (ch * s + 2 * pad) // 2 + pad))
        self._win = win
        win.bind("<FocusOut>", lambda e: None)
        win.focus_force()
        if block:
            root.wait_window(win)

    def _wrap(self, text, per):
        out = []
        line = ""
        for ch in text:
            line += ch
            if len(line) >= per:
                out.append(line)
                line = ""
        if line:
            out.append(line)
        return out or [""]

    def _close(self, cb):
        self.hide()
        if cb:
            cb()

    def hide(self):
        if self._smoke is not None:
            try:
                self._smoke.destroy()
            except Exception:
                pass
            self._smoke = None
        if self._win is not None:
            try:
                self._win.destroy()
            except Exception:
                pass
            self._win = None

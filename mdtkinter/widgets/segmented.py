"""MSegmentedButton - MD3 segmented button.

40dp tall, 1dp outline, pill ends, vertical dividers between segments, selected
segment = secondary_container + check icon + label.
"""
from .._utils import round_rect
from ..ripple import ripple
from ..tokens import font
from ._base import MW

H = 40


class MSegmentedButton(MW):
    def __init__(self, master, theme, labels, width=400, selected=0, on_select=None, **kw):
        self.labels = list(labels)
        self.selected = selected
        self.on_select = on_select
        self.sw = width // max(1, len(labels))
        super().__init__(master, theme, self.sw * len(labels), H, **kw)
        self.bind("<ButtonRelease-1>", self._click)

    def _radius(self):
        return H / 2

    def _click(self, e):
        i = min(len(self.labels) - 1, max(0, int(e.x // self.sw)))
        ripple(self, e.x, e.y, self.theme.c("on_secondary_container"), max_r=60)
        if i != self.selected:
            self.selected = i
            self.redraw()
            if self.on_select:
                self.on_select(i)

    def _seg_fill(self, x0, x1, first, last, col):
        r = H / 2
        if first and last:
            round_rect(self, x0, 0, x1, H, r, fill=col)
        elif first:
            round_rect(self, x0, 0, x0 + 2 * r, H, r, fill=col)
            self.create_rectangle(x0 + r, 0, x1, H, fill=col, outline="")
        elif last:
            round_rect(self, x1 - 2 * r, 0, x1, H, r, fill=col)
            self.create_rectangle(x0, 0, x1 - r, H, fill=col, outline="")
        else:
            self.create_rectangle(x0, 0, x1, H, fill=col, outline="")

    def _draw(self):
        t = self.theme
        n = len(self.labels)
        # selected fills first, so the shared outline sits on top of them
        for i in range(n):
            if i == self.selected:
                self._seg_fill(i * self.sw, (i + 1) * self.sw, i == 0, i == n - 1,
                               t.c("secondary_container"))
        round_rect(self, 0.5, 0.5, self.W - 0.5, H - 0.5, H / 2,
                   outline=t.c("outline"), width=1)
        for i in range(1, n):
            self.create_line(i * self.sw, 1, i * self.sw, H - 1,
                             fill=t.c("outline"), width=1)
        for i, lab in enumerate(self.labels):
            cx = i * self.sw + self.sw / 2
            if i == self.selected:
                self.create_text(cx - 14, H / 2, text="\u2713", font=font("label-large"),
                                 fill=t.c("on_secondary_container"))
                self.create_text(cx + 11, H / 2, text=lab, font=font("label-large"),
                                 fill=t.c("on_secondary_container"))
            else:
                self.create_text(cx, H / 2, text=lab, font=font("label-large"),
                                 fill=t.c("on_surface"))

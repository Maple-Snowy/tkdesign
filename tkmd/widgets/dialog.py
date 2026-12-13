"""MDialog - MD3 basic dialog (radius 28, surface_container_high, elevation 3, padding 24)."""
from .._utils import round_rect
from ..motion import Tween, DURATION, EASE, lerp
from ..tokens import font
from ._base import MW

RADIUS, PAD = 28, 24


class MDialog(MW):
    def __init__(self, master, theme, title, body="", actions=("Cancel", "Confirm"),
                 width=320, height=200, on_action=None, **kw):
        self.title = title
        self.body = body
        self.actions = list(actions)
        self.on_action = on_action
        self._s = 1.0
        self._tw = Tween(self)
        super().__init__(master, theme, width, height, elevation=3, **kw)
        self.bind("<Button-1>", self._click)

    def _radius(self):
        return RADIUS

    def play_enter(self):
        self._tw.start(lambda p: self._set_scale(lerp(0.92, 1.0, p)),
                       DURATION["short4"], EASE["emphasized_decelerate"])

    def _set_scale(self, s):
        self._s = s
        self.redraw()

    def _button_boxes(self):
        boxes = []
        x = self.W - PAD
        for a in reversed(self.actions):
            w = (len(a) + 2) * 9
            x -= w
            boxes.append((x, x + w, a))
            x -= 16
        boxes.reverse()
        return boxes

    def _click(self, e):
        if self.on_action and e.y > self.H - 56:
            for x0, x1, a in self._button_boxes():
                if x0 - 4 <= e.x <= x1 + 4:
                    self.on_action(a)
                    break

    def _draw(self):
        t = self.theme
        s = self._s
        cx, cy = self.W / 2, self.H / 2

        def X(x):
            return cx + (x - cx) * s

        def Y(y):
            return cy + (y - cy) * s

        round_rect(self, X(1), Y(1), X(self.W - 1), Y(self.H - 1), RADIUS,
                   fill=t.c("surface_container_high"), bg=self.fill_bg())
        self.create_text(X(PAD), Y(PAD), anchor="nw", text=self.title,
                         font=font("headline-small", scale=s), fill=t.c("on_surface"))
        if self.body:
            self.create_text(X(PAD), Y(PAD + 44), anchor="nw", text=self.body,
                             font=font("body-medium", scale=s), fill=t.c("on_surface_variant"))
        for x0, x1, a in self._button_boxes():
            self.create_text(X((x0 + x1) / 2), Y(self.H - 28), text=a,
                             font=font("label-large", scale=s), fill=t.c("primary"))
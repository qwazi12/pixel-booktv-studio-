"""Palette, layer and light primitives.

A layer never stores RGB. Each pixel is a (material, tone) pair. Colour only
appears at composite time, when the light pass picks which ramp of the
material (shadow, warm or cold) the pixel is read from. That keeps every
output colour inside the scene's named palette.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

RAMPS = ("shadow", "warm", "cold")


class Palette:
    def __init__(self, path):
        data = json.loads(Path(path).read_text())
        self.name = data["name"]
        self.tones = data["tones"]
        self.table = [tuple(int(e["hex"][i:i + 2], 16) for i in (1, 3, 5)) for e in data["colours"]]
        if len(set(self.table)) > data["max_colours"]:
            raise ValueError("palette is over its colour cap")
        self.names = [""] + list(data["materials"])
        self.ids = {n: i for i, n in enumerate(self.names)}
        self.lut = np.zeros((3, len(self.names), self.tones, 3), np.uint8)
        for name, mat in data["materials"].items():
            for li, key in enumerate(RAMPS):
                ramp = mat.get(key) or mat["fixed"]
                if len(ramp) != self.tones:
                    raise ValueError(f"{name}.{key}: expected {self.tones} tones")
                for t, idx in enumerate(ramp):
                    self.lut[li, self.ids[name], t] = self.table[idx]

    def colours(self):
        return set(self.table)


def poly_mask(w, h, pts):
    im = Image.new("1", (w, h), 0)
    ImageDraw.Draw(im).polygon([(float(x), float(y)) for x, y in pts], fill=1)
    return np.array(im, bool)


def ellipse_mask(w, h, cx, cy, rx, ry):
    yy, xx = np.mgrid[0:h, 0:w]
    return ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0


class Layer:
    def __init__(self, pal, w, h, name):
        self.pal, self.w, self.h, self.name = pal, w, h, name
        self.mat = np.zeros((h, w), np.uint8)
        self.tone = np.zeros((h, w), np.uint8)

    def fill(self, mask, mat, tone):
        self.mat[mask] = self.pal.ids[mat]
        self.tone[mask] = tone

    def px(self, x, y, mat, tone):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.mat[y, x] = self.pal.ids[mat]
            self.tone[y, x] = tone

    def rect(self, x0, y0, x1, y1, mat, tone):
        x0, y0 = max(x0, 0), max(y0, 0)
        self.mat[y0:y1 + 1, x0:x1 + 1] = self.pal.ids[mat]
        self.tone[y0:y1 + 1, x0:x1 + 1] = tone

    def line(self, x0, y0, x1, y1, mat, tone):
        x0, y0, x1, y1 = (int(round(v)) for v in (x0, y0, x1, y1))
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx + dy
        while True:
            self.px(x0, y0, mat, tone)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def poly(self, pts, mat, tone):
        self.fill(poly_mask(self.w, self.h, pts), mat, tone)

    def ellipse(self, cx, cy, rx, ry, mat, tone):
        self.fill(ellipse_mask(self.w, self.h, cx, cy, rx, ry), mat, tone)

    def sprite(self, rows, legend, x, y):
        """Place a hand-typed pixel grid. '.' is empty; other characters map to (material, tone)."""
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != ".":
                    self.px(x + i, y + j, *legend[ch])

    def capsule(self, a, b, r0, r1, mat, tone):
        """A limb between two joints. Upper side one tone lighter, under side one darker."""
        ax, ay = a
        bx, by = b
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        dx, dy = bx - ax, by - ay
        ln = max(dx * dx + dy * dy, 1e-6)
        t = np.clip(((xx - ax) * dx + (yy - ay) * dy) / ln, 0, 1)
        px, py = ax + t * dx, ay + t * dy
        r = r0 + (r1 - r0) * t
        dist = np.hypot(xx - px, yy - py)
        inside = dist <= r
        # form shading: which side of the bone, measured against an up-and-forward normal
        side = ((xx - px) * 0.6 - (yy - py) * 0.8) / np.maximum(r, 1e-6)
        self.fill(inside, mat, tone)
        self.tone[inside & (side > 0.45)] = min(tone + 1, self.pal.tones - 1)
        self.tone[inside & (side < -0.45)] = max(tone - 1, 0)

    def covered(self):
        return self.mat > 0


class Light:
    """Which ramp each pixel reads from (0 shadow, 1 warm, 2 cold) plus a tone shift."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.ramp = np.zeros((h, w), np.uint8)
        self.shift = np.zeros((h, w), np.int8)

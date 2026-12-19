"""Load a sprite drawn in a pixel editor (LibreSprite, Aseprite) with the scene palette.

Draw with palettes/<name>.gpl loaded, export a PNG, then: rows = load_png(path, pal, materials).
Every opaque pixel must be a palette colour that one of the named materials uses; anything else is an error,
so a sprite cannot bring an off-palette colour into a scene.
"""
import numpy as np
from PIL import Image


def load_png(path, pal, materials, ramp=1):
    """Returns a list of (dx, dy, material, tone). `materials` is tried in order when a colour is shared."""
    im = np.array(Image.open(path).convert("RGBA"))
    lookup = {}
    for name in reversed(materials):
        for tone in range(pal.tones):
            lookup[tuple(int(v) for v in pal.lut[ramp, pal.ids[name], tone])] = (name, tone)
    out = []
    for y, x in zip(*np.where(im[..., 3] > 0)):
        rgb = tuple(int(v) for v in im[y, x, :3])
        if rgb not in lookup:
            raise ValueError(f"{path}: pixel ({x},{y}) colour #%02x%02x%02x is not in materials {materials}" % rgb)
        out.append((int(x), int(y)) + lookup[rgb])
    return out


def place(layer, pixels, x, y):
    for dx, dy, mat, tone in pixels:
        layer.px(x + dx, y + dy, mat, tone)

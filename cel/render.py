"""Build a scene: python3 -m cel.render scenes/<name> --out <dir>"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
from PIL import Image

from .core import Layer, Light, Palette

ORDER = ("background", "midground", "character", "foreground")


def _load(path):
    spec = importlib.util.spec_from_file_location(f"scene_{path.stem}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Scene:
    def __init__(self, folder):
        self.folder = Path(folder)
        self.meta = json.loads((self.folder / "scene.json").read_text())
        self.w, self.h = self.meta["canvas"]
        self.scale = self.meta["scale"]
        self.pal = Palette(self.folder / "palette.json")
        self.layers = {}

    def layer(self, name):
        return Layer(self.pal, self.w, self.h, name)

    def build(self):
        for name in ORDER + ("light", "effects"):
            self.layers[name] = _load(self.folder / "layers" / f"{name}.py").build(self)
        return self

    def flat(self, name, ramp=1):
        """One layer alone, evenly lit, on transparency."""
        lay = self.layers[name]
        rgb = self.pal.lut[ramp, lay.mat, lay.tone]
        alpha = (lay.mat > 0).astype(np.uint8) * 255
        return np.dstack([rgb, alpha])

    def light_view(self):
        lt = self.layers["light"]
        out = np.zeros((self.h, self.w, 4), np.uint8)
        tint = {1: (236, 168, 72), 2: (72, 150, 200)}
        for k, c in tint.items():
            m = lt.ramp == k
            out[m, :3] = c
            out[m, 3] = 150
        out[(lt.shift > 0) & (lt.ramp > 0), 3] = 255
        dark = lt.shift < 0
        out[dark & (lt.ramp == 0), :3] = (0, 0, 0)
        out[dark, 3] = np.where(lt.ramp[dark] == 0, 140, 80)
        return out

    def composite(self):
        mat = np.zeros((self.h, self.w), np.uint8)
        tone = np.zeros((self.h, self.w), np.int16)
        for name in ORDER:
            lay = self.layers[name]
            m = lay.mat > 0
            mat[m], tone[m] = lay.mat[m], lay.tone[m]
        lt = self.layers["light"]
        tone = np.clip(tone + lt.shift, 0, self.pal.tones - 1)
        ramp = lt.ramp.copy()
        fx = self.layers["effects"]
        m = fx.mat > 0
        mat[m], tone[m] = fx.mat[m], fx.tone[m]
        if (mat == 0).any():
            raise ValueError("composite has empty pixels")
        return self.pal.lut[ramp, mat, tone]


def upscale(img, k):
    return np.repeat(np.repeat(img, k, axis=0), k, axis=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scene")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    sc = Scene(a.scene).build()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    still = sc.composite()
    Image.fromarray(still).save(out / "still_native.png")
    Image.fromarray(upscale(still, sc.scale)).save(out / "still.png")
    for name in ORDER + ("effects",):
        Image.fromarray(upscale(sc.flat(name), sc.scale)).save(out / f"layer_{name}.png")
    Image.fromarray(upscale(sc.light_view(), sc.scale)).save(out / "layer_light.png")
    print("still", still.shape, hashlib.sha256(still.tobytes()).hexdigest()[:12])


if __name__ == "__main__":
    main()

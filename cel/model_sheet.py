"""Model sheet: python3 -m cel.model_sheet scenes/model_sheet --out <dir> [--head 32]

Draws the figure front and side on head-unit guide lines, then checks the drawing against the ratios.
"""
import argparse
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from .core import Layer, Palette
from .figure import SPEC, Figure, front, side
from .render import upscale

W, H, SCALE = 384, 216, 5


def build(folder, head):
    pal = Palette(Path(folder) / "palette.json")
    L = Layer(pal, W, H, "sheet")
    L.rect(0, 0, W - 1, H - 1, "paper", 3)
    fig = Figure(head)
    top = (H - fig.height()) // 2 - 2
    for k in range(int(SPEC["total"]) + 1):                      # one line per head
        L.line(8, top + k * head, W - 9, top + k * head, "guide", 2)
    L.line(8, top + fig.height(), W - 9, top + fig.height(), "guide", 0)
    for cx in (112, 276):
        L.line(cx, top - 6, cx, top + fig.height() + 4, "guide", 3)
    F = Layer(pal, W, H, "figure")                                # the figure is drawn on its own empty layer
    jf = front(F, fig, 112, top)
    js = side(F, fig, 276, top)
    drawn = F.mat > 0
    L.mat[drawn], L.tone[drawn] = F.mat[drawn], F.tone[drawn]
    return pal, L, fig, top, jf, js, drawn


def check(pal, L, fig, top, jf, js, drawn):
    ok = True

    def report(name, passed, detail=""):
        nonlocal ok
        ok &= bool(passed)
        print(("PASS " if passed else "FAIL ") + name + (f": {detail}" if detail else ""))

    Hp, lv, a = fig.H, fig.spec["levels"], fig.spec["arm"]
    dist = lambda p, q: math.hypot(p[0] - q[0], p[1] - q[1])
    for name, x0, x1 in (("front", 40, 190), ("side", 200, 350)):
        ys = np.where(drawn[:, x0:x1].any(1))[0]
        tall = (ys.max() - ys.min() + 1) / Hp
        report(f"{name} height is {fig.spec['total']} heads", abs(tall - fig.spec["total"]) <= 0.08, f"{ys.max() - ys.min() + 1} px = {tall:.2f} heads")
    for s in "lr":
        up, fo = dist(jf[f"shoulder_{s}"], jf[f"elbow_{s}"]) / Hp, dist(jf[f"elbow_{s}"], jf[f"wrist_{s}"]) / Hp
        report(f"arm {s}: upper {a['upper']}, fore {a['fore']} heads", abs(up - a["upper"]) < 0.05 and abs(fo - a["fore"]) < 0.05 and up > fo, f"{up:.2f} / {fo:.2f}")
        tip = (jf[f"fingertip_{s}"][1] - top) / Hp
        report(f"arm {s}: fingertips fall between crotch and mid thigh", lv["crotch"] <= tip <= (lv["crotch"] + lv["knee"]) / 2 + 0.05, f"{tip:.2f} heads down")
        th, sh = dist(jf[f"hip_{s}"], jf[f"knee_{s}"]) / Hp, dist(jf[f"knee_{s}"], jf[f"ankle_{s}"]) / Hp
        report(f"leg {s}: thigh and shin match the ratios", abs(th - (lv["knee"] - lv["crotch"])) < 0.05 and abs(sh - (lv["ankle"] - lv["knee"])) < 0.05, f"{th:.2f} / {sh:.2f}")
    report("left and right are mirror images", all(abs((jf[f"{j}_l"][0] - 112) + (jf[f"{j}_r"][0] - 112)) <= 1 for j in ("shoulder", "elbow", "wrist", "hip", "knee", "ankle")))
    f = fig.spec["front"]
    report("shoulders wider than hips wider than waist", f["shoulder"] > f["hip"] > f["waist"])
    report("legs taper: thigh > calf > knee > ankle", f["thigh"] > f["calf"] > f["knee"] > f["ankle"])
    report("upper arm tapers to the wrist", f["upper_arm"] > f["elbow"] > f["wrist"])
    row = lambda y, x0, x1: int(drawn[top + fig.y(y), x0:x1].sum()) if isinstance(y, str) else int(drawn[y, x0:x1].sum())
    wk, wa = row("knee", 60, 112), row(top + fig.y("ankle") - 2, 60, 112)
    wt = row(top + fig.y("crotch") + 6, 60, 112)
    report("drawn left leg narrows thigh to knee to ankle", wt > wk > wa, f"{wt} > {wk} > {wa} px")
    rgb = pal.lut[1, L.mat, L.tone]
    used = {tuple(c) for c in rgb.reshape(-1, 3).tolist()}
    report("every colour is in the palette", used <= pal.colours(), f"{len(used)} used of {len(pal.colours())}")
    return ok, rgb


def annotate(rgb, fig, top):
    im = Image.fromarray(upscale(rgb, SCALE))
    d = ImageDraw.Draw(im)
    for k in range(int(SPEC["total"]) + 1):
        d.text((12, (top + k * fig.H) * SCALE + 3), f"{k} heads", fill=(70, 60, 70))
    for name, v in SPEC["levels"].items():
        if name not in ("crown", "floor"):
            y = (top + fig.y(name)) * SCALE
            d.line([(184 * SCALE, y), (204 * SCALE, y)], fill=(150, 60, 50), width=2)
            d.text((206 * SCALE - 60, y - 14), f"{name} {v}", fill=(150, 60, 50))
    d.text((112 * SCALE - 20, 6), "FRONT", fill=(70, 60, 70))
    d.text((276 * SCALE - 16, 6), "SIDE", fill=(70, 60, 70))
    d.text((12, im.height - 16), f"1 head = {fig.H} px on a {W}x{H} canvas. Height {SPEC['total']} heads = {fig.height()} px.", fill=(70, 60, 70))
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--out")
    ap.add_argument("--head", type=int, default=32)
    a = ap.parse_args()
    built = build(a.folder, a.head)
    ok, rgb = check(*built)
    if a.out:
        out = Path(a.out)
        out.mkdir(parents=True, exist_ok=True)
        Image.fromarray(rgb).save(out / "model_sheet_native.png")
        Image.fromarray(upscale(rgb, SCALE)).save(out / "model_sheet.png")
        annotate(rgb, built[2], built[3]).save(out / "model_sheet_annotated.png")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

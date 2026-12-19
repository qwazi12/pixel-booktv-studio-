"""Checks for a cel scene: python3 -m cel.check scenes/<name>"""
import hashlib
import sys

import numpy as np

from .render import ORDER, Scene, upscale


def main():
    folder = sys.argv[1]
    a = Scene(folder).build()
    b = Scene(folder).build()
    still = a.composite()
    ok = True

    def report(name, passed, detail=""):
        nonlocal ok
        ok &= bool(passed)
        print(("PASS " if passed else "FAIL ") + name + (f": {detail}" if detail else ""))

    report("deterministic", hashlib.sha256(still.tobytes()).digest() == hashlib.sha256(b.composite().tobytes()).digest())
    used = {tuple(c) for c in still.reshape(-1, 3).tolist()}
    report("every colour is in the named palette", used <= a.pal.colours(), f"{len(used)} used of {len(a.pal.colours())}")
    big = upscale(still, a.scale)
    report("palette within 64 colours", len(a.pal.colours()) <= 64, f"{len(a.pal.colours())} defined")
    report("timebase is 24 fps", a.meta.get("fps") == 24)
    report("integer upscale", list(big.shape[1::-1]) == a.meta["output"], f"x{a.scale} to {big.shape[1]}x{big.shape[0]}")
    report("upscale is nearest neighbour", (big[::a.scale, ::a.scale] == still).all() and len({tuple(c) for c in big.reshape(-1, 3).tolist()}) == len(used))
    for name in ORDER + ("effects",):
        report(f"layer {name} has its own data", a.layers[name].covered().any(), f"{int(a.layers[name].covered().sum())} px")
    lt = a.layers["light"]
    report("light pass carries no colour", lt.ramp.max() <= 2 and not hasattr(lt, "mat"), f"warm {int((lt.ramp == 1).sum())} px, cold {int((lt.ramp == 2).sum())} px")
    fg = a.layers["foreground"].covered()
    report("foreground occluder stays out of the lamp", not (lt.ramp[fg] == 1).any())
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

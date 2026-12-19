"""Reduce the pixel colours of sampled video frames to N measured colours.

    python3 tools/sample_palette.py frames.npy 128 out.json "name"

frames.npy is an array [n, h, w, 3] of frames decoded elsewhere (the film is not kept in this repo).
Colours are binned at 6 bits a channel, clustered in Lab weighted by the square root of their share,
and every result is snapped to a colour that was actually measured.
"""
import json
import sys

import numpy as np


def lab(a):
    a = np.asarray(a, float) / 255
    a = np.where(a > .04045, ((a + .055) / 1.055) ** 2.4, a / 12.92)
    m = np.array([[.4124, .3576, .1805], [.2126, .7152, .0722], [.0193, .1192, .9505]])
    x = a @ m.T / np.array([.9505, 1, 1.089])
    f = np.where(x > .008856, np.cbrt(x), 7.787 * x + 16 / 116)
    return np.stack([116 * f[:, 1] - 16, 500 * (f[:, 0] - f[:, 1]), 200 * (f[:, 1] - f[:, 2])], 1)


def reduce(px, n):
    q = (px >> 2).astype(np.int64)
    key = (q[:, 0] << 12) | (q[:, 1] << 6) | q[:, 2]
    k, inv, c = np.unique(key, return_inverse=True, return_counts=True)
    s = np.zeros((len(k), 3))
    np.add.at(s, inv, px)
    mean = s / c[:, None]
    keep = c >= len(px) * 0.00002
    cols, share = np.round(mean[keep]), c[keep] / c.sum()
    w, L = np.sqrt(share), lab(cols)
    sel = [int(np.argmax(w))]
    d = np.linalg.norm(L - L[sel[0]], axis=1)
    while len(sel) < n:
        i = int(np.argmax(d * np.sqrt(w)))
        sel.append(i)
        d = np.minimum(d, np.linalg.norm(L - L[i], axis=1))
    C = L[sel].copy()
    for _ in range(40):
        a = np.argmin(((L[:, None] - C[None]) ** 2).sum(2), 1)
        for j in range(n):
            m = a == j
            if m.any():
                C[j] = (L[m] * w[m, None]).sum(0) / w[m].sum()
    a = np.argmin(((L[:, None] - C[None]) ** 2).sum(2), 1)
    out = []
    for j in range(n):
        m = np.where(a == j)[0]
        if not len(m):
            continue
        top = m[np.argsort(-w[m])[:max(1, len(m) // 4)]]
        i = top[np.argmin(np.linalg.norm(L[top] - C[j], axis=1))]
        out.append((tuple(int(v) for v in cols[i]), float(L[i, 0]), float(np.hypot(L[i, 1], L[i, 2])),
                    float(np.degrees(np.arctan2(L[i, 2], L[i, 1])) % 360), float(share[m].sum())))
    return out, float(share.sum())


def main():
    frames, n, dest, name = np.load(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
    px = frames[::2].reshape(-1, 3)
    out, covered = reduce(px, n)
    out.sort(key=lambda e: (0 if e[2] < 9 else 1 + int(e[3] // 30), e[1]))
    data = {"name": name, "count": len(out), "share_of_sampled_pixels_covered": round(covered, 4),
            "colours": [{"index": i, "hex": "#%02x%02x%02x" % e[0], "lightness": round(e[1], 1), "chroma": round(e[2], 1),
                         "hue": round(e[3]), "share": round(e[4], 5)} for i, e in enumerate(out)]}
    with open(dest, "w") as fh:
        fh.write("{\n" + ",\n".join(f' "{k}": {json.dumps(v)}' for k, v in data.items() if k != "colours"))
        fh.write(',\n "colours": [\n' + ",\n".join("  " + json.dumps(c) for c in data["colours"]) + "\n ]\n}\n")
    with open(dest.replace(".json", ".gpl"), "w") as fh:
        fh.write(f"GIMP Palette\nName: {name}\nColumns: 16\n#\n")
        for i, e in enumerate(out):
            fh.write("%3d %3d %3d\t%d\n" % (*e[0], i))
    print(len(out), "colours, covering", round(covered, 4))


if __name__ == "__main__":
    main()

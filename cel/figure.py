"""A figure defined by ratios. Every length is a multiple of one unit, the head height.

Change SPEC (or pass an edited copy) to get a different body for another story or world; the drawing,
the joints and the checks all follow from the numbers.
"""
import numpy as np

from .core import Layer, ellipse_mask, poly_mask

# heights are measured down from the crown, in heads
SPEC = {
    "total": 5.2,
    "levels": {"crown": 0.0, "hairline": 0.26, "eyes": 0.56, "nose": 0.72, "mouth": 0.82, "chin": 1.0,
               "shoulder": 1.14, "chest": 1.62, "waist": 2.15, "crotch": 2.75, "knee": 3.85, "ankle": 4.95, "floor": 5.2},
    "arm": {"upper": 0.85, "fore": 0.75, "hand": 0.45},
    # full widths seen from the front
    "front": {"head": 0.80, "neck": 0.30, "shoulder": 1.30, "chest": 1.06, "waist": 0.90, "hip": 1.02,
              "thigh": 0.46, "knee": 0.36, "calf": 0.38, "ankle": 0.24, "foot": 0.36,
              "upper_arm": 0.32, "elbow": 0.27, "wrist": 0.20, "hand": 0.27},
    # full depths seen from the side
    "side": {"head": 0.90, "neck": 0.30, "chest": 0.62, "waist": 0.55, "hip": 0.62,
             "thigh": 0.48, "knee": 0.36, "calf": 0.40, "ankle": 0.24, "foot": 0.80,
             "upper_arm": 0.30, "elbow": 0.26, "wrist": 0.19, "hand": 0.24},
    "face": {"eye_width": 0.20, "eye_height": 0.15, "eye_offset": 0.19, "mouth_width": 0.24},
}


class Figure:
    def __init__(self, head_px, spec=SPEC):
        self.H, self.spec = head_px, spec

    def px(self, heads):
        return int(round(heads * self.H))

    def y(self, level):
        return self.px(self.spec["levels"][level])

    def w(self, view, part):
        return self.px(self.spec[view][part])

    def height(self):
        return self.px(self.spec["total"])

    def lengths(self):
        lv = self.spec["levels"]
        a = self.spec["arm"]
        return {"head": 1.0, "neck": lv["shoulder"] - lv["chin"], "trunk": lv["crotch"] - lv["shoulder"],
                "thigh": lv["knee"] - lv["crotch"], "shin": lv["ankle"] - lv["knee"], "foot_height": lv["floor"] - lv["ankle"],
                "upper_arm": a["upper"], "forearm": a["fore"], "hand": a["hand"],
                "fingertip_level": lv["shoulder"] + a["upper"] + a["fore"] + a["hand"]}


def _column(L, cx, rows, mat, tone):
    """Fill a shape given as (y, left offset, right offset) rows, joined by straight edges."""
    left = [(cx + a, y) for y, a, b in rows]
    right = [(cx + b, y) for y, a, b in rows]
    L.poly(left + right[::-1], mat, tone)


def _outline(L, before, mat="line", tone=0):
    """Draw a one pixel line round everything added since `before`."""
    new = (L.mat > 0) & ~before
    pad = np.pad(new, 1)
    inner = pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]
    L.fill(new & ~inner, mat, tone)


def front(L, fig, cx, top):
    """Standing, facing us, arms a little away from the body. Returns the joints."""
    H, y, w = fig.H, (lambda k: top + fig.y(k)), (lambda k: fig.w("front", k))
    J = {}
    start = L.mat > 0
    hip_half, sh_half = w("hip") // 2, w("shoulder") // 2
    # legs: one each side of the centre line, tapering thigh to knee to calf to ankle
    for s in (-1, 1):
        lx = cx + s * (hip_half - w("thigh") // 2)
        b = L.mat > 0
        _column(L, lx, [(y("crotch") - 4, -w("thigh") // 2, w("thigh") // 2), (y("knee"), -w("knee") // 2, w("knee") // 2),
                        (y("knee") + fig.px(0.35), -w("calf") // 2, w("calf") // 2), (y("ankle"), -w("ankle") // 2, w("ankle") // 2)], "trouser", 3)
        L.fill(poly_mask(L.w, L.h, [(lx - w("thigh") // 2, y("crotch")), (lx - w("thigh") // 2 + 3, y("crotch")), (lx - w("ankle") // 2 + 2, y("ankle")), (lx - w("ankle") // 2, y("ankle"))]) & (L.mat > 0) & ~b, "trouser", 2)
        _outline(L, b)
        b = L.mat > 0
        _column(L, lx + s * 2, [(y("ankle"), -w("ankle") // 2, w("ankle") // 2), (y("ankle") + 3, -w("foot") // 2, w("foot") // 2), (y("floor"), -w("foot") // 2 - 1, w("foot") // 2 + 1)], "shoe", 2)
        _outline(L, b)
        J[f"hip_{'l' if s < 0 else 'r'}"] = (lx, y("crotch"))
        J[f"knee_{'l' if s < 0 else 'r'}"] = (lx, y("knee"))
        J[f"ankle_{'l' if s < 0 else 'r'}"] = (lx, y("ankle"))
    # arms hang 9 degrees out from the shoulder
    a = fig.spec["arm"]
    for s in (-1, 1):
        sx, sy = cx + s * (sh_half - w("upper_arm") // 2), y("shoulder") + 3
        ex, ey = sx + s * fig.px(a["upper"] * 0.16), sy + fig.px(a["upper"] * 0.987)
        wx, wy = ex + s * fig.px(a["fore"] * 0.10), ey + fig.px(a["fore"] * 0.995)
        b = L.mat > 0
        L.poly([(sx - w("upper_arm") // 2, sy - 3), (sx + w("upper_arm") // 2, sy - 3), (ex + w("elbow") // 2, ey), (wx + w("wrist") // 2, wy),
                (wx - w("wrist") // 2, wy), (ex - w("elbow") // 2, ey)], "coat", 3)
        _outline(L, b)
        b = L.mat > 0
        hl = fig.px(a["hand"])
        L.poly([(wx - w("wrist") // 2, wy), (wx + w("wrist") // 2, wy), (wx + w("hand") // 2, wy + hl * 0.45), (wx + w("hand") // 2 - 1, wy + hl),
                (wx - w("hand") // 2 + 1, wy + hl), (wx - w("hand") // 2, wy + hl * 0.45)], "skin", 3)
        for i in (-2, 0, 2):
            L.line(wx + i, wy + int(hl * 0.55), wx + i, wy + hl - 1, "skin", 1)       # gaps between fingers
        L.line(wx - s * (w("hand") // 2), wy + 3, wx - s * (w("hand") // 2 + 2), wy + int(hl * 0.5), "skin", 3)   # thumb
        _outline(L, b)
        side = "l" if s < 0 else "r"
        J[f"shoulder_{side}"], J[f"elbow_{side}"], J[f"wrist_{side}"], J[f"fingertip_{side}"] = (sx, sy), (ex, ey), (wx, wy), (wx, wy + hl)
    # trunk: shoulders, chest, waist, hips
    b = L.mat > 0
    _column(L, cx, [(y("shoulder"), -sh_half + 4, sh_half - 4), (y("shoulder") + 4, -sh_half, sh_half), (y("chest"), -w("chest") // 2, w("chest") // 2),
                    (y("waist"), -w("waist") // 2, w("waist") // 2), (y("crotch") - 4, -hip_half, hip_half), (y("crotch") + 3, -hip_half, hip_half)], "coat", 3)
    shade = poly_mask(L.w, L.h, [(cx - sh_half, y("shoulder")), (cx - w("chest") // 2 + 5, y("shoulder")), (cx - w("waist") // 2 + 5, y("waist")),
                                 (cx - hip_half + 5, y("crotch") + 3), (cx - sh_half, y("crotch") + 3)])
    L.fill(shade & (L.mat > 0) & ~b, "coat", 2)
    _outline(L, b)
    L.line(cx, y("shoulder") + 6, cx, y("crotch") + 2, "line", 0)                     # jacket opening
    for by in (y("chest") - 4, y("chest") + 8, y("waist") + 4):
        L.px(cx + 2, by, "brass", 4)                                                   # buttons
    L.rect(cx - w("chest") // 2 + 4, y("chest") + 3, cx - w("chest") // 2 + 10, y("chest") + 4, "coat", 1)   # pocket
    L.line(cx - hip_half, y("waist") + 6, cx + hip_half, y("waist") + 6, "coat", 1)   # belt seam
    # neck and head
    b = L.mat > 0
    L.rect(cx - w("neck") // 2, y("chin") - 3, cx + w("neck") // 2, y("shoulder") + 1, "skin", 2)
    _outline(L, b)
    L.poly([(cx - 5, y("shoulder") - 1), (cx, y("shoulder") + 5), (cx + 5, y("shoulder") - 1)], "shirt", 4)   # collar
    head_front(L, fig, cx, top)
    J.update({"crown": (cx, top), "chin": (cx, y("chin")), "neck": (cx, y("shoulder")), "pelvis": (cx, y("crotch")), "floor": (cx, y("floor"))})
    return J


def head_front(L, fig, cx, top):
    H, y = fig.H, (lambda k: top + fig.y(k))
    hw = fig.w("front", "head") // 2
    f = fig.spec["face"]
    b = L.mat > 0
    L.fill(ellipse_mask(L.w, L.h, cx, top + H * 0.42, hw, H * 0.42), "skin", 3)                     # skull
    _column(L, cx, [(y("eyes"), -hw, hw), (y("nose") + 2, -hw + 2, hw - 2), (y("mouth") + 1, -hw + 6, hw - 6), (y("chin"), -4, 4)], "skin", 3)   # jaw
    L.fill(poly_mask(L.w, L.h, [(cx - hw, y("hairline")), (cx - hw + 4, y("hairline")), (cx - hw + 5, y("nose")), (cx - 5, y("chin")), (cx - hw, y("chin"))]) & (L.mat > 0) & ~b, "skin", 2)
    for s in (-1, 1):                                                                              # ears
        L.rect(cx + s * hw - (0 if s > 0 else 1), y("eyes") - 2, cx + s * hw + (1 if s > 0 else 0), y("nose"), "skin", 2)
    # hair: a cropped cap, straight fringe, short sides
    L.fill(ellipse_mask(L.w, L.h, cx, top + H * 0.30, hw + 1, H * 0.31) & (np.arange(L.h)[:, None] <= y("hairline") + 2), "hair", 2)
    L.rect(cx - hw - 1, y("hairline") - 2, cx - hw + 2, y("eyes") + 1, "hair", 2)
    L.rect(cx + hw - 2, y("hairline") - 2, cx + hw + 1, y("eyes") + 1, "hair", 2)
    L.fill(ellipse_mask(L.w, L.h, cx + 4, top + H * 0.14, hw * 0.5, H * 0.07), "hair", 3)           # sheen
    _outline(L, b)
    ew, eh, eo = fig.px(f["eye_width"]), fig.px(f["eye_height"]), fig.px(f["eye_offset"])
    for s in (-1, 1):
        ex = cx + s * eo
        L.rect(ex - ew // 2, y("eyes") - eh // 2, ex + ew // 2, y("eyes") + eh // 2, "shirt", 4)      # white
        L.rect(ex - 1, y("eyes") - eh // 2, ex + 1, y("eyes") + eh // 2, "hair", 0)                  # iris
        L.px(ex, y("eyes") - eh // 2, "shirt", 4)                                                   # catch light
        L.line(ex - ew // 2 - 1, y("eyes") - eh // 2 - 1, ex + ew // 2 + 1, y("eyes") - eh // 2 - 1, "line", 0)   # lid
        L.line(ex - ew // 2, y("eyes") - eh // 2 - 4, ex + ew // 2, y("eyes") - eh // 2 - 4 - (1 if s < 0 else 0), "hair", 1)  # brow
    L.line(cx + 1, y("nose") - 3, cx + 1, y("nose"), "skin", 1)
    L.px(cx, y("nose"), "skin", 1)
    mw = fig.px(f["mouth_width"])
    L.line(cx - mw // 2, y("mouth"), cx + mw // 2, y("mouth"), "line", 0)
    L.px(cx, y("mouth") + 2, "skin", 2)


def side(L, fig, cx, top):
    """Standing in profile, facing screen right. cx is the line through ear, shoulder, hip and ankle."""
    H, y, w = fig.H, (lambda k: top + fig.y(k)), (lambda k: fig.w("side", k))
    a = fig.spec["arm"]
    J = {}
    # leg
    b = L.mat > 0
    _column(L, cx, [(y("crotch") - 4, -w("thigh") // 2, w("thigh") // 2), (y("knee"), -w("knee") // 2 + 1, w("knee") // 2 + 1),
                    (y("knee") + fig.px(0.35), -w("calf") // 2 - 1, w("calf") // 2 - 1), (y("ankle"), -w("ankle") // 2 - 1, w("ankle") // 2 - 1)], "trouser", 3)
    L.fill(poly_mask(L.w, L.h, [(cx - w("thigh") // 2, y("crotch")), (cx - w("thigh") // 2 + 4, y("crotch")), (cx - w("ankle") // 2 + 1, y("ankle")), (cx - w("ankle") // 2 - 1, y("ankle"))]) & (L.mat > 0) & ~b, "trouser", 2)
    _outline(L, b)
    b = L.mat > 0
    heel = cx - w("ankle") // 2 - 3
    L.poly([(heel, y("ankle")), (cx + w("ankle") // 2, y("ankle")), (heel + w("foot") - 4, y("floor") - 4), (heel + w("foot"), y("floor") - 2),
            (heel + w("foot"), y("floor")), (heel, y("floor"))], "shoe", 2)
    _outline(L, b)
    L.line(heel, y("floor"), heel + w("foot"), y("floor"), "line", 0)
    # trunk: chest forward of the line, seat behind it
    b = L.mat > 0
    L.poly([(cx - w("chest") // 2 + 1, y("shoulder")), (cx + w("chest") // 2 - 4, y("shoulder")), (cx + w("chest") // 2 + 1, y("chest")),
            (cx + w("waist") // 2, y("waist")), (cx + w("hip") // 2 - 2, y("crotch") + 3), (cx - w("hip") // 2 - 2, y("crotch") + 3),
            (cx - w("hip") // 2 - 3, y("crotch") - 6), (cx - w("waist") // 2, y("waist")), (cx - w("chest") // 2 - 1, y("chest"))], "coat", 3)
    L.fill(poly_mask(L.w, L.h, [(cx - w("chest") // 2 - 2, y("shoulder")), (cx - w("chest") // 2 + 5, y("shoulder")), (cx - w("waist") // 2 + 5, y("waist")),
                                (cx - w("hip") // 2 + 3, y("crotch") + 3), (cx - w("hip") // 2 - 4, y("crotch") + 3)]) & (L.mat > 0) & ~b, "coat", 2)
    _outline(L, b)
    L.line(cx - w("hip") // 2 - 2, y("waist") + 6, cx + w("hip") // 2 - 1, y("waist") + 6, "coat", 1)
    # neck, head
    b = L.mat > 0
    L.poly([(cx - w("neck") // 2 - 1, y("chin") - 5), (cx + w("neck") // 2, y("chin") - 2), (cx + w("neck") // 2 + 1, y("shoulder") + 1), (cx - w("neck") // 2, y("shoulder") + 1)], "skin", 2)
    _outline(L, b)
    L.poly([(cx + 1, y("shoulder") - 2), (cx + 7, y("shoulder") + 4), (cx + 2, y("shoulder") + 4)], "shirt", 4)
    head_side(L, fig, cx, top)
    # arm over the trunk, hanging straight with a slight bend
    sx, sy = cx - 1, y("shoulder") + 4
    ex, ey = sx - fig.px(a["upper"] * 0.05), sy + fig.px(a["upper"] * 0.999)
    wx, wy = ex + fig.px(a["fore"] * 0.14), ey + fig.px(a["fore"] * 0.99)
    body, L = L, Layer(L.pal, L.w, L.h, "arm")
    b = L.mat > 0
    L.poly([(sx - w("upper_arm") // 2, sy - 4), (sx + w("upper_arm") // 2, sy - 4), (ex + w("elbow") // 2 + 1, ey), (wx + w("wrist") // 2, wy),
            (wx - w("wrist") // 2, wy), (ex - w("elbow") // 2, ey)], "coat", 3)
    L.fill(poly_mask(L.w, L.h, [(sx - w("upper_arm") // 2, sy - 4), (sx - w("upper_arm") // 2 + 3, sy - 4), (ex - w("elbow") // 2 + 3, ey), (wx - w("wrist") // 2 + 2, wy), (wx - w("wrist") // 2, wy), (ex - w("elbow") // 2, ey)]) & (L.mat > 0) & ~b, "coat", 2)
    _outline(L, b)
    b = L.mat > 0
    hl = fig.px(a["hand"])
    L.poly([(wx - w("wrist") // 2, wy), (wx + w("wrist") // 2, wy), (wx + w("hand") // 2 + 1, wy + hl * 0.4), (wx + w("hand") // 2, wy + hl),
            (wx - w("hand") // 2 + 1, wy + hl), (wx - w("hand") // 2, wy + hl * 0.4)], "skin", 3)
    L.line(wx + w("hand") // 2 + 1, wy + 3, wx + w("hand") // 2 + 2, wy + int(hl * 0.5), "skin", 3)          # thumb
    L.line(wx, wy + int(hl * 0.6), wx, wy + hl - 1, "skin", 1)
    _outline(L, b)
    m = L.mat > 0
    body.mat[m], body.tone[m] = L.mat[m], L.tone[m]
    L = body
    J.update({"crown": (cx, top), "chin": (cx + 4, y("chin")), "neck": (cx, y("shoulder")), "shoulder": (sx, sy), "elbow": (ex, ey), "wrist": (wx, wy),
              "fingertip": (wx, wy + hl), "pelvis": (cx, y("crotch")), "knee": (cx, y("knee")), "ankle": (cx, y("ankle")), "floor": (cx, y("floor"))})
    return J


def head_side(L, fig, cx, top):
    H, y = fig.H, (lambda k: top + fig.y(k))
    d = fig.w("side", "head")
    back, face = cx - d // 2 + 2, cx + d // 2 + 2
    b = L.mat > 0
    L.fill(ellipse_mask(L.w, L.h, (back + face) / 2 - 1, top + H * 0.42, d / 2, H * 0.42), "skin", 3)
    L.poly([(cx - 3, y("eyes")), (face - 1, y("hairline") + 3), (face, y("eyes") + 1), (face + 3, y("nose")), (face, y("nose") + 2),
            (face, y("mouth") + 1), (face - 3, y("chin")), (cx + 1, y("chin")), (cx - 4, y("mouth") - 2)], "skin", 3)   # face and jaw
    L.fill(poly_mask(L.w, L.h, [(back, y("eyes")), (cx - 2, y("eyes")), (cx - 2, y("mouth")), (cx + 1, y("chin")), (back, y("chin"))]) & (L.mat > 0) & ~b, "skin", 2)
    # hair: cap from the forehead back to the nape
    cap = ellipse_mask(L.w, L.h, (back + face) / 2 - 2, top + H * 0.34, d / 2 + 1, H * 0.35)
    keep = (np.arange(L.h)[:, None] <= y("hairline") + 2) | ((np.arange(L.w)[None, :] < cx - 3) & (np.arange(L.h)[:, None] <= y("nose") + 1))
    L.fill(cap & keep, "hair", 2)
    L.fill(ellipse_mask(L.w, L.h, cx + 2, top + H * 0.13, d * 0.25, H * 0.06), "hair", 3)
    _outline(L, b)
    L.rect(cx - 3, y("eyes") - 1, cx - 1, y("nose") + 1, "skin", 2)                                  # ear
    L.line(cx - 4, y("eyes") - 1, cx - 4, y("nose") + 1, "line", 0)
    f = fig.spec["face"]
    ew, eh = max(fig.px(f["eye_width"]) - 2, 3), fig.px(f["eye_height"])
    ex = face - 5
    L.rect(ex - ew // 2, y("eyes") - eh // 2, ex + ew // 2, y("eyes") + eh // 2, "shirt", 4)
    L.rect(ex, y("eyes") - eh // 2, ex + ew // 2, y("eyes") + eh // 2, "hair", 0)
    L.line(ex - ew // 2 - 1, y("eyes") - eh // 2 - 1, ex + ew // 2 + 1, y("eyes") - eh // 2 - 1, "line", 0)
    L.line(ex - ew // 2, y("eyes") - eh // 2 - 4, ex + ew // 2 + 1, y("eyes") - eh // 2 - 4, "hair", 1)
    L.line(face - 5, y("mouth"), face - 1, y("mouth"), "line", 0)

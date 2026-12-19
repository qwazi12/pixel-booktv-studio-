"""Layer 4, foreground occluder: freight waiting by the door, close to the lens and out of the lamp."""


def build(sc):
    L = sc.layer("foreground")
    H = sc.h
    # big crate, bottom left
    L.rect(0, 170, 74, H - 1, "wood", 1)
    L.line(0, 170, 74, 170, "wood", 3)
    L.line(74, 171, 74, H - 1, "wood", 0)
    for x in (14, 30, 46, 62):
        L.line(x, 172, x, H - 1, "wood", 0)
    L.rect(0, 186, 74, 189, "wood", 0)
    L.line(0, 186, 74, 186, "wood", 2)
    for x, y in [(6, 178), (22, 180), (38, 177), (54, 181), (68, 178), (6, 198), (38, 201), (68, 197)]:
        L.px(x, y, "metal", 3)                                         # nail heads
    # parcel left on top of it, tied
    L.rect(8, 150, 50, 169, "kraft", 1)
    L.line(8, 150, 50, 150, "kraft", 3)
    L.line(50, 151, 50, 169, "kraft", 0)
    L.line(28, 150, 28, 169, "paper", 0)
    L.line(8, 159, 50, 159, "paper", 0)
    for x, y in [(27, 158), (29, 158), (26, 157), (30, 157), (28, 159)]:
        L.px(x, y, "paper", 1)                                         # the knot
    L.rect(36, 153, 45, 156, "paper", 0)                               # label
    # hand truck leaning against the crate
    L.line(86, 118, 98, 214, "signal", 2)
    L.line(87, 118, 99, 214, "signal", 1)
    L.line(80, 118, 92, 118, "signal", 3)
    L.line(80, 119, 80, 122, "signal", 2)
    L.poly([(92, 206), (118, 208), (118, 211), (93, 210)], "signal", 1)
    L.ellipse(100, 210, 6, 6, "ink", 0)
    L.ellipse(100, 210, 2, 2, "metal", 2)
    # corner of a crate, bottom right
    L.poly([(350, H - 1), (356, 194), (383, 192), (383, H - 1)], "wood", 1)
    L.line(356, 194, 383, 192, "wood", 3)
    L.line(368, 195, 366, H - 1, "wood", 0)
    return L

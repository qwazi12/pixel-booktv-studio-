"""Layer 1, background: the room shell and the night outside the door. Nothing here moves."""

BOAT = [
    "....k.......",
    "....k.......",
    "....kn......",
    "....knn.....",
    "....knnn....",
    "....k.......",
    "kkkkkkkkkkkk",
    ".kkkkkkkkkk.",
]
NOTE_A = ["pppppp", "pqqqqp", "pppppp", "pqqqpp", "pppppp", "pqqqqp", "pppppp"]
NOTE_B = ["rrrrr", "rqqqr", "rrrrr", "rqqrr", "rrrrr"]


def build(sc):
    L = sc.layer("background")
    W, H = sc.w, sc.h
    # wall: plaster above the rail, boarded wainscot below
    L.rect(0, 0, W - 1, 95, "wall", 2)
    L.rect(0, 96, W - 1, 97, "wood", 3)
    L.rect(0, 98, W - 1, 135, "wall", 1)
    for x in range(6, W, 12):
        L.line(x, 99, x, 135, "wall", 0)
    L.rect(0, 136, W - 1, 139, "wood", 2)
    L.line(0, 136, W - 1, 136, "wood", 3)
    # hand-placed plaster wear
    for x, y in [(96, 20), (97, 21), (97, 22), (98, 22), (240, 14), (241, 15), (241, 16), (242, 17),
                 (300, 24), (301, 24), (302, 25), (12, 60), (13, 61), (13, 62), (372, 70), (373, 71)]:
        L.px(x, y, "wall", 1)
    for x, y in [(180, 12), (181, 12), (182, 13), (350, 16), (351, 16), (150, 104), (151, 105)]:
        L.px(x, y, "wall", 3)
    # floor: boards running toward a vanishing point behind the desk
    L.rect(0, 140, W - 1, H - 1, "floor", 2)
    vx, vy = 200, 96
    for bx in range(-240, 660, 44):
        L.line(bx, H - 1, vx + (bx - vx) * (140 - vy) / (H - 1 - vy), 140, "floor", 1)
    for x0, x1, y in [(40, 110, 150), (150, 230, 164), (250, 360, 152), (90, 200, 186), (220, 330, 200), (0, 60, 176)]:
        L.line(x0, y, x1, y, "floor", 1)
    for x, y in [(120, 158), (121, 158), (300, 170), (301, 171), (170, 196), (171, 196), (172, 197)]:
        L.px(x, y, "floor", 3)
    # door opening and the harbor at night
    L.rect(26, 36, 78, 139, "wood", 3)
    L.rect(26, 36, 78, 37, "wood", 4)
    L.rect(30, 40, 74, 139, "night", 1)
    L.rect(30, 40, 74, 62, "night", 0)
    L.rect(30, 96, 74, 100, "night", 2)      # far quay wall
    L.rect(30, 101, 74, 139, "night", 0)     # water
    for x, y in [(36, 46), (52, 43), (66, 50), (44, 56), (70, 44), (60, 66), (34, 70)]:
        L.px(x, y, "night", 4)               # stars
    L.line(62, 80, 62, 95, "ink", 0)         # mooring lamp post
    L.px(62, 79, "coldglow", 4)
    L.px(61, 79, "coldglow", 2)
    L.px(63, 79, "coldglow", 2)
    L.px(62, 78, "coldglow", 2)
    for x0, x1, y in [(60, 64, 103), (61, 63, 106), (59, 65, 110), (61, 64, 115), (60, 62, 121), (58, 66, 128)]:
        L.line(x0, y, x1, y, "coldglow", 1)  # the lamp broken up on the water
    for x0, x1, y in [(34, 40, 108), (44, 52, 118), (33, 38, 126), (68, 72, 112), (46, 50, 133)]:
        L.line(x0, y, x1, y, "night", 3)
    L.sprite(BOAT, {"k": ("ink", 0), "n": ("night", 3)}, 36, 89)
    # door leaf swung into the room, seen edge-on and foreshortened
    L.poly([(75, 38), (90, 32), (90, 146), (75, 139)], "wood", 2)
    L.line(90, 32, 90, 146, "wood", 4)
    L.line(75, 38, 75, 139, "wood", 0)
    L.poly([(78, 46), (87, 43), (87, 84), (78, 85)], "wood", 1)
    L.poly([(78, 92), (87, 92), (87, 136), (78, 132)], "wood", 1)
    L.rect(86, 88, 88, 90, "brass", 3)
    L.px(89, 89, "brass", 4)
    L.rect(30, 138, 74, 139, "floor", 3)     # worn threshold
    # pigeonhole shelving fixed to the wall
    L.rect(102, 26, 228, 94, "wood", 3)
    L.rect(102, 26, 228, 27, "wood", 4)
    for r in range(3):
        for c in range(5):
            x0, y0 = 105 + c * 25, 29 + r * 22
            L.rect(x0, y0, x0 + 21, y0 + 19, "wood", 0)
            L.line(x0, y0 + 19, x0 + 21, y0 + 19, "wood", 1)
    # window with slatted blind
    L.rect(318, 32, 368, 88, "wood", 3)
    L.rect(321, 35, 365, 85, "night", 1)
    for y in range(37, 85, 4):
        L.line(321, y, 365, y, "metal", 2)
        L.line(321, y + 1, 365, y + 1, "night", 0)
    L.line(343, 35, 343, 85, "wood", 2)
    for x, y in [(352, 51), (353, 51), (352, 55), (353, 55), (354, 55), (352, 59), (353, 59)]:
        L.px(x, y, "coldglow", 1)            # a quay light caught between slats
    L.rect(316, 89, 370, 90, "wood", 4)
    # notice board with pinned slips
    L.rect(236, 58, 262, 90, "wood", 2)
    L.rect(238, 60, 260, 88, "kraft", 1)
    L.sprite(NOTE_A, {"p": ("paper", 2), "q": ("paper", 0)}, 240, 62)
    L.sprite(NOTE_B, {"r": ("paper", 1), "q": ("paper", 0)}, 249, 64)
    L.sprite(NOTE_B, {"r": ("paper", 2), "q": ("paper", 0)}, 248, 73)
    L.sprite(NOTE_A, {"p": ("paper", 1), "q": ("paper", 0)}, 241, 76)
    for x, y in [(243, 62), (251, 64), (250, 73), (244, 76)]:
        L.px(x, y, "brass", 4)
    # coat hook rail by the door with a coil of line
    L.rect(92, 60, 100, 61, "wood", 4)
    L.px(94, 62, "metal", 4)
    L.px(98, 62, "metal", 4)
    for dx, dy in [(0, 0), (1, 0), (-1, 1), (2, 1), (-1, 2), (2, 2), (-1, 3), (2, 3), (-1, 4), (2, 4), (0, 5), (1, 5),
                   (0, 6), (1, 7), (0, 8), (1, 9)]:
        L.px(97 + dx, 63 + dy, "kraft", 3)
    return L

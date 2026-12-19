"""Layer 2, midground props: everything the worker can touch. Desk, lamp, parcels, clip and the claim slip."""

LAMP = [
    ".....mm.....",
    "....mMMm....",
    "...mMMMMm...",
    "..mMMMMMMm..",
    ".mMMMMMMMMm.",
    "mmmmmmmmmmmm",
    "...gGGGGg...",
    "....gGGg....",
]
CLOCK = [
    "...kkkkk...",
    ".kkpppppkk.",
    ".kppppkppk.",
    "kpppppkpppk",
    "kpppppkpppk",
    "kppppkkpppk",
    "kpppkpppppk",
    "kppkppppppk",
    ".kpppppppk.",
    ".kkpppppkk.",
    "...kkkkk...",
]
# sprung brass clip screwed to the desk, side on: a lever with a thumb tab up at the right, a coiled
# spring at the pivot, and a toothed jaw at the left biting down on the slip
CLIP = [
    "...............BB.",
    ".............BBBb.",
    "...........BBBb...",
    ".........BBBb.....",
    ".......BBBkww.....",
    ".....BBBb.wkkw....",
    "...BBBb...wkkw....",
    ".BBBb......ww.....",
    "BBb.....bbbbbbbbbb",
    "BkB.....bBBBBBBBsb",
    "k.k.....kkkkkkkkkk",
]
MUG = ["cccc.", "cCCcc", "cCCcc", "cCCc.", "cccc."]
BELL = ["..B..", ".bBb.", "bBBBb", "bbbbb"]
STAMP = [".ww.", ".ww.", "wWWw", "kkkk"]

# pigeonholes: (column, row, x offset, width, height, tone, tied with string?)
PARCELS = [
    (0, 0, 2, 12, 9, 2, True), (0, 0, 15, 5, 13, 1, False), (1, 0, 3, 16, 6, 3, True),
    (2, 0, 1, 8, 11, 2, False), (2, 0, 10, 9, 7, 1, True), (4, 0, 4, 14, 10, 2, True),
    (0, 1, 4, 15, 12, 2, True), (1, 1, 1, 7, 8, 3, False), (1, 1, 9, 10, 14, 1, True),
    (3, 1, 3, 13, 7, 2, True), (4, 1, 2, 6, 15, 3, False), (4, 1, 9, 10, 9, 1, True),
    (0, 2, 1, 9, 6, 1, False), (1, 2, 5, 13, 11, 2, True), (2, 2, 2, 17, 13, 3, True),
    (3, 2, 1, 7, 10, 2, False), (3, 2, 9, 11, 5, 1, True),
]


def parcel(L, x, y, w, h, tone, tied):
    """A wrapped box sitting on y (its base row). Top edge catches a lighter tone."""
    L.rect(x, y - h + 1, x + w - 1, y, "kraft", tone)
    L.line(x, y - h + 1, x + w - 1, y - h + 1, "kraft", min(tone + 1, 4))
    L.line(x + w - 1, y - h + 2, x + w - 1, y, "kraft", max(tone - 1, 0))
    if tied:
        L.line(x + w // 2, y - h + 1, x + w // 2, y, "paper", 1)
        if h > 7:
            L.line(x, y - h // 2, x + w - 1, y - h // 2, "paper", 1)
            L.px(x + w // 2, y - h // 2, "paper", 3)


def build(sc):
    L = sc.layer("midground")
    for c, r, dx, w, h, tone, tied in PARCELS:
        parcel(L, 105 + c * 25 + dx, 29 + r * 22 + 18, w, h, tone, tied)
    # address tags, placed one by one
    for x, y in [(138, 62), (139, 62), (186, 43), (187, 43), (214, 84)]:
        L.px(x, y, "signal", 3)                                           # red customs tags
    for x, y in [(109, 42), (110, 42), (132, 44), (133, 44), (210, 41), (112, 62), (113, 62), (188, 66), (160, 84), (161, 84)]:
        L.px(x, y, "paper", 3)
    # sacks and a crate left under the shelving
    L.rect(112, 116, 142, 141, "wood", 2)
    L.rect(112, 116, 142, 117, "wood", 3)
    for x in (119, 127, 135):
        L.line(x, 118, x, 141, "wood", 1)
    L.line(112, 128, 142, 128, "wood", 1)
    L.ellipse(160, 132, 12, 11, "kraft", 2)
    L.ellipse(158, 129, 8, 6, "kraft", 3)
    L.rect(156, 119, 163, 122, "kraft", 2)
    L.line(155, 122, 164, 122, "paper", 1)
    parcel(L, 172, 142, 22, 14, 2, True)
    parcel(L, 176, 128, 13, 8, 3, True)
    # wall clock, a little after closing
    L.sprite(CLOCK, {"k": ("wood", 4), "p": ("paper", 2)}, 276, 22)
    L.px(281, 27, "ink", 0); L.px(281, 26, "ink", 0); L.px(280, 28, "ink", 0); L.px(279, 29, "ink", 0); L.px(278, 30, "ink", 0)
    # standing desk
    L.poly([(244, 111), (350, 111), (356, 118), (238, 118)], "wood", 3)   # top surface
    L.line(244, 111, 350, 111, "wood", 2)
    L.rect(238, 119, 356, 123, "wood", 2)                                 # slab edge
    L.line(238, 119, 356, 119, "wood", 4)
    L.rect(244, 124, 350, 176, "wood", 2)                                 # carcass
    L.rect(244, 124, 350, 126, "wood", 1)
    for x0, x1 in [(250, 294), (300, 344)]:
        L.rect(x0, 132, x1, 170, "wood", 1)
        L.rect(x0 + 2, 134, x1 - 2, 168, "wood", 2)
        L.line(x0 + 2, 134, x1 - 2, 134, "wood", 3)
    L.rect(295, 148, 299, 152, "brass", 2)
    L.px(297, 150, "brass", 4)
    L.rect(244, 177, 249, 181, "wood", 1)
    L.rect(345, 177, 350, 181, "wood", 1)
    # things on the desk
    parcel(L, 322, 110, 24, 12, 2, True)
    parcel(L, 326, 98, 15, 8, 3, True)
    L.sprite(MUG, {"c": ("signal", 1), "C": ("signal", 3)}, 306, 108)
    L.sprite(BELL, {"b": ("brass", 2), "B": ("brass", 4)}, 314, 111)
    L.sprite(STAMP, {"w": ("signal", 2), "W": ("signal", 4), "k": ("ink", 0)}, 300, 112)
    L.rect(293, 116, 300, 117, "metal", 1)                                # ink pad
    L.line(293, 115, 300, 115, "metal", 3)
    # the claim slip: pinned at its right end, left corner lifted by the draft
    L.poly([(256, 113), (290, 113), (291, 116), (255, 116)], "paper", 3)
    L.line(262, 115, 284, 115, "paper", 1)                                # a line of writing
    L.line(266, 114, 280, 114, "paper", 1)
    for x, y, t in [(255, 112, 3), (254, 111, 3), (253, 110, 4), (252, 109, 4), (251, 109, 4), (250, 108, 4), (249, 108, 3),
                    (254, 112, 2), (253, 111, 2), (252, 110, 2), (251, 110, 2), (250, 109, 2), (253, 112, 1), (252, 111, 1),
                    (255, 113, 2), (254, 113, 1), (253, 113, 1), (252, 113, 0), (251, 113, 0)]:
        L.px(x, y, "paper", t)                                            # the curl and its shadow
    L.sprite(CLIP, {"b": ("brass", 2), "B": ("brass", 4), "s": ("metal", 4), "k": ("ink", 0), "w": ("metal", 3)}, 285, 104)
    # pendant lamp
    L.line(268, 0, 268, 40, "ink", 0)
    L.sprite(LAMP, {"m": ("metal", 1), "M": ("metal", 2), "g": ("glow", 3), "G": ("glow", 4)}, 262, 40)
    return L

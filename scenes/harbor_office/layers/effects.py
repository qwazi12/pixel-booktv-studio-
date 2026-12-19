"""Layer 6, effects: small emissive marks laid over the lit picture."""

# dust caught in the lamp cone: (x, y, tone)
MOTES = [(250, 70, 1), (262, 84, 2), (281, 66, 1), (290, 92, 1), (243, 96, 1), (300, 78, 2), (272, 100, 1),
         (232, 104, 0), (310, 100, 0), (256, 60, 0), (286, 54, 2)]
# the draft: a loose receipt lifted off the floor, and tick marks off the slip's corner
RECEIPT = ["pp..", "pPp.", ".pPp", "..pp"]


def build(sc):
    L = sc.layer("effects")
    for x, y, t in MOTES:
        L.px(x, y, "glow", t)
    # bloom under the shade: a dithered ring, placed by hand
    for x, y in [(264, 49), (266, 50), (268, 51), (270, 50), (272, 49), (265, 51), (271, 51), (268, 53), (266, 52), (270, 52)]:
        L.px(x, y, "glow", 1)
    L.sprite(RECEIPT, {"p": ("paper", 2), "P": ("paper", 4)}, 146, 166)
    for x, y in [(141, 170), (142, 171), (138, 173), (150, 163), (152, 162)]:
        L.px(x, y, "paper", 1)
    for x, y in [(247, 106), (246, 104)]:
        L.px(x, y, "paper", 2)
    return L

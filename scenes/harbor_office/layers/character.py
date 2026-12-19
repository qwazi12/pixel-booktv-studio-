"""Layer 3, the worker. Limbs hang on a jointed rig; face, hands and shoes are typed pixel grids."""
from cel import rig

# joints: pelvis is the root; every other joint is a bone length and an absolute angle
ROOT = {"pelvis": (214, 130)}
BONES = [
    ("chest", "pelvis", 32, -70),
    ("neck", "chest", 6, -78),
    ("elbow_far", "chest", 16, 60),
    ("wrist_far", "elbow_far", 10, 15),
    ("elbow_near", "chest", 21, 0),
    ("wrist_near", "elbow_near", 25, 16),
    ("knee_far", "pelvis", 27, 108),
    ("ankle_far", "knee_far", 25, 99),
    ("knee_near", "pelvis", 27, 86),
    ("ankle_near", "knee_near", 25, 92),
]

HEAD = [
    "......hhhhhh......",
    "....hhhHHhhhhh....",
    "...hhhHHHHhhhhh...",
    "..hhhhHHhhhhhhhh..",
    "..hhhhhhhhhhhhhh..",
    ".hhhhhhhhhhhsssS..",
    ".hhhhhhhhhsssssSS.",
    ".hhhhhhhdsssssssS.",
    ".hhhhhhdssskkkksS.",
    "..hhhhddsssswkssSS",
    "..hhhbdddsssssssSS",
    "...hhbsddssssssSS.",
    "...hdbssdsssssss..",
    "....dsssssssmmm...",
    "....ddsssssssss...",
    ".....ddssssssd....",
    "......dddsssd.....",
    ".......ddddd......",
]
HEAD_KEY = {"h": ("hair", 2), "H": ("hair", 4), "s": ("skin", 2), "S": ("skin", 3), "d": ("skin", 1),
            "k": ("ink", 0), "w": ("paper", 3), "m": ("skin", 0), "b": ("brass", 3)}

# near hand, seen from the side: back of the hand up, index finger straight down onto the slip,
# three fingers curled under with a dark gap between each, thumb tucked below the palm
HAND_NEAR = [
    "..SSSSS.......",
    ".SSSSSSSS.....",
    "sSSSSSSSSSS...",
    "ssSSoSSoSSSSS.",
    ".ssSoSSoSSoSSS",
    ".osssosssosSSS",
    "..oooooooo.sSS",
    "...ttt.....sSS",
    "..ttto.....sSo",
    "...oo......oso",
]
# far hand: flat on the corner of the desk, four fingers over the edge, each one separate
HAND_FAR = [
    ".sSSSSs.",
    "sSSSSSSs",
    "sSoSoSoS",
    "sSoSoSoS",
    "osososos",
    ".o.o.o.o",
]
HAND_KEY = {"s": ("skin", 2), "S": ("skin", 3), "d": ("skin", 1), "o": ("skin", 0), "t": ("skin", 2)}
SHOE = [
    "...kkkk.......",
    "..kkkkkkk.....",
    ".kkkKKkkkkk...",
    "kkkkkkkKKkkkk.",
    "kkkkkkkkkkkkkk",
    "llllllllllllll",
]
SHOE_KEY = {"k": ("hair", 1), "K": ("hair", 3), "l": ("ink", 0)}


def build(sc):
    L = sc.layer("character")
    J = {k: (round(x), round(y)) for k, (x, y) in rig.solve(ROOT, BONES).items()}
    L.joints = J
    # far leg and far arm first: they sit behind the body, one tone down
    L.capsule(J["pelvis"], J["knee_far"], 5, 4, "cloth", 1)
    L.capsule(J["knee_far"], J["ankle_far"], 4, 3, "cloth", 1)
    L.sprite(SHOE, SHOE_KEY, J["ankle_far"][0] - 5, J["ankle_far"][1] - 1)
    L.capsule(J["chest"], J["elbow_far"], 4, 3, "coat", 0)
    L.capsule(J["elbow_far"], J["wrist_far"], 3, 3, "coat", 0)
    L.sprite(HAND_FAR, HAND_KEY, J["wrist_far"][0] - 2, J["wrist_far"][1] - 4)
    # near leg
    L.capsule(J["pelvis"], J["knee_near"], 6, 5, "cloth", 2)
    L.capsule(J["knee_near"], J["ankle_near"], 5, 4, "cloth", 2)
    L.sprite(SHOE, SHOE_KEY, J["ankle_near"][0] - 5, J["ankle_near"][1] - 1)
    # torso: jacket hung between pelvis and chest, leaning into the desk
    px, py = J["pelvis"]
    cx, cy = J["chest"]
    L.poly([(px - 9, py + 3), (cx - 10, cy - 1), (cx - 4, cy - 5), (cx + 5, cy - 2), (cx + 7, cy + 6), (px + 9, py + 3)], "coat", 2)
    L.line(px - 9, py + 3, cx - 10, cy - 1, "coat", 1)                 # back seam
    L.line(px - 8, py + 3, cx - 9, cy - 1, "coat", 1)
    L.poly([(cx + 2, cy + 4), (cx + 7, cy + 6), (px + 9, py + 3), (px + 3, py + 3)], "cloth", 3)   # apron front
    L.line(cx + 2, cy + 4, px + 3, py + 3, "cloth", 1)
    L.line(px - 9, py + 3, px + 9, py + 3, "ink", 0)                   # hem
    L.rect(px - 2, py - 8, px + 1, py - 4, "coat", 1)                  # pocket
    L.line(px - 2, py - 8, px + 1, py - 8, "coat", 3)
    for x, y in [(cx - 1, cy - 5), (cx, cy - 4), (cx + 1, cy - 4), (cx + 2, cy - 3), (cx + 3, cy - 3)]:
        L.px(x, y, "coat", 4)                                          # collar
    # neck and head
    nx, ny = J["neck"]
    L.rect(nx - 3, ny - 1, nx + 2, ny + 4, "skin", 1)
    L.sprite(HEAD, HEAD_KEY, nx - 8, ny - 17)
    # near arm over everything
    L.capsule(J["chest"], J["elbow_near"], 5, 4, "coat", 2)
    L.capsule(J["elbow_near"], J["wrist_near"], 4, 3, "coat", 2)
    ex, ey = J["elbow_near"]
    for dx, dy in [(-2, 3), (-1, 4), (0, 4), (1, 4)]:
        L.px(ex + dx, ey + dy, "coat", 0)                              # crease under the elbow
    wx, wy = J["wrist_near"]
    L.rect(wx - 2, wy - 3, wx - 1, wy + 3, "coat", 4)                  # cuff
    L.sprite(HAND_NEAR, HAND_KEY, wx, wy - 3)
    return L

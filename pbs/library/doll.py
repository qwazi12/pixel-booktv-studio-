# Paper-doll characters on the v3 engine (rules 2, 5, 11, 13 in docs/RULES.md).
# The head is drawn once and locked (PixelLab: "fixed head" keeps the face the same in every frame).
# The body is rebuilt each frame from a skeleton pose; far-side limbs use a ramp one step darker so the
# near and far arm and leg never merge. Long robes cover the legs; the hem follows the feet.
import math
import numpy as np
from PIL import Image
from pbs.engine import pix2
from pbs.engine.pix2 import Canvas, shade
from pbs.engine import palette as PAL

# Walk key poses from Slynyrd's walk tutorial (thigh angle from vertical, + = forward; knee bend)
WALK_KEYS = [((22, 4), (-18, 14)),    # contact
             ((13, 14), (-22, 34)),   # down
             ((2, 6), (6, 56)),       # passing
             ((-10, 4), (22, 26))]    # up

def walk_pose(f, stride=1.25, arm_swing=1.6):
    """f: frame 0..7 of an 8-frame cycle (frames 4-7 swap the legs)."""
    a, b = WALK_KEYS[f % 4]
    if f % 8 >= 4: a, b = b, a
    a = (a[0] * stride, a[1]); b = (b[0] * stride, b[1])
    return dict(near=a, far=b, arms=(-a[0] * 0.8 * arm_swing, -b[0] * 0.8 * arm_swing), walk=True)

def idle_pose(t, breath=1.0):
    return dict(near=(3, 3), far=(-3, 3), arms=(4, -3), walk=False, breath=breath * math.sin(t * 2 * math.pi / 3.0))

# Default looks; an episode's cast block in episode.json overrides these.
SPECS = {
    'seldon': dict(skin='skin_3', robe='robe_blue', hair='hair_grey', trim='gold', beard=True, bald=True),
    'settler1': dict(skin='skin_2', robe='moss', hair='hair_dark', trim='wood', beard=False, bald=False),
    'settler2': dict(skin='skin_5', robe='robe_red', hair='hair_brown', trim='wood', beard=False, bald=False),
}

# The Doll class was retired: every show now draws people with pbs.library.character.Character (one shared design).

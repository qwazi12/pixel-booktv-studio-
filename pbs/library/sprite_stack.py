# render_stack_image() is copied from danielwh2/sprite-stacking (skills/sprite-stacking/scripts/views_to_slices.py)
# under the MIT License, reproduced below.
#
# MIT License
#
# Copyright (c) 2026 Daniel White
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

import math
import numpy as np
from PIL import Image


def render_stack_image(
    vol: np.ndarray,
    angle_deg: float,
    squash: float = 0.75,
    spacing: float = 1.0,
    shadow: bool = True,
    outline: bool = True,
) -> Image.Image:
    """Render one crisp 1x art-pixel frame of the stacked volume for visual verification."""
    n, h, w = vol.shape[:3]
    diag = int(math.ceil(math.hypot(w, h))) + 8
    lift_max = int(math.ceil((n - 1) * spacing))
    cw = diag + 12
    ch = int(math.ceil(diag * squash)) + lift_max + 16
    cx = cw // 2
    base_y = ch - int(math.ceil(diag * squash / 2)) - 6

    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    canvas = np.zeros((ch, cw, 4), dtype=np.uint8)
    yy, xx = np.mgrid[0:ch, 0:cw]
    dx = xx - cx

    if shadow:
        # Union footprint of all slices projected flat on the ground, offset down-right
        footprint = (vol[..., 3] > 0).any(axis=0)
        foot_img = np.zeros((h, w, 4), dtype=np.uint8)
        foot_img[footprint] = (0, 0, 0, 255)
        dy_s = (yy - (base_y + 3)) / squash
        dx_s = (xx - (cx + 2))
        sx = np.rint(dx_s * ca + dy_s * sa + (w - 1) * 0.5).astype(np.int32)
        sy = np.rint(-dx_s * sa + dy_s * ca + (h - 1) * 0.5).astype(np.int32)
        valid = (sx >= 0) & (sx < w) & (sy >= 0) & (sy < h)
        vy, vx = np.nonzero(valid)
        hit = foot_img[sy[vy, vx], sx[vy, vx], 3] > 0
        canvas[vy[hit], vx[hit]] = (186, 198, 212, 255)

    body = np.zeros((ch, cw, 4), dtype=np.uint8)
    for z in range(n):
        occ_z = vol[z, ..., 3] > 0
        if not occ_z.any():
            continue
        ys_z, xs_z = np.nonzero(occ_z)
        x_lo, x_hi = int(xs_z.min()) - (w - 1) * 0.5, int(xs_z.max()) - (w - 1) * 0.5
        y_lo, y_hi = int(ys_z.min()) - (h - 1) * 0.5, int(ys_z.max()) - (h - 1) * 0.5
        lift_y = round(z * spacing)
        corners_x = [cx + ca * cx0 - sa * cy0 for cx0 in (x_lo, x_hi) for cy0 in (y_lo, y_hi)]
        corners_y = [base_y - lift_y + (sa * cx0 + ca * cy0) * squash for cx0 in (x_lo, x_hi) for cy0 in (y_lo, y_hi)]
        bx0 = max(0, int(math.floor(min(corners_x))) - 1)
        bx1 = min(cw, int(math.ceil(max(corners_x))) + 2)
        by0 = max(0, int(math.floor(min(corners_y))) - 1)
        by1 = min(ch, int(math.ceil(max(corners_y))) + 2)
        if bx0 >= bx1 or by0 >= by1:
            continue
        sub_dx = dx[by0:by1, bx0:bx1]
        sub_dy = (yy[by0:by1, bx0:bx1] - (base_y - lift_y)) / squash
        sx = np.rint(sub_dx * ca + sub_dy * sa + (w - 1) * 0.5).astype(np.int32)
        sy = np.rint(-sub_dx * sa + sub_dy * ca + (h - 1) * 0.5).astype(np.int32)
        valid = (sx >= 0) & (sx < w) & (sy >= 0) & (sy < h)
        vy, vx = np.nonzero(valid)
        px = vol[z, sy[vy, vx], sx[vy, vx]]
        opaque = px[:, 3] > 0
        body[by0 + vy[opaque], bx0 + vx[opaque]] = px[opaque]

    if outline:
        alpha = body[..., 3] > 0
        pad = np.pad(alpha, 1)
        ring = ~alpha & (pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:])
        canvas[ring] = (24, 28, 36, 255)

    solid = body[..., 3] > 0
    canvas[solid] = body[solid]
    return Image.fromarray(canvas)

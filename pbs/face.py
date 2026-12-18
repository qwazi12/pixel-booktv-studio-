"""Drawn face parts for close-up acting: eyes with lids, brows, a library of mouth drawings.

Faces act in poses and holds (see docs/reference-study). Continuous parts (lids, brows, gaze) ease between
authored keys with pbs.acting.track; the mouth is a set of discrete drawings that swap on a drawing exposure,
the way a hand-animated close-up does. All coordinates are native pixels relative to the brush passed in, so
an episode owns where the face sits and which palette indices it uses.
"""
from pbs.acting import track


def aim(target, *, origin, pixels_per_step, x_limits, y_limits):
    """Map a screen target to iris offsets in native pixels.

    Set origin to the point that reads as neutral in this framing. Each
    positive scale gives the screen distance per pixel of iris travel.
    Limits belong to the drawing, so small eyes need no global assumptions.
    Keep fractional positions until the brush draws the eye.
    """
    def axis(value, center, scale, limits):
        low, high = limits
        if scale <= 0 or low > high:
            raise ValueError("Expected positive gaze scale and ordered limits")
        return max(low, min(high, (value - center) / scale))

    x, y = target
    return (axis(x, origin[0], pixels_per_step[0], x_limits),
            axis(y, origin[1], pixels_per_step[1], y_limits))


def pick(frame, *keys):
    """Discrete choice: the value of the last key whose time has been reached (a held drawing)."""
    if not keys or any(a[0] >= b[0] for a, b in zip(keys, keys[1:])):
        raise ValueError('expected strictly increasing times')
    value = keys[0][1]
    for start, v in keys:
        if frame >= start:
            value = v
    return value


def tracks(frame, keys):
    """Ease every named channel of an expression timeline: {'open': ((t, v), ...), ...} -> {'open': v, ...}."""
    return {name: track(frame, *ks) for name, ks in keys.items()}


def eye(e, w, p, inner, ink):
    """One eye at brush e, half-width w. inner is +1 when the nose is to the right of this eye.

    p: open (0..1.2, 0 shut), squint (0..1, lower lid rises), look (px), look_y (px), raise (brow lift px),
       worry (inner brow end lift px; negative knits the brow down for focus).
    ink: dict of palette indices: line, white, iris, pupil, shine, brow, skin, crease.
    """
    height = round(10*p['open'])
    lower = round(height*(1 - 0.75*p['squint']))
    raise_ = p['raise']
    inner_x, outer_x = inner*w, -inner*w
    # Brow: outer end, a mid bend, inner end. Worry lifts the inner end; focus pulls it down and in.
    e.line(ink['brow'], outer_x, -14 - raise_*.7, -inner*4, -19 - raise_, inner_x - inner*2*min(0, p['worry']),
           -15 - raise_ - p['worry'], w=4)
    if height < 3:
        # Shut: a lash line with a slight downward arc, lower when smiling.
        e.line(ink['line'], -w - 3, 1, -w + 4, 3 + round(p['squint']*2), w - 4, 3 + round(p['squint']*2), w, 1, w=3)
        return
    e.oval(ink['white'], -w, -height, w, lower)
    ix, iy = round(p['look']), round(p.get('look_y', 0))
    e.oval(ink['iris'], ix - 7, iy + 1 - height, ix + 6, iy + min(height, lower + 2))
    e.oval(ink['pupil'], ix - 5, iy + 1, ix + 4, iy + min(height, lower + 1))
    e.oval(ink['shine'], ix + 1, iy - 3, ix + 4, iy)
    if lower < height:
        # The cheek pushes the lower lid up: cover the bottom of the eye with skin and draw a soft crease.
        e.box(ink['skin'], -w, lower + 1, w, height + 1)
        e.line(ink['crease'], -w + 3, lower + 1, 0, lower + 2, w - 3, lower + 1)
    # Upper lash line, heavier toward the outer corner, with a flick.
    e.line(ink['line'], -w - 3, 0, -w + 3, -height, w - 5, -height, w, 0, w=3)
    e.line(ink['line'], outer_x, -2, outer_x - inner*4, -5)


# Mouth drawings in face-local pixels, centred near (12, 41). Each is a list of (kind, colour role, points, width).
MOUTHS = {
    'flat':  [('line', 'line', (-4, 41, 7, 39, 18, 39, 29, 42), 3), ('line', 'lip', (8, 46, 17, 46), 1)],
    'press': [('line', 'line', (0, 43, 6, 41, 19, 41, 25, 43), 3), ('line', 'lip', (9, 46, 16, 46), 1),
              ('line', 'crease', (11, 50, 14, 50), 1)],
    'frown': [('line', 'line', (-2, 45, 6, 41, 18, 41, 27, 46), 3), ('line', 'lip', (9, 47, 16, 47), 1)],
    'o':     [('oval', 'line', (7, 37, 18, 48), 0), ('oval', 'inside', (9, 39, 16, 46), 0),
              ('line', 'lip', (10, 50, 15, 50), 1)],
    'sigh':  [('poly', 'line', (-1, 40, 26, 39, 21, 46, 12, 48, 4, 46), 0),
              ('poly', 'inside', (2, 41, 23, 40, 19, 44, 12, 46, 6, 44), 0), ('line', 'lip', (8, 50, 17, 50), 1)],
    'part':  [('poly', 'line', (2, 40, 23, 40, 18, 44, 12, 45, 7, 44), 0),
              ('line', 'inside', (6, 41, 19, 41), 2), ('line', 'lip', (9, 48, 16, 48), 1)],
    'smile': [('line', 'line', (-4, 36, 7, 43, 18, 43, 29, 35), 3), ('line', 'lip', (8, 47, 17, 47), 1)],
    'grin':  [('poly', 'line', (-5, 35, 30, 34, 25, 44, 13, 49, 1, 45), 0),
              ('poly', 'inside', (-2, 37, 27, 36, 23, 43, 13, 47, 3, 44), 0),
              ('poly', 'teeth', (-1, 37, 26, 36, 24, 39, 0, 40), 0),
              ('poly', 'tongue', (6, 45, 13, 43, 20, 45, 13, 47), 0), ('line', 'lip', (8, 51, 17, 51), 1)],
}


def mouth(m, shape, ink):
    """Draw one mouth drawing at brush m. ink roles: line, lip, inside, teeth, tongue, crease."""
    for kind, role, pts, width in MOUTHS[shape]:
        if kind == 'line':
            m.line(ink[role], *pts, w=width)
        elif kind == 'oval':
            m.oval(ink[role], *pts)
        else:
            m.poly(ink[role], *pts)

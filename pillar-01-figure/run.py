"""Run cycle for the Pillar 01 characters: poses and checks. sheets.py draws them.

Eight drawings, two steps: contact, down, push-off, flight, then the same on the other leg.
Same bodies as the walk; only the poses change.
"""
from figure import *

STEP = {'Man': 20, 'Woman': 19}                    # travel per drawing
HIPS = {0: -2.9, 1: -5.6, 2: -1.9, 3: 0.9}         # hip height against standing
LEAN = {'Man': 10, 'Woman': 8}
ARMS = {0: (-48, 40), 1: (-30, 58), 2: (2, 92), 3: (24, 114), 4: (31, 121), 5: (14, 104), 6: (-18, 70), 7: (-40, 48)}


def run_leg(C, ph):
    s, L, A, k = STEP[C['name']], C['foot'], C['ankle'], C['H'] / 96
    heel = 12.0 * k
    if ph <= 1:                                     # flat and planted, one step back per drawing
        ang = 5 if ph == 0 else 0
        a = math.radians(ang); hx = heel - ph * s
        return (hx + 2.4 * math.cos(a) - A * math.sin(a), 2.4 * math.sin(a) + A * math.cos(a)), ang, (hx, 0)
    if ph == 2:                                     # toe planted, driving off
        ang, tx = -36, heel + L - 2 * s
        a = math.radians(ang); hx, hy = tx - L * math.cos(a), -L * math.sin(a)
        return (hx + 2.4 * math.cos(a) - A * math.sin(a), hy + 2.4 * math.sin(a) + A * math.cos(a)), ang, (tx, 0)
    x, y, ang = {3: (-27, 18, -70), 4: (-22, 28, -92), 5: (-9, 27, -66), 6: (9, 20, -22), 7: (19, 13, 6)}[ph]
    return (x * k, y * k), ang, None


def run_pose(C, f):
    near, far = f % 8, (f + 4) % 8
    hip = (0.0, C['hip_c'] + C['bob'] + HIPS[f % 4] * C['H'] / 96)
    le = math.radians(LEAN[C['name']])
    J = dict(hip=hip, legs={}, arms={}, neck=(hip[0] + C['neck'] * math.sin(le), hip[1] + C['neck'] * math.cos(le)))
    for n, ph in (('near', near), ('far', far)):
        ank, ang, piv = run_leg(C, ph)
        fwd = math.cos(math.radians(ph * 45))        # +1 leg ahead, -1 leg behind
        h = (hip[0] + fwd * 1.0, hip[1])
        knee, over = ik(h, ank, C['thigh'], C['shin'])
        J['legs'][n] = dict(hip=h, knee=knee, ankle=ank, ang=ang, piv=piv, over=over, ph=ph)
        u, w = (math.radians(q) for q in ARMS[ph])
        sh = (J['neck'][0] - 1.2 - fwd * 2.0, J['neck'][1] - C['sh_drop'])
        el = (sh[0] + C['upper'] * math.sin(u), sh[1] - C['upper'] * math.cos(u))
        wr = (el[0] + C['fore'] * .92 * math.sin(w), el[1] - C['fore'] * .92 * math.cos(w))
        J['arms'][n] = dict(sh=sh, el=el, wr=wr, ang=ARMS[ph][1])
    return J


def checks():
    out = {}
    for C in (MAN, WOMAN):
        s, slide, over, low, air, bend = STEP[C['name']], 0, -99, 99, [], {}
        for f in range(8):
            J, Q = run_pose(C, f), run_pose(C, (f + 1) % 8)
            ys = [min(y for _, y in foot_poly(C, J['legs'][n]['ankle'], J['legs'][n]['ang'])) for n in ('near', 'far')]
            low = min(low, *ys)
            if min(ys) > .5: air.append(f + 1)
            for n in ('near', 'far'):
                a, b = J['legs'][n], Q['legs'][n]; over = max(over, a['over'])
                h, k, q = a['hip'], a['knee'], a['ankle']
                bend[a['ph']] = round(math.degrees(math.atan2(k[0] - h[0], h[1] - k[1]) - math.atan2(q[0] - k[0], k[1] - q[1])))
                if a['ph'] == 0: slide = max(slide, abs(a['piv'][0] - b['piv'][0] - s))
                if a['ph'] == 1: slide = max(slide, abs(a['piv'][0] + C['foot'] - b['piv'][0] - s))
        out[C['name']] = dict(foot_slide_px=round(slide, 3), leg_overreach_px=round(max(over, 0), 2), lowest_foot_px=round(low, 2), airborne_drawings=air,
                              step_over_height=round(4 * s / C['H'], 2), bob_over_height=round((max(HIPS.values()) - min(HIPS.values())) / 96, 3), knee_bend_by_phase=[bend[i] for i in range(8)])
    return out

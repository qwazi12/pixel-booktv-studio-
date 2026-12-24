"""The gate. Reads the three data files, never the drawing, and gives every rule PASS, FAIL, UNKNOWN or WARN with evidence.

Any FAIL or UNKNOWN blocks. UNKNOWN means the data needed to judge is missing, which is not a pass.
"""
import json, math
import numpy as np
from space import Scene, V, axes, inside, norm, place
import proxy

VERSION = '3'
# Real-world sizes in metres. A thing outside its range is a scale error, whatever the picture looks like.
SIZES = dict(person=dict(height=(1.45, 2.05)), train=dict(door_height=(1.85, 2.3), door_width=(.8, 1.9), car_width=(2.5, 3.4)), bench=dict(seat_height=(.38, .52), width=(1.0, 3.0)),
             door=dict(door_height=(1.95, 2.4), door_width=(.7, 1.2), handle_height=(.85, 1.2)))
PACE = dict(run=(1.9, 8.0), walk=(.3, 2.3)); SUB = 48


class Report:
    def __init__(self, sc): self.rows, self.sc = [], sc
    def add(self, id, status, where, evidence, need='', repair=''): self.rows.append(dict(id=id, status=status, where=where, evidence=evidence, tolerance=need, repair=repair if status != 'PASS' else ''))
    def test(self, id, ok, where, evidence, need='', repair=''): self.add(id, 'PASS' if ok else 'FAIL', where, evidence, need, repair)
    @property
    def blocked(self): return any(r['status'] in ('FAIL', 'UNKNOWN') for r in self.rows)
    def bad(self): return sorted({r['id'] for r in self.rows if r['status'] in ('FAIL', 'UNKNOWN')})
    def json(self): return dict(checker=VERSION, scene=self.sc.world['name'], data=self.sc.digest(), mechanical='BLOCKED' if self.blocked else 'PASS', visual='NOT REVIEWED', counts={s: sum(r['status'] == s for r in self.rows) for s in ('PASS', 'WARN', 'FAIL', 'UNKNOWN')}, checks=self.rows)

def ang(a, b): return abs((a - b + 180) % 360 - 180)
def flat(v): return math.degrees(math.atan2(v[0], v[2]))
def times(a, b, n=SUB): return np.arange(a, b, 1 / n)

def solids(sc, t, pad_low=.25, pad_high=1.7):
    """Footprints of solid parts between shin and head height."""
    out = []
    for o in sc.world['objects']:
        if o.get('solid') is None: out.append((o['id'], None)); continue
        if not o['solid']: continue
        for p in o['parts']:
            C = np.array(sc.part_corners(o, p, t))
            if C[:, 1].max() < pad_low or C[:, 1].min() > pad_high: continue
            out.append((o['id'], C[:4][:, [0, 2]]))
    return out

def gap(poly, p):
    """Distance from a point to a convex footprint, 0 inside."""
    if inside([tuple(q) for q in poly], *p): return 0.0
    d = 9e9
    for a, b in zip(poly, np.roll(poly, -1, 0)):
        e = b - a; u = max(0, min(1, np.dot(p - a, e) / max(1e-9, np.dot(e, e)))); d = min(d, np.linalg.norm(p - a - e * u))
    return d


def sizes(sc, R):
    for i, a in sc.actors.items(): lo, hi = SIZES['person']['height']; R.test('SCALE', lo <= a.h <= hi, i, f'height {a.h} m', f'{lo} to {hi} m', 'Set a human height')
    for o in sc.world['objects']:
        need = SIZES.get(o['kind'])
        if not need: continue
        for k, (lo, hi) in need.items():
            m = o.get('measure', {}).get(k)
            if m is None: R.add('SCALE', 'UNKNOWN', f"{o['id']}.{k}", 'size not given', f'{lo} to {hi} m', 'Give the size')
            else: R.test('SCALE', lo <= m <= hi, f"{o['id']}.{k}", f'{m} m', f'{lo} to {hi} m', 'Correct the size')
        # stated sizes must match the shape that is drawn
        for part, k in (('door_a', 'door_height'), ('leaf', 'door_height')):
            q = next((p for p in o['parts'] if p.get('name') == part), None); m = o.get('measure', {}).get(k)
            if q and m: h = q['box'][4] - q['box'][1]; R.test('SCALE', abs(h - m) < .05, f"{o['id']}.{part}", f'drawn {h:.2f} m, stated {m} m', 'within 0.05 m', 'Make shape and size agree')

def paths(sc, R):
    dyn = {o['id'] for o in sc.world['objects'] if o['id'] in sc.blocking.get('motion', {})}
    for i, a in sc.actors.items():
        bad = None; hit = None; close = 9e9; jump = 0; T = times(max(0, a.on[0]), min(sc.end, a.on[1])); fixed = None
        for n, t in enumerate(T):
            p = a.pos(t)
            for dx, dz in ((0, 0), (a.d['radius'], 0), (-a.d['radius'], 0), (0, a.d['radius']), (0, -a.d['radius'])):
                if sc.floor(p[0] + dx, p[1] + dz) is None and bad is None:
                    where = next((b['id'] for b in sc.world.get('barred', []) if inside(b['poly'], p[0] + dx, p[1] + dz)), 'nowhere to stand'); bad = (t, where)
            if n: jump = max(jump, np.linalg.norm(p - q) * SUB)
            q = p
            if n % 4 == 0:
                if n % 48 == 0 or dyn: fixed = solids(sc, t)
                if a.sit(t) == 0:
                    for id, C in fixed:
                        if C is None: continue
                        d = gap(C, p) - a.d['radius']; close = min(close, d)
                        if d < 0 and hit is None: hit = (t, id)
        R.test('PATH', bad is None, i, 'stays on walkable ground' if bad is None else f'at {bad[0]:.2f}s is on {bad[1]}', 'whole body width on walkable ground', 'Move the path')
        R.test('SOLID', hit is None, i, f'closest {close:.2f} m' if hit is None else f'at {hit[0]:.2f}s passes through {hit[1]}', 'no overlap', 'Route round it')
        T = np.arange(max(a.t0, a.on[0]) + 1 / 24, min(sc.end, a.on[1]), 1 / 24); B = [a.body(t) for t in T]; snap = (0, 0, '')          # a hand that leaps in one frame while still on either side of it
        for n in ('handL', 'handR'):
            q = np.linalg.norm(np.diff([b[n] - b['hip'] for b in B], axis=0), axis=1)
            for m in range(1, len(q) - 1):
                if q[m] > .12 and q[m] > 3 * max(q[m - 1], q[m + 1]) and q[m] > snap[0]: snap = (q[m], T[m + 1], n)
        R.test('ARM_SNAP', snap[0] == 0, i, 'hands move smoothly' if snap[0] == 0 else f'{snap[2]} leaps {snap[0] * 100:.0f} cm in one frame at {snap[1]:.2f}s', 'no single-frame leap', 'Blend the change over several frames')
        R.test('JUMP', jump < 9, i, f'fastest {jump:.1f} m/s', 'under 9 m/s', 'Remove the teleport or declare a time jump')
    for id, m in sc.blocking.get('motion', {}).items():
        for a, b in zip(m['speed'], m['speed'][1:]):
            acc = abs(b[1] - a[1]) / (b[0] - a[0]); R.test('FORCE', acc <= 1.5, f'{id} {a[0]}-{b[0]}s', f'{acc:.2f} m/s2', 'at most 1.5', 'Accelerate more slowly')
        o = sc.obj[id]; fr = o.get('front')
        if fr is None: R.add('TRAVEL', 'UNKNOWN', id, 'front not given', '', 'Say which end is the front'); continue
        r, u, f = axes(o['yaw']); w = r * fr[0] + u * fr[1] + f * fr[2]; R.test('TRAVEL', ang(flat(w), flat(V(*m['dir']))) < 5, id, f"front {flat(w):.0f} deg, travels {flat(V(*m['dir'])):.0f} deg", 'within 5 deg', 'Turn it round or reverse it')

def bodies(sc, R):
    """Feet, legs and arms, sampled every frame."""
    for i, a in sc.actors.items():
        T = times(max(0, a.on[0]), min(sc.end, a.on[1]), 24); worst = dict(foot=(0, 0), hand=(0, 0)); drag = (0, 0); low = (0, 0); ball = {}; slide = 0; under = 0; back = (0, 0); prev = {}; air = 0; off = 0
        for t in T:
            J = a.body(t)
            for k, d in J['short'].items():
                q = 'foot' if k.startswith('foot') else 'hand'
                if d > worst[q][0]: worst[q] = (d, t)
            for s in 'LR':
                P, _, on = a.foot(t, s)
                if on and prev.get(s) is not None: slide = max(slide, np.linalg.norm(P - prev[s]))
                prev[s] = P if on else None; fl = sc.floor(P[0], P[2]); B = J['ball' + s]; g = sc.floor(B[0], B[2]) or 0      # the foot as drawn, not as planned
                if B[1] - g < low[0]: low = (B[1] - g, t)
                if on and B[1] - g < .012:
                    if s in ball and np.linalg.norm((B - ball[s])[[0, 2]]) > drag[0]: drag = (np.linalg.norm((B - ball[s])[[0, 2]]), t)
                    ball[s] = B
                else: ball.pop(s, None)
                if on and fl is None: off += 1
                elif on: under = max(under, abs(P[1] - fl))
            v = a.speed(t); k = a.kind(t)
            if not J['plantedL'] and not J['plantedR']: air += k != 'run'
            if v > .8:
                d = ang(a.yaw(t), a.heading(t))
                if d > back[0]: back = (d, t)
        R.test('REACH_LEG', worst['foot'][0] < .02, i, f"longest miss {worst['foot'][0] * 100:.1f} cm at {worst['foot'][1]:.2f}s", 'under 2 cm', 'Shorten the step')
        R.test('REACH_ARM', worst['hand'][0] < .02, i, f"longest miss {worst['hand'][0] * 100:.1f} cm at {worst['hand'][1]:.2f}s", 'under 2 cm', 'Bring the contact closer')
        R.test('FOOT_SLIDE', slide < .002, i, f'{slide * 1000:.1f} mm between frames', 'under 2 mm while planted', 'Plant the foot')
        R.test('FOOT_DRAG', drag[0] < .006, i, f'drawn foot moves {drag[0] * 1000:.1f} mm between frames at {drag[1]:.2f}s', 'under 6 mm while down', 'Match the pose to the footprint')
        R.test('FOOT_SINK', low[0] > -.012, i, f'drawn foot {-low[0] * 1000:.0f} mm under the ground at {low[1]:.2f}s', 'at most 12 mm', 'Lift the foot')
        R.test('FOOT_FLOOR', under < .01 and off == 0, i, f'{under * 100:.1f} cm off the ground, {off} frames off the walkable area', 'on the ground', 'Fix floor height')
        R.test('FACING', back[0] < 60, i, f'body and travel differ by {back[0]:.0f} deg at {back[1]:.2f}s', 'under 60 deg while moving', 'Turn the body before moving')
        R.test('FLOATING', air == 0, i, f'{air} frames with no foot down outside a run', 'none', 'Keep a foot down')
        for t0, t1, k, *_ in a.d.get('gait', []):
            v = max(a.speed(t) for t in times(t0, t1, 24)); lo, hi = PACE[k]; R.test('PACE', lo <= v <= hi, f'{i} {k}', f'top speed {v:.1f} m/s', f'{lo} to {hi} m/s', 'Change the timing or the gait')
        s = a.d.get('sit')
        if s:
            te = s['keys'][-1][0]; seat, n = sc.anchor(s['on'], te); feet = [a.foot(te, q)[0] for q in 'LR']; drop = seat[1] - (a.floor(te) or 0)
            R.test('SEAT', .2 * a.h < drop < .31 * a.h, i, f'seat {drop:.2f} m high for a {a.h} m person', '0.20 to 0.31 of height', 'Correct the seat')
            R.test('SEAT', ang(a.yaw(te), flat(n)) < 25, i, f'sits facing {a.yaw(te) % 360:.0f} deg, seat faces {flat(n) % 360:.0f} deg', 'within 25 deg', 'Turn the seat or the person')
            J = a.body(te + .2); lean = max(math.degrees(math.acos(max(-1, min(1, float(norm(J['knee' + s] - J['ank' + s])[1]))))) for s in 'LR'); R.test('SEAT', lean < 18, i, f'shins {lean:.0f} deg from upright when seated', 'under 18 deg', 'Stop closer to the seat')
            f = np.linalg.norm((seat - a.base(te))[[0, 2]]); R.test('SEAT', f < .75, i, f'stands {f:.2f} m from the seat before sitting', 'under 0.75 m', 'Walk closer first')
        g = a.d.get('gaze')
        if g is None: R.add('GAZE', 'UNKNOWN', i, 'no eyeline given', '', 'Say what the person looks at')
        else:
            for (t, to), nx in zip(g, g[1:] + [[min(sc.end, a.on[1]), None]]):
                tm = min((t + nx[0]) / 2, nx[0]); P = sc.actors[to].body(tm)['head'] if to in sc.actors else sc.anchor(to, tm)[0]; d = ang(flat(P - a.body(tm)['head']), a.yaw(tm)); R.test('GAZE', d < 100, f'{i} {t}s', f'{to} is {d:.0f} deg from straight ahead', 'under 100 deg', 'Turn the person or change the eyeline')

def doors(sc, R):
    """A door people are meant to use must open onto ground they can stand on."""
    for o in sc.world['objects']:
        if o['kind'] not in ('train', 'door'): continue
        k = 'door' if 'door' in o.get('anchors', {}) else 'handle' if 'handle' in o.get('anchors', {}) else None
        if not k: R.add('ACCESS', 'UNKNOWN', o['id'], 'no door position given', '', 'Add the door'); continue
        P, n = sc.anchor(f"{o['id']}.{k}", 0); q = P + norm(n * V(1, 0, 1)) * .6; ok = sc.floor(q[0], q[2]) is not None
        bar = next((b['id'] for b in sc.world.get('barred', []) if inside(b['poly'], q[0], q[2])), 'no floor'); R.test('ACCESS', ok, o['id'], 'door opens onto walkable ground' if ok else f'door opens onto {bar}', 'standing room 0.6 m in front', 'Put the door on the side people can reach')

def openings(sc, R):
    """A door position must lie inside the door that is drawn, and a train must stand on its rails."""
    for o in sc.world['objects']:
        for n, q in o.get('anchors', {}).items():
            if n not in ('door', 'exit', 'entrance'): continue
            B = [p['box'] for p in o['parts'] if p.get('name') == q.get('opening')]
            if not q.get('opening') or not B: R.add('OPENING', 'UNKNOWN', f"{o['id']}.{n}", 'does not say which drawn door it belongs to', '', 'Name the opening'); continue
            m = min(max(max(b[i] - q['at'][i], q['at'][i] - b[i + 3], 0) for i in range(3)) for b in B); R.test('OPENING', m < .10, f"{o['id']}.{n}", f'{m:.2f} m outside the drawn door', 'inside it, within 0.10 m', 'Move the position to the door')
        if o['kind'] != 'train': continue
        T = [x for x in sc.world['objects'] if x['kind'] == 'track']; W = [p['box'] for p in o['parts'] if p.get('name') == 'wheel']
        if not T or not W: R.add('RAILS', 'UNKNOWN', o['id'], 'no rails or no wheels given', '', 'Add them'); continue
        k = T[0]; d = abs((o['yaw'] - k['yaw'] + 90) % 180 - 90); R.test('RAILS', d < 1, o['id'], f'{d:.0f} deg between train and rails', 'under 1 deg', 'Line the train up with the rails'); rails = [V(*c).copy() for p in k['parts'] if str(p.get('name')).startswith('rail') for c in [((p['box'][0] + p['box'][3]) / 2, p['box'][4], 0)]]; r, u, f = axes(k['yaw']); worst = 0
        for b in W:
            c = place(o['at'], o['yaw'], ((b[0] + b[3]) / 2, b[1], (b[2] + b[5]) / 2)) - V(*k['at']); c = (np.dot(c, r), c[1]); worst = max(worst, min(max(abs(c[0] - q[0]), abs(c[1] - q[1])) for q in rails))
        R.test('RAILS', worst < .02, o['id'], f'a wheel is {worst * 100:.0f} cm off its rail', 'within 2 cm', 'Seat the wheels on the rails')

def props(sc, R):
    for id, p in sc.blocking.get('props', {}).items():
        t0 = p['keys'][0]['t']; C = [c for c in sc.blocking['contacts'] if c['to'].startswith(id + '.')]; loose = [t for t in times(t0, sc.end, 24) if not any(c['t'][0] <= t <= c['t'][1] for c in C)]
        R.test('PROP_HELD', not loose, id, 'always in a hand' if not loose else f'{len(loose)} frames in nobody\'s hand, first {loose[0]:.2f}s', 'at least one hand', 'Keep the giver\'s grip until the taker has it')
        far = 0; prev = None
        for t in times(t0, sc.end, 24):
            P = sc.prop(id, t)[0]; far = max(far, np.linalg.norm(P - prev) * 24 if prev is not None and not any(abs(t - j['t']) < .06 for j in sc.blocking['jumps']) else 0); prev = P
        R.test('PROP_JUMP', far < 4, id, f'fastest {far:.1f} m/s', 'under 4 m/s', 'Smooth the hand-over')
        hold = {}
        for c in C: hold.setdefault(c['actor'], []).append(c['t'])
        if len(hold) > 1 and not any(h['prop'] == id for h in sc.blocking['handoffs']): R.add('PROP_OWNER', 'FAIL', id, 'changes hands with no hand-over listed', '', 'List the hand-over')
        poke = None
        for t in times(t0, sc.end, 12):                              # the shaft must not pass through anybody
            P, d = sc.prop(id, t); Q = [P + d * p['length'] * u for u in np.linspace(.2, 1, 9)]
            for i, a in sc.actors.items():
                if not a.on[0] <= t <= a.on[1]: continue
                J = a.body(t); S = [(J['hip'], J['neck'], .062 * a.h), (J['neck'], J['head'], .045 * a.h)] + [(J['hip' + s], J['knee' + s], .036 * a.h) for s in 'LR'] + [(J['knee' + s], J['ank' + s], .026 * a.h) for s in 'LR']
                for A, B, rad in S:
                    for q in Q:
                        e = B - A; m = np.linalg.norm(q - A - e * max(0, min(1, np.dot(q - A, e) / np.dot(e, e)))) - rad
                        if m < 0 and (poke is None or m < poke[0]): poke = (m, t, i)
        R.test('PROP_CLEAR', poke is None, id, 'touches nobody' if poke is None else f'passes {-poke[0] * 100:.0f} cm into {poke[2]} at {poke[1]:.2f}s', 'no overlap with a body', 'Hold it clear')
    for h in sc.blocking.get('handoffs', []):
        G = [c['t'] for c in sc.blocking['contacts'] if c['actor'] == h['giver'] and c['to'].startswith(h['prop'])]; K = [c['t'] for c in sc.blocking['contacts'] if c['actor'] == h['taker'] and c['to'].startswith(h['prop'])]
        if not G or not K: R.add('PROP_OWNER', 'FAIL', h['prop'], f"{h['giver'] if not G else h['taker']} never holds it", '', 'Add the grip'); continue
        o = G[0][1] - K[0][0]; R.test('PROP_OWNER', o >= h['overlap'], h['prop'], f'both hold it for {o:.2f}s', f"at least {h['overlap']}s", 'Release after the other hand has closed')
    for s in sc.blocking.get('states', {}):
        op = [o for o in sc.blocking.get('operates', []) if o['state'] == s]
        for o in op:
            K = sc.blocking['states'][s]; a = next(x[0] for x, y in zip(K, K[1:]) if x[1] != y[1]); b = max(y[0] for x, y in zip(K, K[1:]) if x[1] != y[1]); c = next((c for c in sc.blocking['contacts'] if c['id'] == o['contact'] and c['actor'] == o['actor']), None)
            R.test('PROP_USE', bool(c) and c['t'][0] <= a - .1 and c['t'][1] >= b, s, f"changes {a} to {b}s, " + (f"{o['actor']} holds it {c['t'][0]} to {c['t'][1]}s" if c else 'nobody is holding it'), 'held before and throughout', 'Grip first, then operate')
    for p in sc.blocking.get('props', {}).values():
        if p.get('open') and not any(o['state'] == p['open'] for o in sc.blocking.get('operates', [])): R.add('PROP_USE', 'UNKNOWN', p['open'], 'nobody named as opening it', '', 'Name who opens it')

def story(sc, R):
    ops = {'<': lambda a, b: a < b, '>': lambda a, b: a > b}
    def pt(n, t): return V(*n) if isinstance(n, list) else sc.actors[n].base(t) + V(0, 1, 0) if n in sc.actors else sc.anchor(n, t)[0] if '.' in n else sc.at(n, t)
    def way(n, t): 
        if n in sc.actors: return sc.actors[n].yaw(t)
        m = sc.blocking.get('motion', {}).get(n)
        if m: return flat(V(*m['dir']))
        o = sc.obj[n]; r, u, f = axes(o['yaw']); q = o['front']; return flat(r * q[0] + f * q[2])
    if not sc.blocking.get('story'): R.add('STORY', 'UNKNOWN', 'story', 'no story facts given', '', 'State what must be true')
    for s in sc.blocking.get('story', []):
        t, k = s['at'], s['fact']
        if k == 'distance': v = np.linalg.norm((pt(s['a'], t) - pt(s['b'], t))[[0, 2]]); ok = ops[s['op']](v, s['value']); e = f'{v:.1f} m'
        elif k == 'z_gap': v = pt(s['b'], t)[2] - pt(s['a'], t)[2]; ok = ops[s['op']](v, s['value']); e = f'{v:.2f} m short'
        elif k == 'speed': v = sc.actors[s['a']].speed(t); ok = ops[s['op']](v, s['value']); e = f'{v:.2f} m/s'
        elif k == 'state': v = sc.value(s['a'], t); ok = ops[s['op']](v, s['value']); e = f'{v:.2f}'
        elif k == 'same_way': v = ang(way(s['a'], t), way(s['b'], t)); ok = v <= s['value']; e = f'{v:.0f} deg apart'
        elif k == 'faces':
            P = pt(s['a'], t); b = s['b']
            if b.split('.')[0] in sc.obj and sc.obj[b.split('.')[0]]['kind'] == 'track': Q = pt(b, t); n = V(Q[0] - P[0], 0, 0)       # nearest point of a line running north
            else: n = pt(b, t) - P
            v = ang(way(s['a'], t), flat(n)); ok = v < s['value']; e = f'{v:.0f} deg off'
        elif k == 'covered':
            p = sc.blocking['props'][s['b']]; P, d = sc.prop(s['b'], t); top = P + d * p['length']; H = sc.actors[s['a']].body(t)['head']; v = np.linalg.norm((H - top)[[0, 2]]); rad = p['radius'] * sc.value(p['open'], t); ok = v < rad and top[1] > H[1] + .15; e = f'head {v:.2f} m from the centre, cover reaches {rad:.2f} m, {top[1] - H[1]:.2f} m above'
        else: R.add('STORY', 'UNKNOWN', s['id'], f'no rule for {k}'); continue
        R.test('STORY', bool(ok), f"{s['id']} at {t}s", f"{s['say']}: {e}", f"{s.get('op', '<=')} {s.get('value', '')}", 'Change the blocking until this is true')

def cameras(sc, R):
    S = sc.shots['shots']; t = 0
    for s in S:
        R.test('TIMELINE', abs(s['t'][0] - t) < 1e-6 and s['t'][1] > s['t'][0] and all(abs(x * 24 - round(x * 24)) < 1e-6 for x in s['t']), s['id'], f"{s['t'][0]} to {s['t'][1]}s", 'no gap or overlap, on whole frames', 'Join the shots'); t = s['t'][1]
    R.test('TIMELINE', abs(t - sc.end) < 1e-6, 'end', f'{t}s of {sc.end}s', 'shots fill the film', 'Fill the time')
    dots = {}
    for s in S:
        a, b = s['t']; T = [a, (a + b) / 2, b - 1 / 24]; where = f"shot {s['id']}"
        for t in np.linspace(a, b - 1 / 24, 9):
            eye, look, fov = sc.camera(s, t); fl = sc.floor(eye[0], eye[2]); inb = next((id for id, C in solids(sc, t, eye[1] - .05, eye[1] + .05) if C is not None and gap(C, eye[[0, 2]]) < .12), None); ok = (fl is not None and eye[1] > fl + .1) or bool(s.get('virtual'))
            if not ok or inb: break
        R.test('CAM_PLACE', ok and not inb, where, f'camera at {np.round(eye, 2).tolist()}' + (f' is inside {inb}' if inb else '' if ok else ' is not where a camera could stand') + (f" ({s['virtual']})" if s.get('virtual') else ''), 'on walkable ground, clear of solids', 'Move the camera or explain a cutaway')
        R.test('CAM_LENS', 15 <= fov <= 75, where, f'{fov:.0f} deg', '15 to 75 deg', 'Change the lens')
        if not s.get('subjects'): R.add('FRAMING', 'UNKNOWN', where, 'no subject given', '', 'Say what must be seen')
        for q in s.get('subjects', []):
            name = q['id'] + ('.' + q['part'] if q.get('part') else ''); worst = (9, 9, 0)
            for t in T:
                eye, look, fov = sc.camera(s, t); w, h = 320, 180; full = proxy.owned(proxy.render(sc, t, w * 3, h * 3, eye=eye, look=look, fov=2 * math.degrees(math.atan(3 * math.tan(math.radians(fov / 2)))), only={q['id']}), name); mid = full[h:2 * h, w:2 * w]; seen = proxy.owned(proxy.render(sc, t, w, h, s), name)
                fr, vis = mid.sum() / max(1, full.sum()), seen.sum() / max(1, mid.sum())
                if full.sum() == 0: fr = vis = 0
                if min(fr / q['in_frame'], vis / max(.01, q['visible'])) < min(worst[0] / q['in_frame'], worst[1] / max(.01, q['visible'])): worst = (fr, vis, t)
            fr, vis, t = worst; big = s.get('size') == 'wide' or fr * 1 >= q['in_frame'] - .005
            R.test('FRAMING', fr >= q['in_frame'] - .005, f'{where} {name}', f'{fr:.0%} in frame at {t:.2f}s', f"at least {q['in_frame']:.0%}", 'Reframe'); R.test('HIDDEN', vis >= q['visible'], f'{where} {name}', f'{vis:.0%} unobstructed at {t:.2f}s', f"at least {q['visible']:.0%}", 'Move the camera or the obstruction')
            if q.get('min_size'):
                t = T[1]; m = proxy.owned(proxy.render(sc, t, 640, 360, s), name).sum() ** .5 / 360; R.test('READABLE', m >= q['min_size'], f'{where} {name}', f'about {m:.0%} of the frame height at {t:.2f}s', f"at least {q['min_size']:.0%}", 'Move closer')
        if s.get('subjects'):
            G = [[proxy.owned(proxy.render(sc, t, 320, 180, s), q['id'] + ('.' + q['part'] if q.get('part') else '')) for q in s['subjects']] for t in np.linspace(a, b - 1 / 24, 5)]
            m = max(np.logical_xor(x, y).sum() / max(1, x.sum()) for A, B in zip(G, G[1:]) for x, y in zip(A, B)); R.test('ALIVE', m > .05 or bool(s.get('hold')), where, f'subject changes by {m:.0%} between samples', 'over 5%, or a stated hold', 'Give the subject something to do')
        if s.get('sky') == 'sun':
            t = T[2]; eye, look, fov = sc.camera(s, t); u = sc.world['sun']; az, el = math.radians(u['azimuth']), math.radians(-3 + sc.value('sun', t) * u['height']); c = proxy.View(eye, look, fov, 960, 540).pt(eye + V(math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el)) * 1000)
            R.test('SKY', c is not None and 40 < c[0] < 920 and 40 < c[1] < 500, where, f'sun at {c[0] / 960:.0%} across and {c[1] / 540:.0%} down' if c else 'sun is behind the camera', 'inside the frame at the end', 'Tilt or turn the camera')
        for p, q in s.get('level', []):
            t = T[1]; eye, look, fov = sc.camera(s, t); v = proxy.View(eye, look, fov, 960, 540); A, B = v.pt(sc.anchor(p, t)[0]), v.pt(sc.anchor(q, t)[0]); d = abs(math.degrees(math.atan2(A[1] - B[1], A[0] - B[0]))) if A and B else 90; d = min(d, 180 - d); R.test('LEVEL', d < 2, where, f'line between {p} and {q} is tilted {d:.1f} deg', 'under 2 deg', 'Square the camera to the rails')
    prev = None                                                      # side of the action line, and screen direction across cuts
    for s in S:
        ax = s.get('axis'); t = (s['t'][0] + s['t'][1]) / 2; where = f"shot {s['id']}"
        if not ax: R.add('AXIS', 'UNKNOWN', where, 'no action line given', '', 'Name the action line'); prev = None; continue
        P = lambda n: sc.actors[n].base(t) if n in sc.actors else sc.anchor(n, t)[0]
        if ax['kind'] == 'heading': a = P(ax['of']); d = axes(sc.actors[ax['of']].yaw(t))[2]
        else: a = P(ax['a']); d = P(ax['b']) - a; a = a + d / 2
        eye, look, fov = sc.camera(s, t); e = (eye - a) * V(1, 0, 1); d = norm(d * V(1, 0, 1)); side = float(np.cross(d, norm(e))[1]); sd = 0 if abs(side) < .16 else (1 if side > 0 else -1); right = norm(np.cross(V(0, 1, 0), look - eye)); scr = float(np.dot(right, d))
        txt = f"camera {'on' if sd == 0 else 'right of' if sd > 0 else 'left of'} the line '{ax['name']}', action goes screen {'right' if scr > .2 else 'left' if scr < -.2 else 'into depth'}"
        if prev and prev[0] == ax['name'] and sd and prev[1] and sd != prev[1]: (R.add('AXIS', 'PASS', where, txt + f"; crossed on purpose: {s['reestablish']}", 'same side unless re-established') if s.get('reestablish') else R.test('AXIS', False, where, txt + '; previous shot was on the other side', 'same side unless re-established', 'Stay on one side or re-establish'))
        elif prev and prev[0] != ax['name'] and not s.get('reestablish'): R.add('AXIS', 'WARN', where, txt + '; new action line with no re-establishing note', '', 'Explain the new line')
        else: R.add('AXIS', 'PASS', where, txt, 'same side unless re-established')
        prev = (ax['name'], sd or (prev[1] if prev and prev[0] == ax['name'] else 0))
    for a, b in zip(S, S[1:]):                                       # two shots of the same thing need to differ enough to read as a cut
        (e0, l0, f0), (e1, l1, f1) = sc.camera(a, a['t'][1] - 1 / 24), sc.camera(b, b['t'][0]); same = {q['id'] for q in a['subjects']} & {q['id'] for q in b['subjects']}
        if same:
            i = sorted(same)[0]; P = sc.actors[i].base(b['t'][0]) + V(0, 1, 0) if i in sc.actors else sc.at(i, b['t'][0]); turn = ang(flat(e0 - P), flat(e1 - P)); size = max(f0 * np.linalg.norm(e0 - P), f1 * np.linalg.norm(e1 - P)) / min(f0 * np.linalg.norm(e0 - P), f1 * np.linalg.norm(e1 - P))
            R.add('CUT', 'PASS' if turn >= 25 or size >= 1.35 else 'WARN', f"{a['id']} to {b['id']}", f'view turns {turn:.0f} deg, size changes {size:.1f} times', '25 deg or 1.35 times', 'Change angle or size more')

def continuity(sc, R):
    """Everything persists because it is one timeline. What is left to check: declared jumps, and entrances."""
    cuts = {round(s['t'][0], 3) for s in sc.shots['shots']}
    for j in sc.blocking.get('jumps', []): R.test('TIME_JUMP', round(j['t'], 3) in cuts and bool(j.get('why')), f"{j['t']}s", j.get('why', 'no reason given'), 'on a cut, with a reason', 'Move it to a cut')
    for j in sc.blocking.get('jumps', []):
        c = j.get('cue')
        if not c: R.add('TIME_SEEN', 'UNKNOWN', f"{j['t']}s", 'nothing in the picture is named as showing the jump', '', 'Name what the audience sees change'); continue
        S = sc.shots['shots']; n = next((i for i, s in enumerate(S) if s['t'][0] == j['t']), 0); see = []
        for s, t in ((S[n - 1], S[n - 1]['t'][1] - 1 / 24), (S[n], S[n]['t'][0] + .1)): see.append(proxy.owned(proxy.render(sc, t, 640, 360, s), c['thing']).sum() ** .5 / 360)
        d = abs(sc.value(c['state'], j['t'] + .1) - sc.value(c['state'], j['t'] - .1)); R.test('TIME_SEEN', min(see) >= .08 and d >= c['change'], f"{j['t']}s", f"{c['thing']} is {see[0]:.0%} then {see[1]:.0%} of the frame height and changes by {d:.1f}", f"at least 8% either side of the cut, change {c['change']}", 'Show the cue in both shots')
    for i, a in sc.actors.items():
        if a.on[0] > 0:
            t = a.on[0]; s = sc.shot(t)
            if any(j['t'] == t for j in sc.blocking.get('jumps', [])) and round(t, 3) in cuts: R.add('ENTRANCE', 'PASS', i, f'already there after the time jump at {t}s', 'not seen popping in'); continue
            v = proxy.owned(proxy.render(sc, t + .001, 320, 180, s), i).sum(); R.test('ENTRANCE', v == 0, i, f"appears at {t}s, {v} pixels visible in shot {s['id']}", 'not seen popping in', 'Start the entrance out of frame')
    env = sc.blocking.get('states', {})
    for k in ('sky', 'sun', 'light', 'lamps'):
        for a, b in zip(env.get(k, []), env.get(k, [])[1:]):
            if b[0] - a[0] < .5 and abs(b[1] - a[1]) > .05: R.test('LIGHT', any(a[0] - .1 <= j['t'] <= b[0] + .1 for j in sc.blocking.get('jumps', [])), f'{k} {a[0]}s', f'{a[1]} to {b[1]} at once', 'only at a declared time jump', 'Declare the jump')

def run(sc):
    R = Report(sc)
    for f in (sizes, paths, bodies, doors, openings, props, story, cameras, continuity):
        try: f(sc, R)
        except (KeyError, StopIteration, TypeError, IndexError) as e: R.add(f.__name__.upper(), 'UNKNOWN', f.__name__, f'needed data is missing: {type(e).__name__} {e}', '', 'Complete the data')
    return R

if __name__ == '__main__':
    import sys
    R = run(Scene.load(sys.argv[1])); print({k: v for k, v in R.json().items() if k != 'checks'})
    for r in R.rows:
        if r['status'] != 'PASS' or '-v' in sys.argv: print(r['status'], r['id'], '|', r['where'], '|', r['evidence'], '|', r['tolerance'])

"""The planning sheets that sit between the overhead plan and the rough sequence. All of them read the same three files."""
import textwrap
import cv2, numpy as np
import proxy
from space import V, axes

F = cv2.FONT_HERSHEY_SIMPLEX; INK = (45, 40, 35); RED = (40, 40, 200); SOFT = (120, 120, 120)
def text(im, s, p, c=INK, k=.5, w=1): cv2.putText(im, s, (int(p[0]), int(p[1])), F, k, c, w, cv2.LINE_AA)
def wrap(im, s, x, y, wide, c=INK, k=.45, step=19):
    for l in textwrap.wrap(s, wide): text(im, l, (x, y), c, k); y += step
    return y

def beats(sc, out):
    """What the audience must understand from each shot, written before anything is drawn."""
    S = sc.shots['shots']
    if not all(s.get('tells') for s in S): return
    L = [f"# {sc.world['name']}: beat sheet", '', 'Each shot has one job. If a person watching without sound cannot tell this, the shot has failed.', '', '| Shot | Time | What happens | What the audience must understand | Framing |', '|---|---|---|---|---|']
    (out / '00-beat-sheet.md').write_text('\n'.join(L + [f"| {s['id']} | {s['t'][0]:g} to {s['t'][1]:g} s | {s['beat']} | {s['tells']} | {s['size']} |" for s in S]) + '\n')

def timeline(sc, out):
    """Everything that happens, on one clock."""
    b = sc.blocking; rows = []
    for i, a in sc.actors.items():
        g = [(x, y, k) for x, y, k, *_ in a.d.get('gait', [])]
        if a.d.get('sit'): k = a.d['sit']['keys']; g += [(k[0][0], k[-1][0], 'sits down'), (k[-1][0], sc.end, 'seated')]
        rows.append((f'{i}: body', g, 'bar')); z = a.d.get('gaze', []); rows.append((f'{i}: looks at', [(t, n[0], w.split('.')[0]) for (t, w), n in zip(z, z[1:] + [[min(sc.end, a.on[1])]])], 'bar'))
        c = [(x['t'][0], x['t'][1], f"{'left' if x['hand'] == 'L' else 'right'} hand on {x['to'].split('.')[0]}") for x in b.get('contacts', []) if x['actor'] == i]
        if c: rows.append((f'{i}: holds', c, 'bar'))
    for id, m in b.get('motion', {}).items(): rows.append((f'{id}: speed', m['speed'], 'curve'))
    for k, v in b.get('states', {}).items(): rows.append((k.replace('_', ' '), v, 'curve'))
    H = 46; X0 = 210; k = 1560 / sc.end; W = X0 + 1600; im = np.full((150 + H * len(rows), W, 3), 255, np.uint8); x = lambda t: int(X0 + t * k); bot = im.shape[0] - 30
    text(im, sc.world['name'].upper() + ': TIMELINE', (20, 32), INK, .8, 2)
    for n, s in enumerate(sc.shots['shots']):
        if n % 2: im[56:bot, x(s['t'][0]):x(s['t'][1])] = 243
        text(im, s['id'], (x(s['t'][0]) + 6, 74), RED, .6, 2); cv2.line(im, (x(s['t'][0]), 56), (x(s['t'][0]), bot), (190, 190, 230), 1)
    for t in range(int(sc.end) + 1): cv2.line(im, (x(t), 86), (x(t), 94 if t % 5 else 100), INK, 1); (t % 5 == 0) and text(im, f'{t}s', (x(t) + 3, 104), SOFT, .4)
    for n, (name, D, kind) in enumerate(rows):
        y = 118 + n * H; text(im, name, (20, y + 25), INK, .48); cv2.line(im, (X0, y + H - 4), (W - 40, y + H - 4), (225, 225, 225), 1)
        if kind == 'bar':
            for m, (p, q, s) in enumerate(D):
                cv2.rectangle(im, (x(p), y + 6), (max(x(p) + 2, x(q) - 2), y + 34), ((214, 214, 214), (190, 190, 190))[m % 2], -1); n_ = int((x(q) - x(p) - 6) / 8); text(im, s if len(s) <= n_ else s[:max(0, n_)], (x(p) + 4, y + 25), INK, .42)
        else:
            v = [d[1] for d in D]; lo, hi = min(v), max(v); f = lambda t: int(y + 36 - 30 * ((sc.speed(name.split(':')[0], t) if ': speed' in name else sc.value(name.replace(' ', '_'), t)) - lo) / max(1e-9, hi - lo))
            cv2.polylines(im, [np.array([(x(t), f(t)) for t in np.arange(0, sc.end + .01, .05)])], False, INK, 2, cv2.LINE_AA)
    for j in b.get('jumps', []): cv2.line(im, (x(j['t']), 50), (x(j['t']), bot), RED, 2); text(im, 'time jump', (x(j['t']) + 5, 50), RED, .45)
    cv2.imwrite(str(out / '06-timeline.png'), im)

def acting(sc, out):
    """Big key poses, one per feeling, everybody alone on white and at one scale per row."""
    A = sc.blocking.get('acting')
    if not A: return
    w, h = 300, 380; n = max(map(len, A.values())); im = np.full((60 + (h + 96) * len(A), 20 + (w + 10) * n, 3), 255, np.uint8); text(im, sc.world['name'].upper() + ': ACTING PLAN', (20, 36), INK, .8, 2); text(im, 'Grey stand-ins: pose and eyeline only. The drawn characters replace them.', (520, 34), SOFT, .5)
    for r, (i, K) in enumerate(A.items()):
        for c, (t, feel, does) in enumerate(K):
            a = sc.actors[i]; J = a.body(t); m = V(J['hip'][0], a.h * .5 - .06 * a.h * a.sit(t), J['hip'][2]); d = axes(a.yaw(t) + 38)[2]; held = {p for p in sc.blocking.get('props', {}) if any(g['actor'] == i and g['to'].startswith(p) for g in sc.grips(t))}
            seat = {a.d['sit']['on'].split('.')[0]} if a.sit(t) > .5 else set(); v = proxy.render(sc, t, w, h, eye=m + d * 6 + V(0, .5, 0), look=m, fov=22, only={i} | held | seat); v.dim = 1; x, y = 20 + c * (w + 10), 60 + r * (h + 96); im[y:y + h, x:x + w] = v.image()
            text(im, f'{i} {t:g}s: {feel}', (x + 6, y + h + 22), RED, .52); wrap(im, does, x + 6, y + h + 44, 36)
    cv2.imwrite(str(out / '07-acting-plan.png'), im)

def hands(sc, out):
    """Close views around every grip and every hand-over."""
    C = sc.blocking.get('contacts', [])
    if not C: return
    M = {}
    for c in C:
        a, b = c['t']; who = f"{c['actor']} {'left' if c['hand'] == 'L' else 'right'} hand"
        if a > 0: M.setdefault(round(max(0, a - .2), 2), []).append((c, who + ' reaching')); M.setdefault(round(a, 2), []).append((c, who + ' closes'))
        if b < sc.end: M.setdefault(round(b, 2), []).append((c, who + ' about to let go')); M.setdefault(round(min(sc.end, b + .3), 2), []).append((c, who + ' is clear'))
    for o in sc.blocking.get('operates', []):
        K = sc.blocking['states'][o['state']]; c = next(c for c in C if c['id'] == o['contact']); t = next(x[0] for x, y in zip(K, K[1:]) if x[1] != y[1]); M.setdefault(round(t + .4, 2), []).append((c, f"{o['actor']} works it: {o['state'].replace('_', ' ')}"))
    J = [j['t'] for j in sc.blocking.get('jumps', [])]; T = [t for t in sorted(M) if not any(j - .5 < t < j for j in J)]; w, h, n = 380, 300, 4; R = -(-len(T) // n); im = np.full((60 + R * (h + 64), 20 + n * (w + 10), 3), 255, np.uint8); text(im, sc.world['name'].upper() + ': HANDS AND PROPS', (20, 36), INK, .8, 2)
    for i, t in enumerate(T):
        c = M[t][0][0]; P = sc.anchor(c['to'], t)[0]; a = sc.actors[c['actor']]; d = axes(a.yaw(t) + (-35 if c['hand'] == 'L' else 35))[2] if c['to'].split('.')[0] in sc.blocking.get('props', {}) else -axes(a.yaw(t) + 70)[2]
        v = proxy.render(sc, t, w, h, eye=P + d * 2 + V(0, .35, 0), look=P, fov=32); x, y = 20 + i % n * (w + 10), 60 + i // n * (h + 64); im[y:y + h, x:x + w] = v.image(); wrap(im, f'{t:g}s: ' + ', '.join(s for _, s in M[t]), x + 4, y + h + 20, 46)
    cv2.imwrite(str(out / '08-hands-and-props.png'), im)

def light(sc, out):
    """The same places at different times, so night, rain and morning are planned and not guessed."""
    S = sc.blocking.get('states', {}); K = [k for k in ('sky', 'light', 'lamps', 'rain', 'sun') if k in S]
    if not K: return
    w, h, n = 440, 248, 4; Q = sc.shots['shots']; R = -(-len(Q) // n); im = np.full((60 + R * (h + 44), 20 + n * (w + 10), 3), 255, np.uint8); text(im, sc.world['name'].upper() + ': LIGHT AND WEATHER', (20, 36), INK, .8, 2)
    for i, s in enumerate(Q):
        t = sum(s['t']) / 2; x, y = 20 + i % n * (w + 10), 60 + i // n * (h + 44); im[y:y + h, x:x + w] = proxy.render(sc, t, w, h, s).image(); text(im, f"{s['id']}  " + '  '.join(f'{k} {sc.value(k, t):.1f}' for k in K), (x + 4, y + h + 20), INK, .45)
    cv2.imwrite(str(out / '09-light-and-weather.png'), im)

def make(sc, out):
    for f in (beats, timeline, acting, hands, light): f(sc, out)

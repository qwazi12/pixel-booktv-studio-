"""One command per location:   python3 build.py scenes/last_train out/last_train
Runs the gate, then draws the overhead plan, side view, start/key/end of every shot and the rough sequence from the same data.
"""
import json, math, shutil, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2, numpy as np
import checks, proxy, plan_sheets
from space import Scene, V, axes

FONT = cv2.FONT_HERSHEY_SIMPLEX; INK = (45, 40, 35); BLUE = (150, 95, 20); RED = (40, 40, 200); GREEN = (70, 130, 40)
def text(im, s, p, c=INK, k=.5, w=1): cv2.putText(im, s, (int(p[0]), int(p[1])), FONT, k, c, w, cv2.LINE_AA)

def floor(sc, lo, hi, k, close=None):
    """One piece of the plan. North is up."""
    size = hi - lo; W, H = int(size[0] * k) + 60, int(size[1] * k) + 60; clip = np.full((H, W, 3), 255, np.uint8)
    q = lambda x, z: (int(30 + (x - lo[0]) * k), int(H - 30 - (z - lo[1]) * k))
    for g in sc.world['ground']: cv2.fillPoly(clip, [np.array([q(x, z) for x, z in g['poly']])], (g['tone'] + 15 if g['tone'] < 240 else 250,) * 3)
    for w in sc.world['walk']: cv2.polylines(clip, [np.array([q(x, z) for x, z in w['poly']])], True, GREEN, 2)
    for t, c in ((0, (120, 120, 120)),):
        for o in sc.world['objects']:
            for p in o['parts']:
                C = np.array([q(a[0], a[2]) for a in sc.part_corners(o, p, t)[:4]])
                if p.get('name') == 'rail_w' or p.get('name') == 'rail_e' or o.get('solid') or o['kind'] == 'door': cv2.fillPoly(clip, [C], (205, 205, 205) if o['kind'] in ('train', 'building') else c); cv2.polylines(clip, [C], True, (110, 110, 110), 1)
    done = set(); busy = lambda x, z: close is not None and close[0][0] < x < close[1][0] and close[0][1] < z < close[1][1]
    if close is not None: cv2.rectangle(clip, q(close[0][0], close[1][1]), q(close[1][0], close[0][1]), INK, 2); text(clip, 'see close view', (q(*close[0])[0] + 4, q(*close[0])[1] - 8), INK, .42)
    def tag(s, p, c):
        while any(abs(p[0] - a) < 120 and abs(p[1] - b) < 17 for a, b in done): p = (p[0], p[1] + 17)
        done.add(p); text(clip, s, p, c, .45)
    for i, a in sc.actors.items():
        T = np.arange(max(0, a.on[0]), min(sc.end, a.on[1]), .1); P = np.array([q(*a.pos(t)) for t in T]); cv2.polylines(clip, [P], False, BLUE if a.d.get('tone', 120) < 150 else RED, 3)
        for s in 'LR':
            for land, lift, F, y in a.steps[s]:
                if land > a.on[0] or land < -100: f = axes(y)[2] * .13; cv2.line(clip, q(*(F - f)[[0, 2]]), q(*(F + f)[[0, 2]]), INK, max(2, int(k * .07)))
        for t in ([a.on[0]] if a.on[0] > 0 else [0]) + [x[1] for x in a.d.get('gait', [])]:
            if busy(*a.pos(t)): continue
            p = q(*a.pos(t)); f = axes(a.yaw(t))[2]; cv2.circle(clip, p, 6, INK, -1); cv2.arrowedLine(clip, p, (int(p[0] + f[0] * 34), int(p[1] - f[2] * 34)), INK, 2, tipLength=.35); tag(f'{i} {t:g}s', (p[0] + 12, p[1] + 14), INK)
    for id, m in sc.blocking.get('motion', {}).items(): p = sc.at(id, 0); a = q(p[0], p[2] + 1); cv2.arrowedLine(clip, a, (a[0] + int(m['dir'][0] * 90), a[1] - int(m['dir'][2] * 90)), INK, 4, tipLength=.3); tag(id, (a[0] - 30, a[1] + 24), INK)
    for s in sc.shots['shots']:
        eye, look, fov = sc.camera(s, s['t'][0]); hf = math.atan(math.tan(math.radians(fov / 2)) * 16 / 9); d = math.atan2(look[0] - eye[0], look[2] - eye[2]); e = q(eye[0], eye[2])
        if busy(eye[0], eye[2]): continue
        for g in (-hf, hf): cv2.line(clip, e, (int(e[0] + math.sin(d + g) * 62), int(e[1] - math.cos(d + g) * 62)), RED, 1, cv2.LINE_AA)
        cv2.circle(clip, e, 5, RED, -1); tag(s['id'], (e[0] - 26, e[1] + 5), RED)
    return clip

def plan(sc, out):
    X = np.array([p for a in sc.actors.values() for p in a.P[240::60]] + [[*sc.camera(s, s['t'][0])[0][[0, 2]]] for s in sc.shots['shots']]); lo, hi = X.min(0) - 2.2, X.max(0) + 2.2; lo[0] = min(lo[0], hi[0] - 9)
    k = min(1500 / (hi - lo)[1], 900 / (hi - lo)[0]); c = next(iter(sc.actors.values())).pos(sc.end); d = V(4.6, 0, 4.6)[[0, 2]]; e = V(.4, 0, 1.1)[[0, 2]]; box = (c - d + e, c + d + e); A = floor(sc, lo, hi, k, box if hi[1] - lo[1] > 14 else None); B = floor(sc, *box, 100)
    W, H = A.shape[1] + B.shape[1] + 60, max(A.shape[0], B.shape[0] + 700); im = np.full((H, W, 3), 255, np.uint8); im[:A.shape[0], :A.shape[1]] = A; im[H - B.shape[0]:, W - B.shape[1]:] = B
    x = A.shape[1] + 50; text(im, 'Close view of the end of the action (1 metre = 100 dots)', (x + 40, H - B.shape[0] - 8), INK, .6)
    text(im, sc.world['name'].upper() + ': OVERHEAD PLAN', (x, 40), INK, .8, 2); text(im, 'North is up. One square plan, drawn to scale.', (x, 68)); cv2.line(im, (x, 100), (x + int(k * 2), 100), INK, 3); text(im, '2 metres', (x + int(k * 2) + 12, 105))
    y = 150
    for s in sc.shots['shots']: text(im, f"{s['id']}  {s['t'][0]:g} to {s['t'][1]:g}s", (x, y), RED, .55); text(im, s['beat'], (x + 150, y), INK, .5); y += 30
    for l, c in (('green: ground people can stand on', GREEN), ('red dot and lines: camera and its view', RED), ('short dark marks: every footprint', INK), ('grey: things in the way, at the start', (110, 110, 110))): y += 26; text(im, l, (x, y), c, .5)
    cv2.imwrite(str(out / '01-overhead-plan.png'), im)

def elevation(sc, out):
    """A true side view with no perspective: heights only."""
    t = next((s['t'][0] for s in sc.shots['shots'] if len(sc.shots['shots']) > 11 and s['id'] == '12'), sc.end * .75); a = next(iter(sc.actors.values())); c = a.base(t); look = V(c[0] + 1.2, 1.3, c[2]); far = 6000
    im = proxy.render(sc, t, 1500, 640, eye=look + V(0, 0, -far), look=look, fov=math.degrees(2 * math.atan(2.6 / far)), skip={'trees'}).image(); k = 640 / 5.2; y0 = 320 + (look[1] - 0) * k
    for m in range(0, 4): y = int(y0 - m * k); cv2.line(im, (0, y), (18, y), RED, 2); text(im, f'{m} m', (24, y + 5), RED)
    text(im, f"{sc.world['name']}: side view looking north at {t:g}s, no perspective", (110, 30), RED, .6); cv2.imwrite(str(out / '02-side-view.png'), im)

def one(a):
    f, t, w, h = a; sc = one.sc if getattr(one, 'f', None) == f else Scene.load(f); one.sc, one.f = sc, f; s = sc.shot(t); return proxy.render(sc, t, w, h).image()

def label(sc, im, t): s = sc.shot(t); h, w = im.shape[:2]; im = im.copy(); text(im, f"{s['id']}  {t:05.2f}s  {s['beat']}", (12, h - 14), RED, .5 * w / 640, 1); return im

def main(folder, out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True); sc = Scene.load(folder); R = checks.run(sc); rep = R.json(); (out / 'continuity_report.json').write_text(json.dumps(rep, indent=1))
    md = [f"# {rep['scene']}: layout and continuity report", '', f"Mechanical result: **{rep['mechanical']}** ({rep['counts']['PASS']} passed, {rep['counts']['WARN']} warnings, {rep['counts']['FAIL']} failed, {rep['counts']['UNKNOWN']} unknown). Data {rep['data']}, checker {rep['checker']}.", '', 'This says the plan is consistent. It does not say the scene reads well; that is a separate look by a person.', '', '| Result | Rule | Where | What was measured | Needed |', '|---|---|---|---|---|'] + [f"| {r['status']} | {r['id']} | {r['where']} | {r['evidence']} | {r['tolerance']} |" for r in sorted(R.rows, key=lambda r: r['status'] == 'PASS')]
    (out / 'continuity_report.md').write_text('\n'.join(md) + '\n'); print(rep['mechanical'], rep['counts'])
    plan(sc, out); elevation(sc, out); plan_sheets.make(sc, out)
    if R.blocked: print('Blocked: no shot sheets or sequence until the plan passes.'); return 1
    with ProcessPoolExecutor() as ex:
        T = [t for s in sc.shots['shots'] for t in (s['t'][0], sum(s['t']) / 2, s['t'][1] - 1 / 24)]; I = [label(sc, im, t) for im, t in zip(ex.map(one, [(folder, t, 640, 360) for t in T]), T)]
        cv2.imwrite(str(out / '03-shots-start-middle-end.png'), np.vstack([np.hstack([cv2.copyMakeBorder(x, 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=(255, 255, 255)) for r in (I[i:i + 6],) for x in r + [I[0] * 0 + 255] * (6 - len(r))]) for i in range(0, len(I), 6)]))
        fps = sc.blocking['fps']; open_ = lambda n, *x: subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '960x540', '-r', str(fps), '-i', '-', *x, '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', str(out / n)], stdin=subprocess.PIPE); A, B = open_('04-rough-sequence.mp4'), open_('05-no-labels.mp4', '-vf', 'format=gray')
        for i, im in enumerate(ex.map(one, [(folder, i / fps, 960, 540) for i in range(round(sc.end * fps))], chunksize=12)): A.stdin.write(label(sc, im, i / fps).tobytes()); B.stdin.write(im.tobytes())
        A.stdin.close(); B.stdin.close(); bad = A.wait() or B.wait()
    keep = Path(__file__).parent / 'plans' / Path(folder).name; keep.mkdir(parents=True, exist_ok=True)          # the sheets are kept in the repository; the videos are not
    for f in [*out.glob('*.png'), *out.glob('*.md')]: shutil.copy(f, keep / f.name)
    return bad

if __name__ == '__main__': sys.exit(main(sys.argv[1], sys.argv[2]))

"""One shot with the drawn character, through the film's own camera, twice: drawn on twos and drawn on ones.

    python3 shot_proof.py 05 out/shot05

Both versions play at 24 frames a second. The exposure sheet names the drawing on every layer of every frame.
Eli is Codex's drawing. The station and train are the grey layout as plain lines, standing in until those drawings are approved.
"""
import csv, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2, numpy as np
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'collab' / '002-characters')]
import proxy
from space import Scene, V, norm
W, H, FPS, WHO = 1920, 1080, 24, 'eli'
POINTS = ('hip', 'neck', 'head') + tuple(n + s for n in ('sh', 'el', 'hand', 'hip', 'knee', 'ank', 'toe', 'heel') for s in 'LR')

def scene():
    scene.sc = getattr(scene, 'sc', None) or Scene.load(HERE / 'scenes/last_train'); return scene.sc

def cloth(a, t, step=1 / 96):
    """Coat trail with memory: it is pulled back by speed, lags behind and swings once as he stops."""
    x, v = min(1, a.speed(max(a.t0, t - 1.5)) / 4.4) * .75, 0.0
    for q in np.arange(max(a.t0, t - 1.5), t, step): goal = min(1, a.speed(q) / 4.4) * .75; v += ((goal - x) * 95 - v * 9) * step; x += v * step
    return float(np.clip(x, 0, 1))

def ease(t, a, b): u = np.clip((t - a) / (b - a), 0, 1); return float(u * u * (3 - 2 * u))

def lines(v):
    """Layout view as pencil lines on white, twice size, brought down for clean edges."""
    g = 255 - (255 - v.tone) * .08; g[v.owner == 0] = 255; f, o = v.face, v.owner; e = np.zeros(g.shape, np.uint8); m = e.copy()
    e[:, 1:] |= f[:, 1:] != f[:, :-1]; e[1:] |= f[1:] != f[:-1]; m[:, 1:] |= o[:, 1:] != o[:, :-1]; m[1:] |= o[1:] != o[:-1]
    g[e > 0] = 165; g[cv2.dilate(m, np.ones((2, 2), np.uint8)) > 0] = 95; return cv2.resize(g.astype(np.uint8), (W, H), interpolation=cv2.INTER_AREA)

def place(t):
    sc = scene(); v = proxy.render(sc, t, W * 2, H * 2, *(), eye=sc.camera(sc.shot(t), t)[0], look=sc.camera(sc.shot(t), t)[1], fov=sc.camera(sc.shot(t), t)[2], skip=tuple(sc.actors)); floor = [v.ids[g['id']] for g in sc.world['ground'] if g['id'] in v.ids]; return lines(v), cv2.resize(np.where(np.isin(v.owner, floor), 0, v.Z), (W, H), interpolation=cv2.INTER_NEAREST)          # the ground he stands on never hides him

def person(t):
    """His drawing, and the area it covers. Every joint sits exactly where the camera sees it."""
    from characters import draw_parts, raster
    sc = scene(); a = sc.actors[WHO]; J = a.body(t); eye, look, fov = sc.camera(sc.shot(t), t); v = proxy.View(eye, look, fov, W, H); c = J['hip']; back = norm(eye - c); z0 = v.cam(c)[2]; ppm = v.k / z0
    right = norm(np.cross(back, V(0, 1, 0))); down = np.cross(back, right); x0, y0, _ = v.pt(c); Q = {k: q for k, q in J.items() if isinstance(q, np.ndarray)}
    for n in POINTS: x, y, z = v.pt(J[n]); Q[n] = right * (x - x0) / ppm + down * (y - y0) / ppm + back * np.dot(J[n] - c, back)
    w, h = int(ppm * 2.4), int(ppm * 2.6); ox, oy = int(x0) - w // 2, int(y0) - int(ppm * 1.25); o = (x0 - ox, y0 - oy)
    hands = {'L': .15 + .75 * ease(t, 9.6, 10.6), 'R': .15 + .85 * ease(t, 9.5, 9.95)}; parts = draw_parts(Q, back, WHO, hands=hands, cloth=cloth(a, t)); big = max(1, round(420 / ppm)); im = cv2.resize(np.asarray(raster(parts, w * big, h * big, (o[0] * big, o[1] * big), ppm * big)), (w, h), interpolation=cv2.INTER_AREA)          # drawn at one size, so his tone does not fade with distance
    cover = np.zeros((h * 3, w * 3), np.uint8)
    for p in parts:
        for m in p.marks:
            if m.fill is None: continue
            q = np.zeros_like(cover); cv2.fillPoly(q, [np.rint((m.xy * ppm + o) * 3).astype('int32')], 255)
            if m.clip is not None: k = np.zeros_like(cover); cv2.fillPoly(k, [np.rint((np.asarray(m.clip) * ppm + o) * 3).astype('int32')], 255); q &= k
            cover |= q
    X, C = np.full((H, W), 255, np.uint8), np.zeros((H, W), np.uint8); a0, b0, a1, b1 = max(0, ox), max(0, oy), min(W, ox + w), min(H, oy + h); s = np.s_[b0 - oy:b1 - oy, a0 - ox:a1 - ox]
    X[b0:b1, a0:a1] = im[s]; C[b0:b1, a0:a1] = cv2.resize(cover, (w, h), interpolation=cv2.INTER_AREA)[s]; return X, C, 1 / z0

def rain(t):
    sc = scene(); eye, look, fov = sc.camera(sc.shot(t), t); v = proxy.View(eye, look, fov, W, H); proxy.rainfall(v, sc, t, sc.value('rain', t), n=900); im = np.full((H, W), 255, np.uint8)
    for x0, y0, x1, y1, q in v.rain: cv2.line(im, (int(x0 * 16), int(y0 * 16)), (int(x1 * 16), int(y1 * 16)), 190, 1 if q < .2 else 2, cv2.LINE_AA, 4)
    return im

def drawing(t):
    e, Z = place(t); p, c, q = person(t); behind = Z > q * 1.03; c = np.where(behind, 0, c) / 255.0; p = np.where(behind, 255, p)      # the layout decides what stands in front of him
    return np.minimum(np.rint(p * c + np.minimum(e, p) * (1 - c)), rain(t)).astype(np.uint8)

def contacts(t): J = scene().actors[WHO].body(t); return '+'.join(n for s, n in (('L', 'left'), ('R', 'right')) if J['planted' + s]) or 'none'

def main(shot, out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True); sc = scene(); s = next(x for x in sc.shots['shots'] if x['id'] == shot); t0, t1 = s['t']; n = round((t1 - t0) * FPS)
    with ProcessPoolExecutor() as ex: F = list(ex.map(drawing, [t0 + i / FPS for i in range(n)]))
    for name, step in (('twos', 2), ('ones', 1)):
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', str(out / f'shot{shot}-{name}.mp4')], stdin=subprocess.PIPE)
        with open(out / f'exposure-{name}.csv', 'w', newline='') as fh:
            w = csv.writer(fh); w.writerow('shot_id output_frame time_s layer_id drawing_id pose_id held_from_frame hold_reason contact_state'.split())
            for i in range(n):
                k = i // step * step; p.stdin.write(F[k].tobytes()); why = '' if k == i else 'on twos'; T = t0 + k / FPS
                for L, d in (('station', 'station-000'), ('train', f'train-{k:03d}'), (WHO, f'{WHO}-{k:03d}'), ('rain', f'rain-{k:03d}')):
                    fixed = L == 'station'; w.writerow([shot, i, f'{t0 + i / FPS:.4f}', L, d, f'{WHO}@{T:.4f}' if L == WHO else '', 0 if fixed else k, ('camera and station do not move' if i else '') if fixed else why, contacts(T) if L == WHO else ''])
        p.stdin.close(); p.wait(); print(name, n, 'frames', len(range(0, n, step)), 'drawings of', WHO)
    same = [i for i in range(1, n) if np.array_equal(F[i], F[i - 1])]; print('identical neighbours on ones:', same)
    I = [cv2.resize(F[i], (640, 360), interpolation=cv2.INTER_AREA) for i in range(0, n, 6)]; cv2.imwrite(str(out / f'shot{shot}-sheet.png'), np.vstack([np.hstack(I[r * 3:r * 3 + 3]) for r in range(len(I) // 3)])); cv2.imwrite(str(out / f'shot{shot}-frame.png'), F[8]); J = [cv2.resize(F[i][380:1010, 740:1240], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) for i in range(0, 48)]
    for i, q in enumerate(J): cv2.putText(q, str(i), (6, 22), 0, .7, 0, 2)
    cv2.imwrite(str(out / f'shot{shot}-close.png'), np.vstack([np.hstack(J[a:a + 12]) for a in range(0, 48, 12)]))
if __name__ == '__main__': main(sys.argv[1], sys.argv[2])

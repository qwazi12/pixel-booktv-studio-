"""What can be measured: do limbs reach, do hands and feet stay put, does the catch meet, does anyone sink or jump between drawings?"""
import numpy as np, scene as S
bad = 0
def say(ok, what, got):
    global bad; bad += not ok; print('PASS' if ok else 'FAIL', what, '|', got)
T = np.arange(0, S.END, 1 / 24)
B = {n: [S.body(n, t) for t in T] for n in S.PEOPLE}
for n in S.PEOPLE:
    m = [(j.get('miss', 0), t) for j, t in zip(B[n], T)]; w = max(m, key=lambda q: q[0]); late = [round(float(t), 2) for q, t in m if q > .04]
    say(w[0] < .04, f'{n}: every hand and foot reaches its mark', f'worst {w[0]*100:.1f} cm at {w[1]:.2f}s; {len(late)} drawings over 4 cm {late[:3]}..{late[-2:]}')
    low = min((min(j[k][1] for k in j if k[:4] in ('hand', 'toeL', 'toeR', 'knee', 'head', 'hip')), t) for j, t in zip(B[n], T)); say(low[0] > -.03, f'{n}: nothing sinks into the ground', f'lowest {low[0]*100:.1f} cm at {low[1]:.2f}s')
    d = max((max(np.linalg.norm(a[k] - b[k]) for k in ('hip', 'neck', 'handL', 'handR', 'ankL', 'ankR')), t) for a, b, t in zip(B[n], B[n][1:], T)); say(d[0] < .75, f'{n}: no limb jumps between drawings', f'most {d[0]*100:.0f} cm at {d[1]:.2f}s')
    for lo, hi in ((4.95, 9.3), (17.8, 18.8)):
        if n == 'tail' and lo > 9: continue
        for k in ('ankL', 'ankR'): P = np.array([j[k] for j, t in zip(B[n], T) if lo + .4 <= t <= hi]); s = np.ptp(P, 0).max(); say(s < .02, f'{n}: {k} stays planted {lo}-{hi}s', f'{s*100:.1f} cm')
G = [np.linalg.norm(a['handR'] - b['handR']) for a, b, t in zip(B['hero'], B['tail'], T) if S.CATCH + .05 <= t <= S.HIT - .15]
say(max(G) < .03, 'the catch: hand stays on wrist', f'worst {max(G)*100:.1f} cm over {len(G)} drawings')
for n in S.PEOPLE:
    gap = min(B[n][i]['hip'][0] - (S.C[0] + S.wall(t)) for i, t in enumerate(T) if t < 3 or (n != 'tail' and t < S.HIT)); say(gap > .3, f'{n}: stays outside the vortex', f'closest {gap:.2f} m')
print('failed', bad)

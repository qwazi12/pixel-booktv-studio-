"""Hidden construction guide for a drawn still: where things are, never what they look like.

    python3 guide.py last_train 9.3 ../collab/003-shot05-still

guide.json holds the camera, every object's position and size, and where named points land on the page.
guide.png is the same moment as a labelled diagram. Neither may appear in finished art.
"""
import json, sys
from pathlib import Path
import cv2, numpy as np
import proxy
from space import Scene, V, place

def main(name, t, out, W=1920, H=1080):
    here = Path(__file__).resolve().parent; sc = Scene.load(here / 'scenes' / name); t = float(t); out = Path(out)
    s = sc.shot(t); eye, look, fov = sc.camera(s, t); v = proxy.View(eye, look, fov, W, H)
    def page(p): q = v.pt(V(*p)); return None if q is None else [round(q[0], 1), round(q[1], 1), round(q[2], 3)]
    things = {}
    for o in sc.world['objects']:
        if o['kind'] == 'backdrop': continue
        things[o['id']] = dict(kind=o['kind'], at=[round(float(x), 3) for x in sc.at(o['id'], t)], yaw=o['yaw'], parts=[dict(name=p.get('name', ''), box=p['box'], corners=[page(c) for c in sc.part_corners(o, p, t)]) for p in o['parts']])
    people = {}
    for i, a in sc.actors.items():
        if a.on[0] <= t <= a.on[1]: people[i] = {k: [round(float(x), 3) for x in q] + (page(q) or []) for k, q in a.body(t).items() if isinstance(q, np.ndarray) and q.shape == (3,) and abs(q).max() > 1.01}
    d = dict(scene=name, shot=s['id'], t=t, page=[W, H], camera=dict(eye=list(map(float, eye)), right=v.r.tolist(), up=v.u.tolist(), forward=v.f.tolist(), k=v.k, note='c=p-eye; x=W/2+k*(c.right)/(c.forward); y=H/2-k*(c.up)/(c.forward)'),
             vanishing_north=page(eye + V(0, 0, 1e6)), states={k: float(sc.value(k, t)) for k in sc.blocking['states']}, ground=sc.world['ground'], objects=things, people=people)
    (out / 'guide.json').write_text(json.dumps(d, indent=1))
    im = proxy.render(sc, t, W, H).image()
    for i, o in things.items():
        P = [c for p in o['parts'] for c in p['corners'] if c and 0 <= c[0] < W and 0 <= c[1] < H]
        if P: x, y = np.mean([p[:2] for p in P], 0); cv2.putText(im, i, (int(x), int(y)), 0, .7, (255, 255, 255), 5); cv2.putText(im, i, (int(x), int(y)), 0, .7, (0, 0, 200), 2)
    cv2.imwrite(str(out / 'guide.png'), im); print(d['vanishing_north'], d['states'], people.keys())
if __name__ == '__main__': main(*sys.argv[1:4])

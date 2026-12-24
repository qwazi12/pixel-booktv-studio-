"""Compare projected drawing contours. Run python3 -B smooth_check.py from this round."""
from pathlib import Path
import sys
import cv2
import numpy as np
from scipy.spatial import cKDTree

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[1]/'pillar-08-space'))
import drawn_test as film
from space import Scene
import characters as current
from pass11 import characters as before

def stop_poses(steps):
    actor=Scene.load(film.HERE/'scenes/last_train').actors['eli']
    for frame in np.linspace(60,83,steps+1):
        time=film.T0+frame/film.FPS
        base=actor.base(time)*[1,0,1]
        pose={k:(v-base if k[:3] in ('hip','nec','hea','shL','shR','elL','elR','han','kne','ank','toe','hee','bal') else v)
              for k,v in actor.body(time).items() if isinstance(v,np.ndarray)}
        yield frame,pose,np.array([-1.,0,0]),'eli'

def turn_poses(name):
    pose=current.stand(name)
    for yaw in range(181):
        yield yaw,pose,current.angle(yaw),name

def sample(lines):
    # Include every control polyline vertex and subdivide long segments.
    pts=np.vstack([q*1000 for q in lines])
    delta=np.diff(pts,axis=0)
    n=np.ceil(np.linalg.norm(delta,axis=1)/1.).astype(int)
    n[np.cumsum([len(q) for q in lines])[:-1]-1]=0
    counts=np.maximum(0,n-1)
    indices=np.repeat(np.arange(len(n)),counts)
    f=(np.arange(len(indices))-(np.cumsum(counts)-counts)[indices]+1)/n[indices]
    return np.vstack([pts,pts[indices]+delta[indices]*f[:,None]])

def contours(parts):
    for part in parts:
        if not part.marks: continue
        shapes=[m.xy for m in part.marks if m.fill is not None and m.clip is None]
        if not shapes:
            # A second pass inside the silhouette (for example fingers)
            # is not a second outline. For a line-only part keep its guides
            # even when pressure eases to zero. This tests geometry, not ink.
            strokes=[m for m in part.marks if m.weight or (m.fill is None and not m.hatch)]
            shapes=[m.xy for m in strokes if m.clip is None] or [m.xy for m in strokes] or [part.marks[0].xy]
        yield part.name,sample(shapes)

def distance(a,b):
    return max(cKDTree(x).query(y)[0].max() for x,y in ((a,b),(b,a)))

def measure(module,poses):
    peaks={}
    previous={}
    switches={}
    for frame,j,view,name in poses:
        parts=module.draw_parts(j,view,name)
        shapes=dict(contours(parts))
        for side in 'LR':
            hand='hand.'+side
            if hand in shapes:
                right=np.cross(view,current.UP)
                wrist=j['hand'+side]
                v=wrist-j['el'+side]
                axes=np.array([right,np.cross(view,right)])
                y=current.unit(axes@v)
                shapes[hand+' wrist space']=(shapes[hand]-axes@wrist*1000)@np.array([current.rot(y),y]).T
                shapes['wrist.'+side]=(axes@wrist*1000)[None,:]
        if previous:
            for key in shapes.keys() ^ previous.keys():
                switches[key]=switches.get(key,0)+1
            for key in shapes.keys() & previous.keys():
                d=distance(shapes[key],previous[key])
                if key not in peaks or d>peaks[key][0]:
                    peaks[key]=[float(d),last,frame]
        last,previous=frame,shapes
    return peaks,switches

def run_case(case):
    baseline,poses=case
    return measure(before if baseline else current,poses)

def report():
    from concurrent.futures import ProcessPoolExecutor
    tests=[('Stop',stop_poses(230)),('Eli turn',turn_poses('eli')),('Stranger turn',turn_poses('stranger'))]
    out=['# Projected outlines','',
         'Peak symmetric Hausdorff distance in millimetres. Each cell gives the distance and the **ending** drawing or degree. The stop uses 230 intervals of 0.1 drawing at 24 fps, with the film camera tracking the base. Both standing turns use 180 intervals of 1° around the head and body together. All calls use defaults.','',
         'Sample each part’s unmasked filled boundaries every 1 mm or closer. Otherwise use unmasked stroke paths, or the masked paths when the entire part is clipped. Line guides remain in the geometry test at zero pencil pressure. Exclude pencil width, hatching, interior clipped shading and occlusion by other parts. Also show wrist translation and the hand in the moving forearm frame. A missing part has no matching contour. The last column counts appearances and disappearances separately.','']
    tests=[(title,list(poses)) for title,poses in tests]
    cases=[(baseline,poses) for _,poses in tests for baseline in (True,False)]
    with ProcessPoolExecutor(max_workers=4) as pool:
        results=iter(pool.map(run_case,cases))
    for title,_ in tests:
        runs=next(results),next(results)
        (a,sa),(b,sb)=runs
        out.extend(['## '+title,'','| Part | Before | After | Part entries and exits before / after |','|---|---:|---:|---:|'])
        def fmt(row):
            return '—' if row is None else f'{row[0]:.2f} at {row[2]:g}'
        for key in sorted(a.keys()|b.keys()|sa.keys()|sb.keys()):
            out.append(f'| {key} | {fmt(a.get(key))} | {fmt(b.get(key))} | {sa.get(key,0)} / {sb.get(key,0)} |')
        out.append('')
    (ROOT/'smooth-results.md').write_text('\n'.join(out))

def check_controls():
    # Freeze the skeleton so joint motion cannot disguise a control switch.
    _,pose,camera,name=next(stop_poses(23))
    saved={k:v.copy() for k,v in pose.items()}
    def outlines(**controls):
        parts=current.draw_parts(pose,camera,name,**controls)
        for index,part in enumerate(parts):
            assert part.order==index and part.joint in pose
            assert all(np.isfinite(m.xy).all() for m in part.marks)
        return {p.name:sample([p.marks[0].xy]) for p in parts
                if p.name in ('hand.L','hand.R','coat skirts','bag','strap')}
    base=outlines()
    previous=None
    peaks={key:0 for key in base}
    for amount in np.linspace(0,1,101):
        now=outlines(hands={'L':amount,'R':1-amount},cloth=amount)
        if previous is not None:
            for key in peaks:
                peaks[key]=max(peaks[key],distance(previous[key],now[key]))
        else:
            first=now
        previous=now
    assert distance(first['hand.R'],base['hand.R'])<1e-6
    assert distance(now['hand.L'],base['hand.L'])<1e-6
    assert distance(first['hand.L'],now['hand.L'])>10
    assert distance(first['coat skirts'],now['coat skirts'])>50
    assert all(np.array_equal(v,pose[k]) for k,v in saved.items())
    assert not peaks['strap'] and not peaks['bag']
    for key in peaks:
        print(f'{key} peak {peaks[key]:.3f} mm, endpoints {distance(first[key],now[key]):.3f} mm')

def sheet():
    tiles=[]
    for frame in range(60,84):
        image=film.one(film.T0+frame/film.FPS)
        tile=cv2.resize(image[:,280:1000],(432,432),interpolation=cv2.INTER_AREA)
        cv2.putText(tile,str(frame),(9,24),cv2.FONT_HERSHEY_DUPLEX,.72,32,2,cv2.LINE_AA)
        tiles.append(tile)
    page=np.vstack([np.hstack(tiles[i:i+8]) for i in range(0,24,8)])
    cv2.imwrite(str(ROOT/'stop.png'),cv2.cvtColor(page,cv2.COLOR_GRAY2RGB))

if __name__=='__main__':
    if '--sheet' in sys.argv: sheet()
    elif '--controls' in sys.argv: check_controls()
    else: report()

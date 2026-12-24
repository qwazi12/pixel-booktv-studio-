"""Compare projected drawing contours. Run python3 -B smooth_check.py from this round."""
from pathlib import Path
import sys
import cv2
import numpy as np
from scipy.spatial import cKDTree
from shapely.geometry import Polygon, Point

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[1]/'pillar-08-space'))
import drawn_test as film
from space import Scene
import characters as current

import shot_proof as shot

def shot_pose(frame):
    """Project the shot joints exactly as shot_proof.person does, without rasterizing."""
    t=9+frame/shot.FPS
    scene=shot.scene()
    actor=scene.actors[shot.WHO]
    joints=actor.body(t)
    eye,look,fov=scene.camera(scene.shot(t),t)
    camera=shot.proxy.View(eye,look,fov,shot.W,shot.H)
    hip=joints['hip']
    view=shot.norm(eye-hip)
    ppm=camera.k/camera.cam(hip)[2]
    right=shot.norm(np.cross(view,current.UP))
    down=np.cross(view,right)
    x0,y0,_=camera.pt(hip)
    pose={k:v for k,v in joints.items() if isinstance(v,np.ndarray)}
    for key in shot.POINTS:
        x,y,_=camera.pt(joints[key])
        pose[key]=right*(x-x0)/ppm+down*(y-y0)/ppm+view*((joints[key]-hip)@view)
    hands={'L':.15+.75*shot.ease(t,9.6,10.6),'R':.15+.85*shot.ease(t,9.5,9.95)}
    return pose,view,dict(hands=hands,cloth=shot.cloth(actor,t)),np.array([right,down]),ppm,np.array([x0,y0])

def shot_lifts():
    actor=shot.scene().actors[shot.WHO]
    return current.hem_lifts([actor.body(9+i/shot.FPS) for i in range(72)],shot.FPS)

def geom(q):
    return Polygon(q*1000).buffer(0)

def lower_sheet(module,frames,filename,cols=6):
    # Centre on the same hip axis with a common enlargement in projected metres.
    tiles=[]
    lifts=shot_lifts()
    for frame in frames:
        j,v,opts,P,ppm,o=shot_pose(frame)
        parts=module.draw_parts(j,v,shot.WHO,lifts=lifts[frame],**opts)
        tile=module.raster(parts,516,556,(234,-68),535,aa=2)
        cv2.putText(tile,f'{frame:g}',(10,29),cv2.FONT_HERSHEY_DUPLEX,.85,48,2,cv2.LINE_AA)
        tiles.append(tile)
    page=np.vstack([np.hstack(tiles[i:i+cols]) for i in range(0,len(tiles),cols)])
    cv2.imwrite(str(filename),cv2.cvtColor(page,cv2.COLOR_GRAY2RGB))

def shoe_shape(parts,s):
    return geom(parts['shoes.'+s].marks[0].xy)

def refine(module,poses):
    # Move the same two adjacent projected poses ever closer together.
    # A template change has a nonzero jump even as the step tends to zero.
    peaks={n:(0,0,'') for n in (8,16,32)}
    for frame,(A,B) in enumerate(zip(poses,poses[1:])):
        last={}
        for step in range(33):
            f=step/32
            view=current.unit(current.mix(A[1],B[1],f))
            right=current.unit(np.cross(view,current.UP))
            P=np.array([right,np.cross(view,right)])
            J={key:current.mix(A[0][key],B[0][key],f) for key in A[0]}
            J['_view']=view
            for s in 'LR':
                parts=[]
                module.shoe(parts,J,P.dot,s,False)
                q=shoe_shape({p.name:p for p in parts},s)
                outline=sample([np.array(q.exterior.coords)/1000])-P@J['ank'+s]*1000
                for n in peaks:
                    if step%(32//n): continue
                    if step:
                        d=distance(outline,last[s,n])
                        peaks[n]=max(peaks[n],(float(d),frame+f,s))
                    last[s,n]=outline
    return peaks

def shot_report():
    from concurrent.futures import ProcessPoolExecutor
    poses=[shot_pose(i) for i in range(72)]
    with ProcessPoolExecutor(max_workers=4) as pool:
        baseline,updated,subold,subnew,default=pool.map(shot_worker,[(i,poses) for i in range(5)])
    old,new=baseline[0],updated[0]
    hem_report(baseline[1],updated[1],default[1])
    out=['# Shot 05 · ankle and hem checks','',
         'All 72 film poses, both sides, with the perspective joint placement, hand controls and cloth memory of the shot. The baseline is the fourth delivery in `pass25`. The shoe measurement includes the leather and outsole. Intersect the actual trouser fill within 65 projected mm of its ankle with the shoe fill. No line thickness or tolerance is added.','',
         'Subtract the opaque coat body and skirts from each trouser and shoe. Coverage may hide part of either. Check that exposed fabric stays connected and the exposed shoe still overlaps it. Check that the skirt draws over the trousers and sole. The test includes both legs in all 72 drawings. See [hem displacement](hem-results.md) for the per-drawing figures.','',
         '| Measurement | Before | After |','|---|---:|---:|']
    def stat(key,fn,rows):
        r=fn(rows,key=lambda r:r[key])
        return f"{r[key]:.2f} at {r['frame']}{r['side']}"
    for label,key,fn in [('Minimum overlap in mm²','area',min),('Maximum gap in mm','gap',max),
                         ('Minimum exposed contact in mm²','visible',min),('Maximum screen step in px','pixels',max),
                         ('Maximum ankle-relative step in mm','local',max)]:
        out.append(f'| {label} | {stat(key,fn,old)} | {stat(key,fn,new)} |')
    for label,fail in [('Missing overlaps',lambda r:r['area']<=0),('Lost visible contacts',lambda r:r['visible']<=0),('Split exposed leg or shoe',lambda r:r['split'])]:
        out.append(f'| {label} | {sum(map(fail,old))} | {sum(map(fail,new))} |')
    out.extend(['','Screen travel includes the camera, ankle translation and kick. The ankle-relative comparison removes translation but retains the actual rotation. To isolate changes of drawing style from the speed of the kick, linearly subdivide each of the 71 pairs of camera poses. Compare the outer boundaries relative to the ankle using symmetric nearest-point distance, sampled at most 1 mm apart. Halving the step should shrink the peak.','',
                '| Steps per interval | Before in mm | After in mm |','|---|---:|---:|'])
    for n in subold:
        def fmt(x): return f'{x[0]:.2f} at {x[1]:g}{x[2]}'
        out.append(f'| {n} | {fmt(subold[n])} | {fmt(subnew[n])} |')
    out.extend(['','## All placements','','Values before and after in that order. The side letters belong to the actor.','',
                '| Pose | Contact mm² | Gap mm | Visible contact mm² | Local step mm | Screen step px |','|---|---:|---:|---:|---:|---:|'])
    for a,b in zip(old,new):
        out.append(f"| {a['frame']}{a['side']} | "+' | '.join(f'{a[k]:.2f} / {b[k]:.2f}' for k in ('area','gap','visible','local','pixels'))+' |')
    (ROOT/'shot-results.md').write_text('\n'.join(out)+'\n')
    print('\n'.join(out[:24]))
    for rows in (new,default[0]):
        assert len(rows)==144
        failures=[(r['frame'],r['side']) for r in rows if r['area']<=0 or r['visible']<=0 or r['split']]
        assert not failures,failures
    assert subold==subnew, 'shoe geometry changed'
    assert subnew[32][0]<.75*subnew[16][0] and subnew[16][0]<.75*subnew[8][0]

def shot_worker(args):
    from pass25 import characters as previous
    i,poses=args
    if i in (2,3): return refine((previous,current)[i%2],poses)
    return shot_test(previous if i==0 else current,poses,shot_lifts() if i==1 else None)

def hem_report(before,after,default):
    # Material coordinates are unchanged. On a straight segment between two
    # vertices the displacement is their linear interpolation, bounded by
    # the larger endpoint norm. Include the side seams in the bound.
    def steps(hem):
        return np.linalg.norm(np.diff(hem,axis=0),axis=2)*100
    a,b,d=map(steps,(before,after,default))
    assert a.shape==b.shape==d.shape==(71,145)
    def peak(values):
        i=np.argmax(values.max(axis=1))
        return f'{values.max():.2f} cm at {i}–{i+1}'
    out=['# Shot 05 · hem travel on ones','',
         f'Fourth delivery peak {peak(a)}. With neighbouring poses the peak is {peak(b)}. The single-pose fallback peaks at {peak(d)}.','',
         'The shot uses 72 consecutive poses at 24 fps. Before uses the frozen fourth drawing code in `pass25`. After uses `hem_lifts` on the world poses and passes each pair of lifts to the same film projection. Default omits the new argument. All runs use the shot’s existing cloth trail.','',
         'Distances are in projected centimetres relative to the hip, including horizontal swing and vertical lift. Five sample columns give before / after in screen order. The maximum covers all 145 matching vertices, including the vent and both side seams. Each drawn segment joins its endpoints linearly, so no intermediate point travels farther than its faster endpoint. The test excludes pencil width and hatching. Drawing 0 has no preceding exposure.','',
         '| Drawing | Left corner | Left panel | Vent | Right panel | Right corner | Max before | Max after | Max default |',
         '|---|---:|---:|---:|---:|---:|---:|---:|---:|','| 0 | — | — | — | — | — | — | — | — |']
    for i,(x,y,z) in enumerate(zip(a,b,d),1):
        points=' | '.join(f'{x[k]:.2f} / {y[k]:.2f}' for k in (27,45,72,99,117))
        out.append(f'| {i} | {points} | {x.max():.2f} | {y.max():.2f} | {z.max():.2f} |')
    print(out[2])
    (ROOT/'hem-results.md').write_text('\n'.join(out)+'\n')
    assert max(b.max(),d.max())<=9

def shot_test(module,poses,lifts):
    hems=[]
    rows=[]
    last={}
    for frame in range(72):
        j,v,opts,P,ppm,o=poses[frame]
        if lifts is not None: opts=dict(opts,lifts=lifts[frame])
        parts={p.name:p for p in module.draw_parts(j,v,shot.WHO,**opts)}
        edge=parts['coat skirts'].marks[0].xy-P@j['hip']
        assert Polygon(edge).is_valid
        hems.append(edge if edge[0,0]<edge[-1,0] else edge[::-1])
        coat=geom(parts['coat skirts'].marks[0].xy)
        full=coat.union(geom(parts['coat body'].marks[0].xy))
        for s in 'LR':
            foot=shoe_shape(parts,s)
            leg=geom(parts['trousers.'+s].marks[0].xy)
            ankle=P@j['ank'+s]*1000
            cuff=leg.intersection(Point(ankle).buffer(65))
            area=foot.intersection(cuff).area
            gap=cuff.distance(foot)
            assert max(parts[k+'.'+s].order for k in ('shoes','tread','trousers')) < parts['coat skirts'].order
            visible=foot.intersection(cuff).difference(full).area
            # A natural overlap has a single edge. A cut leaves an
            # isolated fragment on the opposite side of the fabric.
            def split_shape(g):
                exposed=g.difference(full)
                return sum(piece.area>1e-6 for piece in getattr(exposed,'geoms',[exposed]))>1
            split=split_shape(leg) or split_shape(foot)
            outline=sample([np.array(foot.exterior.coords)/1000])
            local=outline-ankle
            pixels=outline*ppm/1000+o
            dq,dp=(distance(local,last[s][0]),distance(pixels,last[s][1])) if frame else (0,0)
            rows.append(dict(frame=frame,side=s,area=area,gap=gap,visible=visible,split=split,local=dq,pixels=dp))
            last[s]=(local,pixels)
    return rows,np.asarray(hems)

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
    from pass25 import characters as previous
    baseline,poses=case
    return measure(previous if baseline else current,poses)

def report():
    from concurrent.futures import ProcessPoolExecutor
    tests=[('Stop',stop_poses(230)),('Eli turn',turn_poses('eli')),('Stranger turn',turn_poses('stranger'))]
    out=['# Projected outlines','',
         'The baseline is the fourth delivery in `pass25`, evaluated on the current scene. Peak symmetric Hausdorff distance in millimetres. Each cell gives the distance and the **ending** drawing or degree. The stop uses 230 intervals of 0.1 drawing at 24 fps, with the film camera tracking the base. Both standing turns use 180 intervals of 1° around the head and body together. All calls use defaults.','',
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
    elif '--foot' in sys.argv: lower_sheet(current,range(24),ROOT/'foot.png')
    elif '--shot' in sys.argv: shot_report()
    else:
        shot_report()
        report()

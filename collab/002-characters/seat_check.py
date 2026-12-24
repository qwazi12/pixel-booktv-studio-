"""Seat, hand contact and motion studies. Run from this round with python3 -B."""
from pathlib import Path
import argparse
import cv2
import numpy as np
from smooth_check import shot, current as c, contours, distance, sample
from characters import V, UP, Pen, unit, rot, raster

sc=shot.scene()
names=('eli','stranger')

def controls(who,t):
    actor=sc.actors[who]
    shafts={}
    contact={}
    for side in 'LR':
        w,_=sc.grip(who,side,t)
        if w:
            shafts[side]=sc.prop('umbrella',t)[1]
            contact[side]=w
    return dict(seated=actor.sit(t),shafts=shafts,contact=contact)

def film(who,t):
    j=sc.actors[who].body(t)
    eye,look,fov=sc.camera(sc.shot(t),t)
    v=shot.proxy.View(eye,look,fov,shot.W,shot.H)
    hip=j['hip']
    view=unit(eye-hip)
    ppm=v.k/v.cam(hip)[2]
    right=unit(np.cross(view,UP))
    down=np.cross(view,right)
    x0,y0,_=v.pt(hip)
    q={k:x for k,x in j.items() if isinstance(x,np.ndarray)}
    for key in shot.POINTS:
        x,y,_=v.pt(j[key])
        q[key]=right*(x-x0)/ppm+down*(y-y0)/ppm+view*((j[key]-hip)@view)
    # Use the same perspective for the prop axis as for the hand contact.
    opt=controls(who,t)
    for side,d in opt['shafts'].items():
        point=j['hand'+side]
        direction=unit(d)
        delta=np.subtract(v.pt(point+direction*.01)[:2],v.pt(point-direction*.01)[:2])
        opt['shafts'][side]=unit(right*delta[0]+down*delta[1])
    return q,view,opt,ppm,V(x0,y0)

def bench(j,P,who,t):
    seat=sc.anchor(sc.actors[who].d['sit']['on'],t)[0]
    parts=[]
    p=Pen(parts,P@seat,.001)
    p.part('bench','hip')
    def box(x1,y1,z1,x2,y2,z2):
        q=np.array([P@(j['r']*x+UP*y+j['f']*z) for x in (x1,x2) for y in (y1,y2) for z in (z1,z2)])
        hull=cv2.convexHull(q.astype('float32')).reshape(-1,2)
        p(np.vstack([hull,hull[0]]),3.1,138,252,.15)
        p(np.array([q[3],q[7]]),2.7,136)
    for x in (-440,410):
        box(x,-450,-190,x+30,-53,175)
    box(-510,-62,-240,510,0,230)
    return parts

def shaft(parts,point,d,extent=.32):
    p=Pen(parts,point,.001,rot(d),d)
    p.part('shaft guide','hand')
    z=extent*1000
    p([[-13,-z],[13,-z],[13,z],[-13,z],[-13,-z]],2.7,70,171,.36)
    p([[-6,-z],[-6,z]],3.1,229)

def put(tile,label):
    cv2.putText(tile,label,(17,30),cv2.FONT_HERSHEY_DUPLEX,.66,82,1,cv2.LINE_AA)
    return tile

def save(out,name,tiles,cols):
    page=np.vstack([np.hstack(tiles[i:i+cols]) for i in range(0,len(tiles),cols)])
    cv2.imwrite(str(out/(name+'.png')),cv2.cvtColor(page,cv2.COLOR_GRAY2RGB))

def body(who,t,yaw,stages=False):
    j=sc.actors[who].body(t)
    a=np.radians(yaw)
    view=unit(j['r']*np.sin(a)+j['f']*np.cos(a)+UP*.09)
    right=unit(np.cross(view,UP))
    P=np.array([right,np.cross(view,right)])
    opt=controls(who,t)
    parts=bench(j,P,who,t)
    drawing=c.draw_parts(j,view,who,**opt)
    for side,d in opt['shafts'].items():
        guide=[]
        shaft(guide,P@j['hand'+side],unit(P@d),.21)
        i=next((i for i,p in enumerate(drawing) if p.name=='grip.'+side),0)
        drawing[i:i]=guide
    parts+=drawing
    w,h,ppm=(480,738,349) if stages else (660,816,492)
    x=P@j['hip']
    centre=x[0]+(.075 if stages else .12)*np.sin(a)
    y=(P@(j['hip']-j['hip'][1]*UP))[1]
    tile=raster(parts,w,h,V(w/2-centre*ppm,h-54-y*ppm),ppm,aa=2)
    return put(tile,f'{t:.2f} s' if stages else f'{who.upper()}   /   {yaw}')

def sheets(out):
    out.mkdir(exist_ok=True)
    save(out,'seated',[body(w,t,a) for w,t in zip(names,[18,22]) for a in range(0,181,45)],5)
    save(out,'sitting',[body(w,t,a,True) for w,start,end in zip(names,[16.2,20.7],[16.95,21.7])
         for a in (90,45) for t in np.linspace(start,end,8)],8)

def study(t,people,hand,span,label):
    # Recompose the character layers at a common enlargement in film pixels.
    # The neutral shaft guide is only in the proof, never in draw_parts.
    lower,upper=[],[]
    for who in people:
        j,v,opt,ppm,o=film(who,t)
        r=unit(np.cross(v,UP))
        P=np.array([r,np.cross(v,r)])
        parts=c.draw_parts(j,v,who,**opt)
        for part in parts:
            for m in part.marks:
                m.xy=m.xy*ppm+o
                m.weight*=ppm
                if m.clip is not None: m.clip=m.clip*ppm+o
            (upper if part.name.startswith('grip.') else lower).append(part)
        centre=P@j['hand'+hand]*ppm+o
        if hand in opt['shafts']:
            d=unit(P@opt['shafts'][hand])
    if t<19:
        centre=(P@(j['handL']+j['handR']))*.5*ppm+o+[0,ppm*.029]
    else:
        guide=[]
        shaft(guide,V(0,0),d,.45)
        for m in guide[0].marks:
            m.xy=m.xy*ppm+centre
            m.weight*=ppm
        lower+=guide
        if len(people)==2: centre-=d*.078*ppm
    scale=880/(ppm*span)
    tile=raster(lower+upper,880,754,V(440,384)-centre*scale,scale,aa=2)
    cv2.rectangle(tile,(0,0),(880,56),255,-1)
    return put(tile,label+'   /   '+str(t)+' s')

def grips(out):
    save(out,'grip',[study(*args) for args in [
        (17.08,['eli'],'R',.393,'WAITING'),(17.9,['eli'],'R',.393,'RUB'),(18.24,['eli'],'R',.393,'RETURN'),
        (21.85,['stranger'],'L',.29,'HOLD'),(23.45,['stranger'],'L',.29,'OFFER'),
        (23.84,['stranger','eli'],'R',.435,'BOTH'),(24.24,['stranger','eli'],'R',.435,'TAKE'),
        (24.62,['eli'],'R',.29,'RELEASED'),(25.5,['eli'],'R',.29,'CARRY')]],3)

def measure(case):
    who,shot_id,frames=case
    peaks={}
    last={}
    active=0
    misses=[]
    for frame in frames:
        t=frame/24
        q,v,opt,ppm,o=film(who,t)
        parts=c.draw_parts(q,v,who,**opt)
        r=unit(np.cross(v,UP))
        P=np.array([r,np.cross(v,r)])
        assert all(p.order==i and p.joint in q for i,p in enumerate(parts))
        assert all(np.isfinite(m.xy).all() for p in parts for m in p.marks)
        shapes=dict(contours(parts))
        for side in 'LR':
            if any(k['hand']==side and k['actor']==who for k in sc.grips(t)):
                w,anchor=sc.grip(who,side,t)
                assert w==1 and np.linalg.norm(sc.actors[who].body(t)['hand'+side]-anchor)<.001
                active+=1
                finger=next(p for p in parts if p.name=='grip.'+side)
                centre=P@q['hand'+side]*1000
                axis=unit(P@opt['shafts'][side])
                pads=[m.xy*1000-centre for m in finger.marks if m.fill is not None and m.weight>0]
                if len(pads)!=5 or not all((pad@rot(axis)).min()<-13 and (pad@rot(axis)).max()>13 for pad in pads[:4]):
                    misses.append(frame)
            hand='skin tone.hand.'+side if who=='eli' else 'hand.'+side
            shapes['palm.'+side]=shapes[hand]-(P@q['hand'+side])*1000
            shapes['joint.'+side]=(P@q['hand'+side])[None,:]*1000
        for k in shapes.keys() & last.keys():
            d=distance(shapes[k],last[k])
            if k not in peaks or d>peaks[k][0]:
                peaks[k]=(float(d),frame)
        last=shapes
    return who,shot_id,len(frames),peaks,active,misses

def tests():
    from concurrent.futures import ProcessPoolExecutor
    jobs={}
    for who in names:
        for f in range(14*24,30*24+1):
            jobs.setdefault((who,sc.shot(f/24)['id']),[]).append(f)
    with ProcessPoolExecutor(max_workers=4) as ex:
        rows=list(ex.map(measure,[(w,s,frames) for (w,s),frames in jobs.items()]))
    assert sum(row[2] for row in rows)==770
    assert not any(row[-1] for row in rows)
    return rows

def turns(out):
    cells=[]
    for who,t in zip(names,[18,22]):
        j=sc.actors[who].body(t)
        v=j['r']
        P=np.array([np.cross(v,UP),-UP])
        pitch=np.radians(-36)
        for a in range(-180,180):
            theta=np.radians(a)
            f=j['r']*np.cos(theta)+j['f']*np.sin(theta)
            j['hr']=np.cross(UP,f)
            j['hf']=f*np.cos(pitch)+UP*np.sin(pitch)
            j['hu']=UP*np.cos(pitch)-f*np.sin(pitch)
            parts=c.draw_parts(j,v,who,seated=1)
            # The socket stays fixed behind the cheek through a full turn.
            neck=next(p for p in parts if p.name==('neck' if who=='stranger' else 'skin tone.neck'))
            if a==-180: reference=neck.marks[0].xy
            assert np.allclose(reference,neck.marks[0].xy)
            if a%15: continue
            origin=V(132,115)-P@j['head']*835
            cells.append(raster(parts,264,260,origin,835,aa=2))
    save(out,'down',cells,8)

def sequence(out):
    cells=[]
    for who in names:
        for t in [14.5,16.5,16.9,17.4,18,18.96,19.5,20.6,21.2,21.68,22,23.6,23.83,24.35,24.53,25,26,28]:
            j,v,opt,ppm,o=film(who,t)
            parts=c.draw_parts(j,v,who,**opt)
            r=unit(np.cross(v,UP))
            P=np.array([r,np.cross(v,r)])
            for side,d in opt['shafts'].items():
                guide=[]
                shaft(guide,P@j['hand'+side],unit(P@d),.22)
                i=next(i for i,p in enumerate(parts) if p.name=='grip.'+side)
                parts[i:i]=guide
            tile=raster(parts,350,542,(175,280),248,aa=2)
            cells.append(put(tile,sc.shot(t)['id']+'   /   '+str(t)))
    save(out,'camera',cells,6)

def seat_test():
    result=[]
    for who,t0,t1 in zip(names,[16.2,20.7],[16.95,21.7]):
        a=sc.actors[who]
        worst=[]
        for t in np.linspace(t0,t1,41):
            j=a.body(t)
            seat=sc.anchor(a.d['sit']['on'],t)[0]
            v=j['r']
            P=np.array([np.cross(v,UP),-UP])
            parts=c.draw_parts(j,v,who,**controls(who,t))
            rim=next(p for p in parts if p.name=='coat skirts').marks[0].xy
            x,y=(sample([rim])-P@seat*1000).T
            r=(x<230)&(x>-240)
            if r.any(): worst.append((round(y[r].max(),2),round(float(t),3)))
        clearance=-max(worst)[0]
        assert clearance>=0
        name='The stranger' if who=='stranger' else 'Eli'
        result.append(f'{name} clears the seat by at least {clearance:.2f} mm.')
        if who=='eli':
            bag=next(p for p in parts if p.name=='bag')
            height=float((P@seat)[1]-bag.marks[0].xy[:,1].max())*1000
            assert abs(height)<3
            result.append(f'The bag bottom is within {abs(height):.2f} mm of the seat.')
    return ' '.join(result)

def refine(job):
    who,side,start,end,rate=job
    peak={}
    last={}
    for frame in np.arange(start*24,end*24+.001,1/rate):
        t=frame/24
        j,v,opt,ppm,o=film(who,t)
        parts=c.draw_parts(j,v,who,**opt)
        hand=('skin tone.' if who=='eli' else '')+'hand.'+side
        r=unit(np.cross(v,UP))
        P=np.array([r,np.cross(v,r)])
        shapes={p.name:sample([p.marks[0].xy]) for p in parts if p.name in
                ('coat skirts','bag',hand,'cuff.'+side,'strap','sleeve.'+side)}
        for k in shapes:
            if k==hand: shapes[k]-=P@j['hand'+side]*1000
            if k in last:
                d=distance(shapes[k],last[k])
                if k not in peak or d>peak[k][0]: peak[k]=(float(d),round(t,5))
        last=shapes
    return who,start,rate,peak

def fine():
    from concurrent.futures import ProcessPoolExecutor
    cases=[('eli','R',16.2,16.95),('stranger','R',20.7,21.7),
           ('stranger','L',18.6,18.96),('eli','R',23.375,23.75),('stranger','L',24.25,24.625)]
    with ProcessPoolExecutor(max_workers=4) as ex:
        rows=list(ex.map(refine,[(*case,rate) for case in cases for rate in (2,4,8)]))
    return rows

def report(out):
    clearance=seat_test()
    frames=tests()
    fine_rows=fine()
    lines=['# Sitting and hand contact · shots 07–12','',
        'Both actors at 24 fps, from 14 through 30 seconds inclusive. All 770 poses use the shot camera and perspective joint placement. Compare neighbours within a shot, skipping cuts. Each cell gives the maximum symmetric boundary distance in projected mm and the ending scene frame. Sample each named contour at most 1 mm apart as in smooth_check.py. Measure from the projected hip except for palm motion, where the hand joint is subtracted. The measurements include hidden contours and exclude pencil pressure.','',
        clearance,'',
        'The seat test samples 41 points in time per descent in profile. It measures the skirt contour over the full seat depth, excluding pencil thickness. The grip test checks each active contact against its own scene anchor within 1 mm. All four returning fingers must cross both edges of the 26 mm guide.','',
        '| Actor | Shot | Poses | Skirt | Bag | Joint | Palm | Cuff | Grip contacts | Misses |','|---|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for who,s,n,p,count,miss in frames:
        def peak(*keys):
            d,f=max((p[k] for k in keys if k in p),default=(None,None))
            return '—' if d is None else f'{d:.2f} at {f}'
        values=[peak('coat skirts'),peak('bag')]+[peak(k+'.L',k+'.R') for k in ('joint','palm','cuff')]
        lines.append('| '+' | '.join(map(str,[who,s,n,*values,count,len(miss)]))+' |')
    lines+=['','## Smaller time steps','',
        'Maximum distances in mm at 2, 4 and 8 subdivisions of a drawing. The palm is relative to its hand joint. The sleeve and cuff include the reach. The stranger’s first grip occurs while walking, before her seated controls engage.','',
        '| Actor | Start in s | Side | Steps | Skirt | Palm | Cuff | Sleeve |','|---|---:|---|---:|---:|---:|---:|---:|']
    for who,start,rate,p in fine_rows:
        hand=next(k for k in p if 'hand.' in k)
        side=hand[-1]
        values=[f'{p[k][0]:.2f}' for k in ('coat skirts',hand,'cuff.'+side,'sleeve.'+side)]
        lines.append('| '+' | '.join(map(str,[who,start,side,rate,*values]))+' |')
    lines+=['','## All measured parts','',
        'Parts are compared by name only when present in both drawings. The near and far ear labels swap when the face turns through front. The bag overlap is a second clipped pass on the same bag. These can produce large distances even when the visible outlines stay close.','']
    for who,s,n,p,count,miss in frames:
        lines.extend([f'### {who.capitalize()} · {s}','','| Part | Peak mm | End frame |','|---|---:|---:|'])
        lines.extend(f'| {k} | {d:.2f} | {f} |' for k,(d,f) in sorted(p.items()))
        lines.append('')
    (out/'seat-results.md').write_text('\n'.join(lines))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',nargs='?',default='.',type=Path)
    parser.add_argument('--checks',action='store_true',help='Run film and bench checks and save camera and head studies')
    args=parser.parse_args()
    args.folder.mkdir(exist_ok=True)
    if args.checks:
        report(args.folder)
        turns(args.folder)
        sequence(args.folder)
    else:
        sheets(args.folder)
        grips(args.folder)

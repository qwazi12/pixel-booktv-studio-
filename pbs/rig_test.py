"""First Print wide, side and insert share one table. Run python3 -m pbs.rig_test."""
import json
import math
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from episodes.first_print import shots
from episodes.first_print.shots import INSERT, WIDE, SIDE, SHOULDER, HEAD, arm_world, pose


def main():
    for t in range(-140,-77):
        base,rim,wrist,elbow,g,f=arm_world(t)
        # The prop: the insert pose round-trips through the table to under a pixel.
        x,y,*_=pose(t)
        assert np.hypot(*(np.array(INSERT.project(base))-(x,y)))<1
        # The arm keeps its bone lengths and the elbow stays below the shoulder.
        assert abs(np.linalg.norm(elbow-SHOULDER)-shots.UPPER)<1e-6
        assert np.linalg.norm(wrist-elbow)<=shots.FOREARM+1e-6
        assert elbow[1]<SHOULDER[1]
    # At the cut the insert's drawn sleeve and the rig's forearm agree within two degrees.
    base,rim,wrist,elbow,*_=arm_world(-78)
    w,e=INSERT.project(wrist),INSERT.project(elbow)
    rig=math.degrees(math.atan2(e[1]-w[1],e[0]-w[0]))
    drawn=math.degrees(math.atan2(shots.INSERT_FOREARM[1],shots.INSERT_FOREARM[0]))
    assert abs(rig-drawn)<=2,(rig,drawn)
    plan=json.loads(Path(shots.__file__).with_name('episode.json').read_text())
    def at(t,contact=195):
        return shots.paint(plan,SimpleNamespace(n=t+contact,dt=t),None,False)

    base=arm_world(-112)[0]
    bx,by=WIDE.project(base+[0,0.02,0])
    assert at(-111).getpixel((round(bx),round(by))) in (21,22)
    for t in range(-110,-78):
        base=arm_world(t)[0]
        side=at(t)
        assert np.array_equal(np.asarray(side),np.asarray(at(t,201)))
        for offset,colour in [([0,.02,0],21),([.06,.02,-.04],14)]:
            x,y=SIDE.project(base+offset)
            assert side.getpixel((round(x),round(y))) in (colour,20)
        # Once closed, fingertips and thumb straddle the same knob.
        if t>=-86:
            x,y=map(round,SIDE.project(base+[0,.091,-.04]))
            assert side.getpixel((x-18,y+34)) in (60,69)
            assert side.getpixel((x+45,y+27)) in (60,69)
            assert side.getpixel((x,y)) in (20,22,23)
    x,y,*_=pose(-78)
    assert at(-78).getpixel((x-60,y-5))==26
    cuff=cuffs()
    clear=face_gap()
    step=elbow_path()
    held=lifts()
    ink_test()
    gaze_test(at)
    # The pre-cut stare yields ten frames to the reach. Both impacts run on ones.
    time=lambda t: shots.drawing_time(t,plan)
    assert {time(t) for t in range(-150,-130)}=={-150,-140,-138,-136,-134,-132}
    for start,end in [(-110,-78),(-14,12),(34,56)]:
        assert all(time(t)==t for t in range(start,end))
    assert time(-111)==-112 and time(-78)==-78
    # Her drawn shoulder and the rig's shoulder coincide in the wide shot.
    s=(WIDE.project(HEAD+[0.08,0,0])[0]-WIDE.project(HEAD-[0.08,0,0])[0])/150
    hx,hy=WIDE.project(HEAD)
    drawn_shoulder=(hx-222*s+331*s,hy-64*s+174*s)
    gap=np.hypot(*(np.array(WIDE.project(SHOULDER))-drawn_shoulder))
    assert gap<3,gap
    print('PASS shared table: prop round-trip <1 px, insert forearm',round(drawn,1),'vs rig',round(rig,1),
          'deg, shoulder gap',round(gap,1),'px; insert cuff within',round(cuff,2),'px of the rig wrist;',
          held,'side drawings hold fingertips and thumb on the knob through both lifts; wide sleeve clears her face by',round(clear,1),'px; elbow never outruns the wrist by more than',round(step,1),'px a drawing')


SLEEVE={39,82,84}
SKIN={46,48,49,56,57,59,60}


def gaze_test(at):
    """Measure highlights and mouth on the final native grid, including the +6 cut."""
    eyes={}
    mouth={}
    from unittest.mock import patch

    def features(t,contact):
        # Capture actual socket and mouth origins, then inspect the final pixels, including occlusion.
        with patch.object(shots,'reach_eye',wraps=shots.reach_eye) as eye_draw, \
             patch.object(shots,'mouth',wraps=shots.mouth) as lip_draw:
            frame=np.asarray(at(t,contact))
        dots=[]
        for call in eye_draw.call_args_list:
            e=call.args[0]
            x,y=round(e.x),round(e.y)
            points=np.argwhere(frame[y-4:y+5,x-5:x+6]==45)
            assert len(points)==1,(t,x,y)
            dots.append(points[0]+[y-4,x-5])
        assert len(dots)==2,t
        h=lip_draw.call_args.args[0]
        x,y=h.move(12,42).pts((0,0))[0]
        lips=np.argwhere(frame[y-3:y+4,x-6:x+7]==24)
        assert len(lips)>0,t
        return np.array(dots),lips.mean(axis=0)+[y-3,x-6]

    for t in range(-140,-110):
        eyes[t],mouth[t]=features(t,195)
        delayed,lips=features(t,201)
        assert np.array_equal(eyes[t],delayed) and np.array_equal(mouth[t],lips),t
        assert 16<=np.diff(eyes[t][:,1])[0]<=19,t
    # Down and left before the wrist leaves rest, without dragging the whole face.
    assert np.all(eyes[-138]-eyes[-140]==[2,-3])
    assert np.array_equal(mouth[-136],mouth[-140])
    assert np.allclose(arm_world(-136)[2],arm_world(-140)[2])
    assert not np.allclose(arm_world(-134)[2],arm_world(-140)[2])
    assert mouth[-124][0]>mouth[-116][0]+2>mouth[-140][0]+2
    assert eyes[-124][0,0]-eyes[-124][1,0]>=2
    for t in range(-116,-110):
        assert np.array_equal(eyes[t],eyes[-116]) and np.array_equal(mouth[t],mouth[-116])
    print('PASS eye lead at -138, head dip, six-frame settle and +6 fixation')


def elbow_path():
    """No snap: between exposed drawings the elbow moves at most a little more than the wrist,
    and the upper arm keeps its drawn length. Drawings are contact-relative, so this holds at 0 and +6."""
    plan=json.loads(Path(shots.__file__).with_name('episode.json').read_text())
    times=sorted({shots.drawing_time(t,plan) for t in range(-140,-77)})
    worst=0
    last=None
    for t in times:
        base,rim,wrist,el,g,f=arm_world(t)
        cam=WIDE if t<-110 else SIDE
        # The wide draws the sleeve from below the joint (SHOULDER + CAP_DROP); measure what is drawn.
        top=SHOULDER+shots.CAP_DROP if cam is WIDE else SHOULDER
        e,w,s=(np.array(cam.project(p)) for p in (el,wrist,top))
        if last and last[0] is cam:
            de,dw=np.linalg.norm(e-last[1]),np.linalg.norm(w-last[2])
            assert de<=dw+6,(t,de,dw)
            upper=np.linalg.norm(e-s)
            assert abs(upper-last[3])<=6,(t,upper,last[3])
            worst=max(worst,de-dw)
        last=(cam,e,w,np.linalg.norm(e-s))
    return worst


def face_gap():
    """The wide sleeve stays off her cheek and jaw from the first wide drawing to the cut."""
    from PIL import Image
    from scipy import ndimage
    plan=json.loads(Path(shots.__file__).with_name('episode.json').read_text())
    s=(WIDE.project(HEAD+[0.08,0,0])[0]-WIDE.project(HEAD-[0.08,0,0])[0])/150
    hx,hy=WIDE.project(HEAD)
    shoulder_y=int(hy-64*s+174*s)
    worst=1e9
    for t in range(-140,-110):
        frame=np.asarray(shots.paint(plan,SimpleNamespace(n=t+195,dt=t),None,False))
        base,rim,wrist,el,g,f=arm_world(t)
        alone=shots.Brush(Image.new('L',(480,270)))
        shots.limb(alone,[(SHOULDER+shots.CAP_DROP,.1),(el,.092),(wrist,.072)])
        sleeve=np.asarray(alone.image)>0
        face=np.isin(frame,list(SKIN))&~sleeve
        face[shoulder_y:]=False       # face and neck only; the hand is below her shoulder line
        gap=ndimage.distance_transform_edt(~face)[sleeve].min()
        assert gap>=12,(t,gap)
        worst=min(worst,gap)
    return worst


def cuffs():
    """The drawn sleeve end sits on the rig's wrist through the whole reach, in all three cameras."""
    plan=json.loads(Path(shots.__file__).with_name('episode.json').read_text())
    worst=0
    for t in range(-140,-77):
        base,rim,wrist,elbow,g,f=arm_world(t)
        # Insert: where far() draws the sleeve end, lift and load included.
        x,y,*_=pose(t)
        drawn=(x+shots.WRIST_PX[0],y-50+shots.WRIST_PX[1]+round(f*.3)-54*(1-g))
        if t>=-112:          # before that the hand is still by her side, out of the insert's view
            err=np.hypot(*(np.array(INSERT.project(wrist))-drawn))
            assert err<1.5,(t,err)      # the rise is vertical; the tilted insert sees it drift up to ~1 px sideways
            worst=max(worst,err)
        # Wide and side: sleeve just before the wrist, skin just after it, along the forearm.
        cam=WIDE if t<-110 else SIDE if t<-78 else None
        if cam is None:
            continue
        frame=shots.paint(plan,SimpleNamespace(n=t+195,dt=t),None,False)
        w,e=np.array(cam.project(wrist)),np.array(cam.project(elbow))
        d=(w-e)/np.linalg.norm(w-e)
        reach=3 if cam is WIDE else 6
        assert frame.getpixel(tuple(map(round,w-reach*d))) in SLEEVE,(t,'sleeve')
        assert frame.getpixel(tuple(map(round,w+reach*d))) in SKIN,(t,'skin')
    return worst


def lifts():
    """Both lifts are heights in every camera, and in the side view the fingers and the opposing thumb stay
    on the knob from the first grip through the second lift."""
    assert all(shots.block_world(t)[1]==0 for t in (-100,-79,0,20,34))
    assert max(shots.block_world(t)[1] for t in range(-79,0))>.05
    assert max(shots.block_world(t)[1] for t in range(34,86))>.08
    from PIL import Image
    # The high lifts leave the side frame, so look through the same camera on a taller, wider canvas.
    tall=shots.Camera(SIDE.pos,SIDE.pos+SIDE.fwd,SIDE.f,cx=440,cy=535)
    held=[]
    try:
        shots.SIDE=tall
        for t in range(-86,86,3):
            b=shots.Brush(Image.new('L',(880,870)))
            shots.side(b,t)
            base=shots.block_world(t)
            k=np.linalg.norm(tall.pos-shots.block_world(-90))/np.linalg.norm(tall.pos-base)
            x,y=tall.project(base+[0,.091,-.04])
            probes=[(x-18*k,y+34*k),(x+45*k,y+27*k)]
            if not all(0<=u<880 and 0<=v<870 for u,v in probes):
                continue
            assert b.image.getpixel(tuple(map(round,probes[0]))) in (60,69),(t,'fingertip')
            assert b.image.getpixel(tuple(map(round,probes[1]))) in (60,69),(t,'thumb')
            held.append(t)
    finally:
        shots.SIDE=SIDE
    # Both lifts are covered while the block is in the air, not only at rest.
    first=[t for t in held if -79<t<0 and shots.block_world(t)[1]>.02]
    second=[t for t in held if 34<t and shots.block_world(t)[1]>.02]
    assert len(first)>=15 and len(second)>=12,(first,second)
    return len(held)


def ink_test():
    """Check contact gating and stationary registration, independent of block occlusion."""
    from PIL import Image
    for camera in (INSERT,WIDE,SIDE):
        def layer(t):
            b=shots.Brush(Image.new('L',(520,360),69))
            shots.impressions(b,camera,t)
            return np.asarray(b.image)
        assert not np.isin(layer(-80),[26,27,28,29]).any()
        assert (layer(-79)==26).any()
        assert not (layer(-1)==27).any()
        printed=layer(0)==27
        assert printed.sum()>10
        for t in (34,46,65,85):
            assert np.array_equal(printed,layer(t)==27),(camera,t)
        for x,y in [(211,182),(315,164),(347,179)]:
            u,v=map(round,camera.project(INSERT.table(x,y,.002)))
            assert printed[v,u],(camera,u,v)
        # The darkest contact band disappears as the block rises.
        assert (layer(0)==15).any() and not (layer(65)==15).any()
    print('PASS wet rim, print at contact and fixed wing tips in all three cameras')


if __name__=='__main__':
    main()

"""First Print wide, side and insert share one table. Run python3 -m pbs.rig_test."""
import json
import math
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from episodes.first_print import shots
from episodes.first_print.shots import INSERT, WIDE, SIDE, SHOULDER, HEAD, arm_world, pose


def main():
    for t in range(-130,-77):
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
    # The pre-cut stare has two long exposures. Both impacts run on ones.
    time=lambda t: shots.drawing_time(t,plan)
    assert {time(t) for t in range(-150,-130)}=={-150,-140}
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
          'deg, shoulder gap',round(gap,1),'px')


if __name__=='__main__':
    main()

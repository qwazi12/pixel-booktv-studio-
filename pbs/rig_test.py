"""First Print wide shot and insert share one table. Run python3 -m pbs.rig_test."""
import math
from types import SimpleNamespace

import numpy as np

from episodes.first_print import shots
from episodes.first_print.shots import INSERT, WIDE, SHOULDER, HEAD, arm_world, pose


def main():
    for t in range(-130,-86,2):
        base,rim,wrist,elbow,g,f=arm_world(t)
        # The prop: the insert pose round-trips through the table to under a pixel.
        x,y,*_=pose(t)
        assert np.hypot(*(np.array(INSERT.project(base))-(x,y)))<1
        # The arm keeps its bone lengths and the elbow stays below the shoulder.
        assert abs(np.linalg.norm(elbow-SHOULDER)-shots.UPPER)<1e-6
        assert np.linalg.norm(wrist-elbow)<=shots.FOREARM+1e-6
        assert elbow[1]<SHOULDER[1]
    # At the cut the insert's drawn sleeve and the rig's forearm agree within 10 degrees.
    base,rim,wrist,elbow,*_=arm_world(-88)
    w,e=INSERT.project(wrist),INSERT.project(elbow)
    rig=math.degrees(math.atan2(e[1]-w[1],e[0]-w[0]))
    drawn=math.degrees(math.atan2(shots.INSERT_FOREARM[1],shots.INSERT_FOREARM[0]))
    assert abs(rig-drawn)<=10,(rig,drawn)
    # The wide shot draws the block where WIDE sees the shared point, and the cut lands on the insert.
    wide=shots.paint({'drawing_hz':15},SimpleNamespace(n=107,dt=-88),None,False)
    insert=shots.paint({'drawing_hz':15},SimpleNamespace(n=108,dt=-87),None,False)
    bx,by=WIDE.project(base+[0,0.02,0])
    assert wide.getpixel((round(bx),round(by))) in (21,22),wide.getpixel((round(bx),round(by)))
    x,y,*_=pose(-87)
    assert insert.getpixel((x-60,y-5))==26    # the rubber strip of the same block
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

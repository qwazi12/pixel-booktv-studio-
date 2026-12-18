"""Run python3 -m pbs.note_test. Folded note: two hands, occlusion order, a glance before the reveal, paper sync."""
import json
import subprocess as sp
from pathlib import Path
import numpy as np
import soundfile as sf
from PIL import Image
from scipy.signal import correlate
from episodes.folded_note import shots
from episodes.folded_note.shots import Pen, scene, angle, face_params, opener, steady
from pbs.acting import drawing_time
from pbs.shot_test import build
from pbs.shot_audio import levels

PLAN=json.loads(Path(shots.__file__).with_name('episode.json').read_text())


def drawn(t):
    b=Pen(Image.new('L',(480,270)))
    scene(b,t)
    return np.asarray(b.image)


def pads(a,x0,x1,colour):
    return int((a[150:262,x0:x1]==colour).sum())


def contact_and_occlusion():
    """The steadying fingertips flatten onto the paper exactly at PRESS and stay down through the reveal.
    While the opening hand holds the flap, its thumb (outer face) is in front of the paper and its index
    (inner face) behind it until the flap turns its inner face to camera; then the order swaps."""
    seen=set()
    for t in sorted({drawing_time(d,PLAN) for d in range(-180,120)}):
        a=drawn(t)
        left=pads(a,0,240,60)
        assert (left>=24)==(t>=shots.PRESS) and (left>0)==(t>=shots.PRESS),(t,left)
        wrist,index,thumb,holding=opener(t)
        if not holding:
            continue
        outer=angle(t)<180-shots.CAMERA
        x=round(index[0]); y=round(index[1])
        index_px=int((a[y-4:y+5,x-5:x+6]==61).sum())
        x=round(thumb[0]); y=round(thumb[1])
        thumb_px=int((a[y-4:y+5,x-5:x+6]==60).sum())
        # Near edge-on (within 8 degrees of the camera's line) the paper has no area to hide anything behind.
        if 0<angle(t)<180 and abs(angle(t)-(180-shots.CAMERA))>8:
            if outer:
                assert thumb_px>=8 and index_px<=3,(t,thumb_px,index_px)
                seen.add('thumb over')
            else:
                assert index_px>=8 and thumb_px<=3,(t,thumb_px,index_px)
                seen.add('index over')
        # Both pads stay on the flap edge they hold: within 9 px of the drawn grip point.
        g=np.array(shots.grip_point(t))
        assert np.linalg.norm(np.array(index)-g)<=9 and np.linalg.norm(np.array(thumb)-g)<=9,t
    assert seen=={'thumb over','index over'},seen
    return len(seen)


def glance():
    """Eyes stay on the note through the pinch and peek, lift to camera while the flap is held, and come back
    down before it falls; the face reacts only after the paper lands."""
    for t in range(shots.PINCH,shots.PEEK):
        assert face_params(t)['down']>=3,t
    up=[t for t in range(shots.PEEK,shots.GLANCE_END) if face_params(t)['down']<0]
    assert len(up)>=10 and angle(up[0])==angle(up[-1])==62,(up[:1],up[-1:])
    assert face_params(-2)['down']>=3
    assert face_params(-1)['react']==0 and face_params(-1)['smile']==0
    assert face_params(4)['react']==1 and face_params(32)['smile']==1
    # The rendered iris moves: compare the eye patch while reading and while glancing.
    eyes=lambda t: drawn(t)[50:90,200:280]
    assert (eyes(-50)!=eyes(-26)).sum()>=40
    return len(up)


def eye_contact():
    """Check the actual eye pigment against the lids, including partial blinks."""
    for t in range(-186,120):
        f=face_params(t)
        y=shots.EYE_Y+round(f['lift'])+round(f['down']/2)
        h=round(10*(1+.25*f['react'])*(1-f['shut']))
        lower=round(h*(1-.75*(.1+.35*f['smile'])))
        a=drawn(t)
        for x in (218,262):
            cheek=a[y+lower+1:y+18,x-13:x+14]
            assert not np.isin(cheek,[6,36,45]).any(),(t,x,lower)
    # Read the nose tip from the drawing. It follows each eye shift on
    # the actual two-frame exposure grid, then returns to centre.
    def nose(t):
        a=drawn(t)[95:99,226:255]
        return int(np.where(a==48)[1].max())+226
    tip=[nose(t) for t in range(0,58,2)]
    assert tip[4]==tip[6]<tip[10]==tip[13],tip
    assert tip[13]>tip[18]==tip[19]<tip[27]==tip[0],tip
    assert max(abs(i-j) for i,j in zip(tip,tip[1:]))<=3,tip


def reaction():
    """After the landing she reads before she reacts: her eyes hold on the jar (left), jump to the heart
    (right), then to the writing (left), each a short move between holds; the smile starts only once her eyes
    reach the heart; one brow climbs higher than the other; the shoulders, raised through the held peek and
    glance, drop after the landing. Rendered too: the irises move between the holds and the brows differ."""
    f=face_params
    jar=[f(t)['look'] for t in range(0,10)]
    heart=[f(t)['look'] for t in range(12,23)]
    words=[f(t)['look'] for t in range(25,shots.SCAN_END)]
    assert max(jar)<=-1.5 and min(heart)>=2.5 and max(words)<=-3.5,(jar,heart,words)
    for a,b in [(9,12),(22,25)]:
        assert all(abs(f(t+1)['look']-f(t)['look'])>.5 for t in range(a,b)),(a,b)
    assert all(f(t)['smile']==0 for t in range(-180,shots.HEART_SEEN+1))
    assert f(32)['smile']==1
    left,right=f(6)['brows']
    assert left-right>=2.5,(left,right)
    assert f(-20)['shoulders']<=-2 and f(14)['shoulders']>=2
    # Rendered: iris pixels move between the jar and heart holds; the brows sit at different heights.
    eyes=lambda t: drawn(t)[50:90,200:280]
    assert (eyes(6)!=eyes(18)).sum()>=40
    a=drawn(6)[30:70,200:280]
    rows=[np.flatnonzero((a[:,c0:c1]==18).any(axis=1)).min() for c0,c1 in ((0,40),(40,80))]
    assert rows[1]-rows[0]>=2,rows
    return rows


def flap_reveal():
    """The ink inside is hidden until the flap passes upright, and fully shown once it lands."""
    heart=lambda t: int((drawn(t)[150:262]==99).sum())
    assert heart(-170)==heart(-50)==heart(-26)==0
    assert heart(0)>=60
    return heart(0)


def arm_and_insert():
    """Check elbow continuity, actual grip visibility and cut boundaries on both clocks."""
    from types import SimpleNamespace
    last={}
    peak=0
    for t in sorted({drawing_time(d,PLAN) for d in range(-186,120)}):
        for side,w in [(-1,steady(t)[0]),(1,opener(t)[0])]:
            shoulder=(240+64*side,124+round(face_params(t)['shoulders']))
            wrist=(w[0]+side*2,w[1]-6)
            e=shots.elbow_point(shoulder,side,wrist)
            assert (e[0]-shoulder[0])*side>0,t
            assert abs(np.linalg.norm(e-[*shoulder,0])-56)<1e-6
            assert abs(np.linalg.norm(e-[*wrist,52])-64)<1e-6
            if side in last:
                peak=max(peak,np.linalg.norm(e[:2]-last[side]))
            last[side]=e[:2]
    assert peak<7,peak
    for t in range(shots.CATCH_IN-1,shots.CATCH_OUT+1):
        frames=[np.asarray(shots.paint(PLAN,SimpleNamespace(dt=t,n=t+c),None,False))
                for c in (180,186)]
        assert np.array_equal(*frames)
        a=frames[0]
        if t in (shots.CATCH_IN-1,shots.CATCH_OUT):
            assert np.array_equal(a,drawn(drawing_time(t,PLAN)))
            continue
        pen=shots.DetailPen(Image.new('L',(480,270)))
        x,y=pen.pts(opener(t)[2])[0]
        pinch=a[y-10:y+11,x-10:x+11]
        assert (pinch==60).sum()>70 and (pinch==61).sum()<15,t
        assert not np.isin(a,[99,115]).any(),t
        # No chin arc above the hands, no fingertips clipped at the sides.
        y,x=np.where(np.isin(a,[48,57,58,60]))
        assert y.min()>=48 and x.min()>=12 and x.max()<468,(t,x.min(),x.max(),y.min())
        assert (x<120).any() and (x>360).any()
    assert shots.CATCH_OUT==shots.PEEK-4
    assert shots.CATCH_OUT>=shots.PINCH+2*shots.FINGER_LAG+9+3
    print('PASS projected elbow step',round(peak,2),'px, pinch visible through curl at both timings')


def planted_details():
    """Nail strokes must land entirely on skin before the hand is composited."""
    class CheckNails(Pen):
        count=0

        def line(self,c,*xy,w=1):
            if c in (56,60):
                (x,y),(end,row)=self.pts(xy)
                assert row==y and end>x
                assert all(self.image.getpixel((u,y))==57 for u in range(x,end+1)),(t,x,y)
                self.count+=1
            super().line(c,*xy,w=w)

    p=shots.PRESS
    assert steady(p-1)[0]==steady(p)[0]
    for t in range(-186,120):
        b=CheckNails(Image.new('L',(480,270)))
        shots.steady_hand(b,t)
        assert b.count==4
        a=np.asarray(b.image)
        assert (52 in a)==(t>=p),t
        if t>=p:
            for x,y in steady(t)[1]:
                assert 52 in a[round(y)+3:round(y)+7,round(x)-4:round(x)+7],t
    # Check visible highlights on both eyes on the actual two-frame holds.
    for t in range(48,62,2):
        assert face_params(t)['shut']==0
        for x in (218,262):
            assert 45 in drawn(t)[58:85,x-13:x+14],(t,x)


def steadying_pressure():
    """The steadying hand bears down harder while the other hand lifts and holds the flap, eases as it falls,
    takes the landing, then lets go to a light touch. The planted pads never move after PRESS. Rendered: the
    palm drops and the pads spread at full pressure (and the nail beds blanch), against the resting press just
    before the catch and the light touch after the release."""
    p=shots.pressure
    P,R=shots.PRESS,shots.PINCH
    rest,peak,light=R-4,shots.PEEK,shots.RELEASE+20
    assert abs(p(rest)-.35)<1e-9 and p(peak)==1 and p(light)<.2
    assert all(p(t)<=p(t+1) for t in range(R-2,shots.PINCH+6)),'braces as the flap is pulled'
    assert p(-2)<.8 and p(2)==1,'eases in the fall and takes the landing'
    tips=[steady(t)[1] for t in range(P,300-180)]
    assert all(t==tips[0] for t in tips),'pads planted'
    wrist=lambda t: steady(t)[0]
    assert wrist(peak)[1]-wrist(rest)[1]>=1.9 and wrist(peak)[1]-wrist(light)[1]>=1.9
    # Rendered where the hand is not behind the lifted flap: in the insert, the press as the thumb takes the
    # edge against the brace eight frames later; in the wide, the landing against the light touch after.
    def measure(a):
        return int((a==60).sum()),int(np.flatnonzero((a==57).any(axis=1)).min())
    insert=lambda t: np.asarray(_insert(t))[:,:240]
    wide=lambda t: drawn(t)[150:200,140:215]
    pairs=[(insert,shots.PINCH,shots.PINCH+8),(wide,shots.RELEASE+20,4)]
    out=[]
    for view,soft,hard in pairs:
        (ps,ts),(ph,th)=measure(view(soft)),measure(view(hard))
        assert ph>ps and th-ts>=2,(soft,hard,ps,ph,ts,th)
        out.append((ps,ph))
    return out


def free_fingers():
    """The middle, ring and little fingers open a little as the hand arrives, stay open until the thumb takes
    the edge, then fold one after another (FINGER_LAG frames apart) with an overshoot, and are tucked before
    the peek. After the landing they open in the same order. Collision: once tucked, through the whole hold,
    no free fingertip lands on the paper, the tips stay apart, and they keep clear of the index and thumb
    pads, so the pinch alone holds the paper in the air (until the flap is within 60 degrees of the table: then
    the hand lays it flat and the middle fingertip may rest on the opened note). Rendered: the three tips fold in the insert in order."""
    curl=shots.finger_curl
    lag=shots.FINGER_LAG
    assert lag>=2,lag
    P,R=shots.PINCH,shots.RELEASE
    for i in range(3):
        assert all(curl(t,i)<=0 for t in range(-200,P+1)),i
        assert min(curl(t,i) for t in range(P-10,P))<=-.3
        assert max(curl(t,i) for t in range(P,shots.PEEK))>1.05
        assert all(curl(t,i)>=.95 for t in range(P+2*lag+9,R+1))
    half=[[next(t for t in range(P,R) if curl(t,i)>=.5) for i in range(3)],
          [next(t for t in range(R,R+40) if curl(t,i)<.5) for i in range(3)]]
    for onsets in half:
        assert [b-a for a,b in zip(onsets,onsets[1:])]==[lag,lag],onsets
    # Paper under the hand, drawn without the opening hand.
    hand=shots.opening_hand
    tucked=sorted({drawing_time(d,PLAN) for d in range(P+2*lag+9,R)} & {t for t in range(P,R) if angle(t)<120})
    worst=99
    try:
        shots.opening_hand=lambda b,t,part: None
        for t in tucked:
            a=drawn(t)
            paper=np.isin(a,[70,17,64,65,115,99])
            wrist,index,thumb,holding=opener(t)
            tips=[shots.free_finger(wrist,i,curl(t,i))[2] for i in range(3)]
            for x,y in tips:
                x,y=round(x),round(y)
                assert not paper[y-2:y+3,x-2:x+3].any(),(t,x,y)
            for j,(x,y) in enumerate(tips):
                for u,v in tips[j+1:]+[index,thumb]:
                    worst=min(worst,np.hypot(x-u,y-v))
    finally:
        shots.opening_hand=hand
    assert worst>=4,worst
    # Follow the hand silhouette even once the nails turn out of view.
    crops=[np.asarray(_insert(t))[:,300:] for t in range(P,shots.CATCH_OUT)]
    masks=[np.isin(a,[48,57,58,59,60,61]) for a in crops]
    steps=[(a!=b).sum() for a,b in zip(masks,masks[1:])]
    assert sum(s>0 for s in steps)>=2*lag+6,steps
    nails=[int((a==58).sum()) for a in crops]
    assert nails[0]>120 and nails[0]>nails[4]>nails[6]>0,nails
    assert not any(nails[2*lag+4:]),nails
    # The nails reappear as the palm opens after release.
    assert (drawn(R+18)[:,300:]==58).sum()>12
    return len(tucked),round(worst,1)


def _insert(t):
    b=shots.DetailPen(Image.new('L',(480,270)))
    scene(b,t)
    return b.image


def check(shift):
    path=build('folded_note','flat',shift)
    def decode(*args):
        return sp.check_output(['ffmpeg','-v','error','-i',path,*args,'-'])
    frames=np.frombuffer(decode('-vf','scale=480:270:flags=area,format=gray','-f','rawvideo'),
                         np.uint8).reshape(300,270,480)
    contact=180+shift
    press=contact+shots.PRESS
    audio=np.frombuffer(decode('-ac','1','-ar','48000','-f','f32le'),np.float32)
    wave,rate=sf.read(path.parent/'foley.wav')
    assert rate==48000 and np.flatnonzero(wave[:,0])[0]==press*1600
    assert abs(len(audio)-480000)<1600
    # Picture changes on the same frames as the sound: pads settle, the flap lands.
    assert np.abs(frames[press].astype(int)-frames[press-1]).sum()>200
    assert np.abs(frames[contact].astype(int)-frames[contact-1]).sum()>2000
    for frame in (press,contact+shots.PINCH,contact):
        k=frame*1600
        lag=correlate(audio[k-800:k+4800],wave[k:k+4000].mean(axis=1),mode='valid').argmax()-800
        assert abs(lag)<48,(frame,lag)
        print(path.name,frame,'lag samples',lag)
    loud,peak=levels(path)
    print(path,loud,peak)
    assert abs(loud+14)<=.1 and peak<=-1.5
    return frames[press-16:contact+38].astype(float)


if __name__=='__main__':
    arm_and_insert()
    planted_details()
    contact_and_occlusion()
    up=glance()
    heart=flap_reveal()
    eye_contact()
    brow_rows=reaction()
    fingers=free_fingers()
    press=steadying_pressure()
    error=np.abs(check(0)-check(6)).mean()
    assert error<1,error
    print('PASS steadying pads at the press, thumb over and index under the flap then swapped, both on the edge; eyes up for',up,'frames with the flap held, reaction after landing; she reads jar, heart, writing before the smile, asymmetric brows (top rows',brow_rows,'), shoulders drop; ink hidden until the reveal,',heart,'px heart; free fingers fold in turn',shots.FINGER_LAG,'frames apart and stay off the paper over',fingers[0],'held drawings (closest tip',fingers[1],'px); steadying hand bears down while the flap is up and lets go after the landing (pad px rest/peak/light',press,'); three sync points at 0 and +6. Aligned error',error)

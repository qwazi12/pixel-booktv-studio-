"""Run python3 -m pbs.stamp_test. Stamp press: does Folded Note's planted contact and eye timing transfer to a
second action in a different framing? Pads and stamp stay put once down, the eyes lead the hand, the look up
comes only after the stamp is down and the hand is away, no blink while she looks up, picture and sound in sync
at 0 and +6."""
import json
import subprocess as sp
from pathlib import Path
import numpy as np
import soundfile as sf
from PIL import Image
from scipy.signal import correlate
from episodes.stamp_press import shots
from pbs.acting import drawing_time
from pbs.shot_test import build
from pbs.shot_audio import levels

PLAN=json.loads(Path(shots.__file__).with_name('episode.json').read_text())


def drawn(t):
    b=shots.Pen(Image.new('L',(480,270)))
    shots.scene(b,t)
    return np.asarray(b.image)


def held(t):
    return drawing_time(t,PLAN)


def planted():
    """Steadying pads and the stamp never move once they are down, on every held drawing."""
    rest=shots.steady(shots.PRESS)[1]
    for d in range(shots.PRESS,121):
        t=held(d)
        if t<shots.PRESS:
            continue
        assert shots.steady(t)[1]==rest,(d,t)
        if t>=0:
            assert shots.stamp_path(t)==shots.CORNER,(d,t)
    # The stamp hand's thumb is on the stamp from contact to the end of the rub and moves only sideways.
    for t in range(0,shots.AWAY):
        thumb=shots.stamp_hand(t)[1]
        assert abs(thumb[1]-(shots.CORNER[1]-1))<1e-9 and abs(thumb[0]-shots.CORNER[0])<=5,(t,thumb)
    # Pixels: once the hand has left, the stamp is identical in every held drawing to the end.
    x,y=shots.CORNER
    crops=[drawn(held(d))[y-16:y+17,x-14:x+15] for d in range(shots.AWAY+22,120)]
    assert all((c==crops[0]).all() for c in crops)
    # The steadying pads keep their outline while the pressure changes.
    p=[shots.pressure(t) for t in (shots.PRESS+4,0,shots.AWAY+20)]
    assert p[0]==.35 and p[1]==1 and p[2]<.2,p
    return len(crops)


def eyes_lead():
    """While the stamp travels the eyes point where the stamp will be LEAD frames later. Measured as the frame
    each crosses half its carry travel, from the face's own iris offset, not from the gaze target."""
    def half(values):
        a,b=values[0],values[-1]
        return next(i for i,v in enumerate(values) if (v-a)*(b-a)>=(b-a)**2/2)
    frames=list(range(shots.LIFT,shots.CARRY_END+1))
    eye=[shots.face_params(t)['down'] for t in frames]
    hand=[shots.aim(shots.stamp_path(t))[1] for t in frames]
    lead=half(hand)-half(eye)
    assert lead==shots.LEAD and lead>=2,(lead,eye,hand)
    # She watches the steadying hand land, then her eyes go to the stamp before her hand picks it up.
    assert shots.face_params(shots.PRESS+4)['look']==-5
    jump=next(t for t in range(shots.PRESS,shots.LIFT) if shots.face_params(t)['look']>0)
    assert shots.PRESS<jump<=shots.LIFT-8,jump
    return lead


def visible_tracking():
    """Measure each pupil on exposed drawings, excluding hair and eyebrows."""
    from pbs.face import aim
    framing=dict(origin=(120,80),pixels_per_step=(4,8),x_limits=(-3,3),y_limits=(-2,4))
    assert aim((126,72),**framing)==(1.5,-1)
    assert aim((-50,300),**framing)==(-3,4)
    for bad in (dict(pixels_per_step=(0,1)),dict(y_limits=(3,1))):
        try:
            aim((120,80),**(framing|bad))
        except ValueError:
            continue
        raise AssertionError(bad)

    def pupils(t):
        a=drawn(held(t))
        centers=[]
        for x in (shots.HEAD[0]-26,shots.HEAD[0]+26):
            yy,xx=np.where(a[80:103,x-12:x+12]==36)
            assert len(yy)>=20,(t,x,len(yy))
            centers.append((xx.mean(),yy.mean()))
        return np.array(centers)

    acquisition=np.array([pupils(t)[:,0] for t in range(shots.PRESS+6,shots.PRESS+13,2)])
    steps=np.diff(acquisition,axis=0)
    assert np.all((steps>0)&(steps<6)),steps
    rows=np.array([pupils(t)[:,1] for t in range(shots.LIFT,shots.CARRY_END+1,2)])
    assert np.all(rows[0]-rows.min(axis=0)>3),rows
    assert np.all(rows[-1]-rows.min(axis=0)>1),rows
    assert np.all(abs(pupils(shots.GLANCE-2)-pupils(shots.GLANCE))<.1)
    assert np.all(abs(pupils(shots.GLANCE_END+12)-pupils(shots.GLANCE))<.5)


def look_up():
    """She looks up only after the stamp is down and the hand has let go, holds, and goes back to the stamp. No
    blink starts while her eyes are on the lens; a blink covers the turn back down."""
    up=[t for t in range(-150,120) if shots.face_params(t)['down']<0]
    assert up and up[0]>shots.AWAY and up[0]>shots.RUB_END,up[:3]
    assert all(shots.stamp_path(t)==shots.CORNER for t in up)
    assert all(shots.face_params(t)['shut']==0 for t in up),[t for t in up if shots.face_params(t)['shut']>0]
    assert max(shots.face_params(t)['shut'] for t in range(shots.GLANCE_END-3,shots.GLANCE_END+6))==1
    # Concentration while the stamp goes down, a smile only once she looks up.
    assert shots.face_params(-10)['focus']==1 and shots.face_params(-10)['smile']==0
    assert shots.face_params(shots.GLANCE+14)['smile']==1
    # Rendered: the eyes are lifted at the glance and down on the stamp before and after.
    def eye_row(t):
        # Pupil height inside each eye, relative to the head as drawn (the head itself rises at the glance).
        f=shots.face_params(t)
        hx,hy=shots.HEAD[0],shots.HEAD[1]+round(f['lift'])+round(f['down']/2)
        a=drawn(t)
        rows=[np.argwhere(a[hy-16:hy+8,x-17:x+17]==36)[:,0] for x in (hx-26,hx+26)]
        return float(np.concatenate(rows).mean())
    rows=[eye_row(t) for t in (shots.GLANCE-8,shots.GLANCE+10,shots.GLANCE_END+12)]
    # Lower lids relax on return even though the mouth keeps its smile.
    assert rows[1]<rows[0]-3 and rows[1]<rows[2]-3,rows
    return len(up),rows


def check(shift):
    path=build('stamp_press','flat',shift)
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
    # Picture changes on the same frames as the sound: pads settle, the stamp goes down.
    assert np.abs(frames[press].astype(int)-frames[press-1]).sum()>200
    assert np.abs(frames[contact].astype(int)-frames[contact-1]).sum()>200
    for frame in (press,contact,*(contact+r for r in shots.REVERSALS)):
        k=frame*1600
        lag=correlate(audio[k-800:k+4800],wave[k:k+4000].mean(axis=1),mode='valid').argmax()-800
        assert abs(lag)<48,(frame,lag)
        print(path.name,frame,'lag samples',lag)
    loud,peak=levels(path)
    print(path,loud,peak)
    assert abs(loud+14)<=.1 and peak<=-1.5
    return frames[press-16:contact+60].astype(float)


def sleeve_and_fist():
    """The shirt stays put while the seam travels. The fingers close as a group."""
    shirt=None
    for t in sorted({held(d) for d in range(-186,120)}):
        b=shots.Pen(Image.new('L',(480,270)))
        shots.girl(b,t)
        patch=np.asarray(b.image)[134:168,234:305]
        if shirt is None:
            shirt=patch
        assert np.array_equal(patch,shirt),t
        w=shots.stamp_hand(t)[0]
        x,y=shots.shoulder(1,(w[0]+4,w[1]-6))
        a=drawn(t)
        cap=a[round(y)-10:round(y),round(x)-9:round(x)+7]
        assert (cap==84).sum()>=8,t
        fingers=shots.grip_fingers(t)[1:]
        heights=[tip[1] for _,_,tip,_ in fingers]
        assert heights[0]-heights[-1]>=4,t
        for _,joint,tip,_ in fingers:
            if shots.RUB<=t<=shots.RUB_END:
                assert tip[1]<=joint[1],t
        # The outer knuckles share one unbroken skin silhouette.
        x0,y0=map(round,fingers[0][1])
        x1,y1=map(round,fingers[-1][1])
        for x in range(x0,x1+1):
            y=round(y0+(y1-y0)*(x-x0)/(x1-x0))
            assert a[y,x] in shots.SKIN,(t,x,y)


def reach_and_grip():
    """Both arms keep a visible elbow bend on every held drawing: a long reach brings the shoulder forward
    instead of straightening the arm. During the rub the index pad holds still beside the stamp while the
    thumb works, and the curled fingertips rock against the thumb."""
    limit=shots.MAX_BEND+.5
    worst=0
    for d in range(-180,121):
        t=held(d)
        w=shots.stamp_hand(t)[0]
        s=shots.steady(t)[0]
        stamp=shots.bend(1,(w[0]+4,w[1]-6))
        steady=shots.bend(-1,(s[0]-4,s[1]-6))
        assert stamp<=limit and steady<=limit,(d,stamp,steady)
        give=np.hypot(*np.subtract(shots.shoulder(1,(w[0]+4,w[1]-6)),shots.SHOULDERS[1]))
        assert give<=shots.SHOULDER_GIVE+1e-9,(d,give)
        worst=max(worst,stamp)
    # The shoulder does real work at rest and stays home for the press.
    w=shots.stamp_hand(-150)[0]
    assert np.hypot(*np.subtract(shots.shoulder(1,(w[0]+4,w[1]-6)),shots.SHOULDERS[1]))>5
    w=shots.stamp_hand(0)[0]
    assert shots.shoulder(1,(w[0]+4,w[1]-6))==tuple(map(float,shots.SHOULDERS[1]))
    # Rub: index pad fixed and on the paper beside the stamp, thumb travels, fingertips counter it.
    rub=range(shots.RUB,shots.RUB_END)
    index=[shots.stamp_hand(t)[2] for t in rub]
    assert all(i==index[0] for i in index) and index[0][0]>shots.CORNER[0]+12,index[0]
    thumb=np.array([shots.stamp_hand(t)[1][0] for t in rub])
    tips=np.array([shots.grip_fingers(t)[1][2][0] for t in rub])
    assert np.ptp(thumb)>=8 and np.ptp(tips)>=3,(np.ptp(thumb),np.ptp(tips))
    assert np.corrcoef(np.diff(thumb),np.diff(tips))[0,1]<-.9
    assert shots.grip_fingers(0)[0][3] and not shots.grip_fingers(shots.AWAY+4)[0][3]
    # Rendered: the index pad shows on the paper beside the stamp, and the hand changes across the rub.
    x,y=index[0]
    a=drawn(held(shots.RUB+4))
    assert (a[round(y)-2:round(y)+3,round(x)-2:round(x)+3]==60).sum()>=6
    hands=[drawn(held(t))[175:245,320:420] for t in (shots.RUB+4,shots.RUB+10)]
    assert (hands[0]!=hands[1]).sum()>40
    return round(worst,1),round(float(np.ptp(tips)),1)


def painted(d):
    from types import SimpleNamespace
    return np.asarray(shots.paint(PLAN,SimpleNamespace(dt=d,n=d+180),None,False))


def rub_insert():
    """Cut on placement, let the viewer find the grip, then return wide before release."""
    assert shots.INSERT_IN==0 and shots.RUB-shots.INSERT_IN>=6
    assert shots.RUB_END<shots.INSERT_OUT<=shots.AWAY<shots.GLANCE
    for d in (shots.INSERT_IN-1,shots.INSERT_OUT,shots.GLANCE+10):
        assert (painted(d)==drawn(held(d))).all(),d
    frames=list(range(shots.INSERT_IN,shots.INSERT_OUT))
    assert all((painted(d)!=drawn(held(d))).any() for d in frames)
    # Cuts are real: most of the picture changes on the frame in and the frame out.
    for a,b in ((shots.INSERT_IN-1,shots.INSERT_IN),(shots.INSERT_OUT-1,shots.INSERT_OUT)):
        assert (painted(a)!=painted(b)).mean()>.5,(a,b)
    pen=shots.DetailPen(Image.new('L',(480,270)))
    def where(p):
        return np.array(pen.pts(p))[0]
    # Thumb travel at insert scale, between the reversals, and the index pad fixed on screen.
    thumbs=[where(shots.stamp_hand(r)[1])[0] for r in shots.REVERSALS]
    assert abs(thumbs[1]-thumbs[0])>=25 and abs(thumbs[2]-thumbs[1])>=20,thumbs
    index={tuple(where(shots.stamp_hand(d)[2])) for d in frames}
    assert len(index)==1
    x,y=index.pop()
    assert 0<x<480 and 0<y<270
    a=painted(shots.REVERSALS[1])
    assert (a[y-5:y+6,x-5:x+6]==60).sum()>=30
    # The stamp stays in the same place for the whole insert (only the thumb moves over it).
    sx,sy=where(shots.CORNER)
    bottom=[painted(d)[sy+36:sy+46,sx-40:sx+30] for d in frames]
    assert all((c==bottom[0]).all() for c in bottom)
    return len(frames),round(float(thumbs[1]-thumbs[0]))


def rub_sound():
    """The rub texture follows the thumb on its own, apart from the press tap and the placement hit: friction
    level tracks thumb speed and falls to near silence at each reversal, and a catch starts on each reversal
    frame to the sample."""
    rng=np.random.default_rng(3)
    friction,ticks=shots.rub_texture(rng)
    per=1600
    frames=np.arange(shots.RUB,shots.RUB_END)
    level=np.sqrt([np.mean(friction[i*per:(i+1)*per]**2) for i in range(len(frames))])
    # Mean speed over the same frame the level is measured on.
    speed=np.abs([shots.rub_offset(f+1-1e-9)-shots.rub_offset(f) for f in frames])
    assert np.corrcoef(level,speed)[0,1]>.9,np.corrcoef(level,speed)
    for r in shots.REVERSALS:
        i=(r-shots.RUB)*per
        # The thumb stops: friction in the 3 ms around the reversal is far below the stroke's peak.
        assert np.sqrt(np.mean(friction[i-80:i+80]**2))<.15*level.max(),r
        onset=np.flatnonzero(np.abs(ticks)>1e-6)
        assert i in onset and not np.any((onset>i-per)&(onset<i)),r
        # The catch is a tapered noise burst, without a dominant pitch.
        burst=ticks[i:i+per]
        power=abs(np.fft.rfft(burst))**2
        assert power.max()/power.sum()<.15,r
        assert power[52:62].sum()/power.sum()<.30,r
        assert np.max(abs(burst[:12]))<.4*np.max(abs(burst)),r
        assert np.max(abs(burst[1400:]))==0,r
    # Placement independence: the texture starts RUB frames after contact, fades in from the thumb at rest,
    # and has no catch before the first reversal.
    assert shots.RUB>=6 and level[0]<.5*level.max() and ticks[:per*(shots.REVERSALS[0]-shots.RUB)].max()==0
    return round(float(np.corrcoef(level,speed)[0,1]),3)


def face_release():
    """Focus to smile changes over many frames, one side first, and the line-up blink sits in the hold. The mouth
    corners never jump more than 2 px a frame; the screen-right corner and brow lead; the blink opens and closes
    during the slow line-up over the corner, after the carry and before the final settle and the move down."""
    span=range(shots.RUB_END,shots.GLANCE+18)
    lines=[shots.mouth_line(shots.face_params(t)) for t in span]
    steps=[max(abs(a-b) for a,b in zip(p,q)) for p,q in zip(lines,lines[1:])]
    assert max(steps)<=2,max(steps)
    assert len({tuple(l) for l in lines})>=8,len({tuple(l) for l in lines})
    f=shots.face_params(shots.GLANCE+6)
    left,right=shots.mouth_line(f)[1],shots.mouth_line(f)[7]
    assert f['smile_lead']-f['smile']>=.3 and right<=shots.MOUTH_SMILE[7]+3 and left>shots.MOUTH_SMILE[1]-4,(left,right)
    # Rendered: the two halves of the mouth differ at the crooked frame and match at rest either side.
    def mouth_rows(t):
        f=shots.face_params(t)
        hx,hy=shots.HEAD[0],shots.HEAD[1]+round(f['lift'])+round(f['down']/2)
        a=drawn(t)[hy+28:hy+46,hx-18:hx+20]==48
        return [np.flatnonzero(a[:,c]).mean() for c in (2,35) if a[:,c].any()]
    crooked=mouth_rows(shots.GLANCE+6)
    assert len(crooked)==2 and crooked[0]-crooked[1]>=2,crooked
    blink=[t for t in range(shots.CARRY_END,shots.DOWN) if shots.face_params(t)['shut']>0]
    assert blink and shots.face_params(blink[0]+3)['shut']==1
    assert blink[0]>shots.CARRY_END
    # The blink covers only the slow line-up drift (under 1 px a frame, no eye move), and ends before the final
    # settle onto the corner and the move down.
    path=[np.array(shots.stamp_path(t)) for t in range(blink[0],blink[-1]+2)]
    assert max(np.linalg.norm(q-p) for p,q in zip(path,path[1:]))<1
    assert max(shots.face_params(t)['look'] for t in blink)-min(shots.face_params(t)['look'] for t in blink)<.5
    settle=next(t for t in range(-20,shots.DOWN) if shots.stamp_path(t+1)!=shots.stamp_path(t))
    assert blink[-1]<settle,(blink,settle)
    return len({tuple(l) for l in lines}),blink[0]


if __name__=='__main__':
    sleeve_and_fist()
    held_frames=planted()
    visible_tracking()
    lead=eyes_lead()
    worst,rock=reach_and_grip()
    cut,travel=rub_insert()
    drawings,lineup=face_release()
    follow=rub_sound()
    up,rows=look_up()
    error=np.abs(check(0)-check(6)).mean()
    assert error<1,error
    print('PASS steadying pads and stamp planted once down (stamp identical over',held_frames,'frames after the hand leaves); eyes lead the stamp by',lead,'frames; look up for',up,'frames only after the stamp is down and the hand away, no blink on the lens, blink on the turn back (eye rows',[round(r,1) for r in rows],'); elbows never straighter than',worst,'degrees with the shoulder coming forward on the long reach, index braced through the rub while the fingertips rock',rock,'px against the thumb; rub in a',cut,'frame insert with',travel,'px of thumb travel, friction follows thumb speed (r',follow,') and a catch on each reversal; focus lets go to a crooked then full smile over',drawings,'mouth drawings, screen-right side first, line-up blink at',lineup,'; sync at press, contact and the three reversals at 0 and +6. Aligned error',error)

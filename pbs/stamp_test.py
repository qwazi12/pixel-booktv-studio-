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
    for frame in (press,contact):
        k=frame*1600
        lag=correlate(audio[k-800:k+4800],wave[k:k+4000].mean(axis=1),mode='valid').argmax()-800
        assert abs(lag)<48,(frame,lag)
        print(path.name,frame,'lag samples',lag)
    loud,peak=levels(path)
    print(path,loud,peak)
    assert abs(loud+14)<=.1 and peak<=-1.5
    return frames[press-16:contact+60].astype(float)


if __name__=='__main__':
    held_frames=planted()
    visible_tracking()
    lead=eyes_lead()
    up,rows=look_up()
    error=np.abs(check(0)-check(6)).mean()
    assert error<1,error
    print('PASS steadying pads and stamp planted once down (stamp identical over',held_frames,'frames after the hand leaves); eyes lead the stamp by',lead,'frames; look up for',up,'frames only after the stamp is down and the hand away, no blink on the lens, blink on the turn back (eye rows',[round(r,1) for r in rows],'); two sync points at 0 and +6. Aligned error',error)

"""Run python3 -m pbs.lid_test. Check grip, glass separation and landing after AAC mux."""
import json
import subprocess as sp
from pathlib import Path
import numpy as np
import soundfile as sf
from PIL import Image
from scipy.signal import correlate
from episodes.jar_lift.shots import Pen, pickup, pose, fly_insert, fly_return, eyeline, head, glance, EYE_Y
from pbs.acting import drawing_time
from pbs.grip import joints, LID
from pbs.shot_test import build
from pbs.shot_audio import levels


def pads():
    for t in range(-70,9):
        x,y,palm,load,curls=pose(t)
        assert palm==1 and min(curls)==1
        b=Pen(Image.new('L',(480,270)))
        pickup(b,t)
        for i,c in enumerate(curls):
            dx,dy=joints(LID,i,c,load,palm=palm)[2]
            expected=61 if load>=4 and i<2 else 60
            assert b.image.getpixel((x+dx,y+dy))==expected,(t,i)
        assert b.image.getpixel((x+78,y+load-7))==60,t
    assert pose(-55)[1]==123 and pose(-54)[1]==122
    assert pose(-1)[1]<213 and pose(0)[1]==213
    released=Pen(Image.new('L',(480,270)))
    pickup(released,36)
    assert not np.isin(np.asarray(released.image)[203:243,272:419],[57,60,61]).any()
    assert pose(36)[:3]==(345,213,0) and max(pose(36)[4])==0


def thumb():
    """The opposing pad shows on the lid's right edge, wider once loaded and larger as the lid rises."""
    sizes={}
    for t in (-66,-40):
        x,y,palm,load,curls=pose(t)
        b=Pen(Image.new('L',(480,270)))
        pickup(b,t)
        a=np.asarray(b.image)
        # Skin to the right of the lid's rim, at and below the rim's height.
        region=a[y-4:y+40,x+72:x+102]
        sizes[t]=int(np.isin(region,[57,60]).sum())
        assert sizes[t]>=120,(t,sizes[t])
    assert sizes[-40]>sizes[-66],sizes
    return sizes


def pressure_test():
    """Measure the exposed pad, not the authored pressure curve."""
    widths={}
    for t in (-66,-54,-51,-40,3,10):
        x,y,*_=pose(t)
        b=Pen(Image.new('L',(480,270)))
        pickup(b,t)
        pad=np.asarray(b.image)[y-5:y+39,x+73:x+110]
        widths[t]=int(np.where(np.isin(pad,[48,57,60,61]))[1].max()+1)
        assert ((pad==61).sum()>=40)==(t in (-54,-51,3)),t
    assert widths[-54]==widths[-51]>widths[-66]
    assert widths[-40]<widths[-54] and widths[3]>widths[10]


def firefly():
    """One flight across the return cut: it leaves the insert through the top, still climbing left,
    and enters her close-up from the bottom on the same heading. Her eyes follow it a few frames late."""
    plan=json.loads(Path(__file__).parent.parent.joinpath('episodes/jar_lift/episode.json').read_text())
    times=sorted({drawing_time(t,plan) for t in range(-100,74)})
    out=[t for t in times if fly_insert(t)[1]<-8]
    assert out and out[0]<=times[-1],'firefly must leave the insert before the cut'
    (x0,y0),(x1,y1)=fly_insert(56),fly_insert(66)
    (u0,v0),(u1,v1)=fly_return(74),fly_return(84)
    assert v0>270 and 250>v1, 'it enters from below'
    assert (x1-x0)<0 and (y1-y0)<0 and (u1-u0)<0 and (v1-v0)<0, 'same heading on both sides of the cut'
    for t in range(80,136,4):
        look,down=eyeline(t)
        fx,fy=fly_return(t-3)
        hx,hy=head(t)
        assert (fx<hx-32)==(look<0),(t,look)
        if 111<=t<120:  # blink covers the highlight
            continue
        b=Pen(Image.new('L',(480,270)))
        glance(b,t)
        for offset in (-88,24):
            x,y=round(hx)+offset,round(hy)+EYE_Y
            socket=np.asarray(b.image)[y-15:y+16,x-25:x+26]
            # Highlight centre sits 2.5 px right and 1.5 px above the gaze point.
            dots=np.argwhere(socket==45)
            assert len(dots)>0,t
            dy,dx=dots.mean(axis=0)-[13.5,27.5]
            assert abs(dy-np.clip((fy-y)/15,-3,4))<.6,(t,dy)
            assert abs(dx-np.clip((fx-hx+32)/20,-8,4))<.6,(t,dx)


def check(shift):
    path=build('jar_lift','flat',shift)
    def decode(*args):
        return sp.check_output(['ffmpeg','-v','error','-i',path,*args,'-'])
    frames=np.frombuffer(decode('-vf','scale=480:270:flags=area,format=gray','-f','rawvideo'),
                         np.uint8).reshape(300,270,480)
    contact=165+shift
    lift=contact-54
    # Glass appears beneath the trailing rim. The brass edge settles on the bench.
    assert frames[lift-1,152,148]<70 and frames[lift,152,148]>120
    assert frames[contact-1,241,345]<60 and frames[contact,241,345]>70
    audio=np.frombuffer(decode('-ac','1','-ar','48000','-f','f32le'),np.float32)
    wave,rate=sf.read(path.parent/'foley.wav')
    assert rate==48000 and np.flatnonzero(wave[:,0])[0]==lift*1600
    assert abs(len(audio)-480000)<1600
    for frame in (lift,contact):
        k=frame*1600
        lag=correlate(audio[k-800:k+4800],wave[k:k+4000].mean(axis=1),mode='valid').argmax()-800
        assert abs(lag)<48,(frame,lag)
        print(path.name,frame,'lag samples',lag)
    loud,peak=levels(path)
    print(path,loud,peak)
    assert abs(loud+14)<=.1 and peak<=-1.5
    return frames[lift-16:contact+38].astype(float)


if __name__=='__main__':
    pads()
    sizes=thumb()
    pressure_test()
    firefly()
    error=np.abs(check(0)-check(6)).mean()
    assert error<1,error
    print('PASS four pads, thumb, compression, release, two sync points; opposing pad',sizes,'px; firefly one flight across the return cut with her eyes on it. Aligned error',error)

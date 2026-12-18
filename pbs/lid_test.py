"""Run python3 -m pbs.lid_test. Check grip, glass separation and landing after AAC mux."""
import subprocess as sp
import numpy as np
import soundfile as sf
from PIL import Image
from scipy.signal import correlate
from episodes.jar_lift.shots import Pen, pickup, pose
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
    error=np.abs(check(0)-check(6)).mean()
    assert error<1,error
    print('PASS four pads, thumb, compression, release, two sync points. Aligned error',error)

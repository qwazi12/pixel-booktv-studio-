"""Regression for First Print. Run with python3 -m pbs.acting_test."""
import json
import subprocess as sp
import numpy as np
import soundfile as sf
from scipy.signal import correlate
from PIL import Image
from episodes.first_print.shots import Brush, insert, pose
from pbs.acting import exposure, blink, track
from pbs.shot_test import build
from pbs.shot_audio import verify


def check(path, contact):
    streams = json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))['streams']
    video, audio = streams
    assert (video['width'],video['height'],video['nb_frames'],video['r_frame_rate']) == (1920,1080,'390','30/1')
    assert abs(float(audio['duration'])-13)<.025
    samples = np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',path,'-ac','1',
                                             '-ar','48000','-f','f32le','-']),np.float32)
    k = contact*1600
    foley, rate = sf.read(path.parent/'foley.wav')
    assert rate == 48000 and not foley[k-1600:k].any() and foley[k].any()
    lag = correlate(samples[k-2400:k+6400],foley[k:k+4000].mean(axis=1),mode='valid').argmax()-2400
    assert abs(lag)<48,lag
    raw = sp.check_output(['ffmpeg','-v','error','-i',path,'-vf',
                           'scale=480:270:flags=area,format=gray','-f','rawvideo','-'])
    frames = np.frombuffer(raw,np.uint8).reshape(390,270,480)
    # The inked base touches the paper only on contact. Test encoded pixels too.
    assert frames[contact-1,211,280]>140 and frames[contact,211,280]<100
    print(path, contact, 'lag samples',lag,verify(path))
    return frames[contact-109:contact+85].astype(float)


def main():
    assert [exposure(i,15) for i in range(-2,3)]==[-2,-2,0,0,2]
    assert blink(4,0)==1 and blink(8,0)==0
    assert track(4,(0,1),(6,1))==1
    for t in range(-86,87):
        x,y,g,_=pose(t)
        assert g==1 and y<=211
        if t<0:
            assert y<211
        if 0<=t<=34:
            assert (x,y)==(282,211)
        b=Brush(Image.new('L',(480,270)))
        insert(b,t)
        assert b.image.getpixel((x,y))==24
        ink=np.isin(np.asarray(b.image)[162:210,210:350],[27,28]).sum()
        if t<=34:
            assert not ink,(t,ink)
        if t>=55:
            assert ink>1100,(t,ink)
    first=check(build('first_print','flat',0),195)
    late=check(build('first_print','flat',6),201)
    err=np.mean(abs(first-late))
    assert err<1,err
    print('Aligned insert mean absolute luma error',round(err,4))


if __name__=='__main__':
    main()

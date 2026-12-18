"""Integration regression through the public CLI. Run python3 -m pbs.shot_test."""
from pathlib import Path
import subprocess as sp,sys,json
import numpy as np
import soundfile as sf
from scipy.signal import correlate

def build(name,mode,shift):
    cmd=[sys.executable,'-m','pbs','build','episodes/'+name,'--blocking',mode,'--contact-shift',str(shift)]
    result=sp.check_output(cmd,text=True)
    return Path(result.splitlines()[-1].split(' ',2)[-1] if 'cache hit' in result else result.splitlines()[-1][6:])

def verify(path):
    p=path.parent
    cfg=json.loads((p/'plan.json').read_text())
    event=cfg['action']['contact']
    streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))['streams']
    v,a=streams
    assert (v['width'],v['height'],v['nb_frames'],v['r_frame_rate'])==(1920,1080,'300','30/1')
    assert abs(float(a['duration'])-10)<.025
    audio=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',path,'-ac','1','-ar','48000','-f','f32le','-']),np.float32)
    k=event*1600
    foley=sf.read(p/'foley.wav')[0].mean(axis=1)
    assert np.flatnonzero(foley)[0]==k
    peak=correlate(audio[k-2400:k+6400],foley[k:k+4000],mode='valid').argmax()-2400
    assert abs(peak)<48,peak
    print(cfg['id'],event,'decoded lag samples',peak,json.loads((p/'done.json').read_text())['levels'])

if __name__=='__main__':
    road=build('salt_run','three',0)
    flat=build('salt_run','flat',0)
    first=build('lemon_ice','flat',0)
    late=build('lemon_ice','flat',6)
    for path in [road,flat,first,late]:verify(path)
    for left,right,stems in [(road,flat,['mix_raw']),(first,late,['music','ambience','dialogue'])]:
        for stem in stems:
            assert np.array_equal(*[sf.read(p.parent/(stem+'.wav'))[0] for p in [left,right]])
    def decoded(path):
        buf=sp.check_output(['ffmpeg','-v','error','-i',path,'-vf',
            'scale=480:270:flags=area,crop=145:118:166:14,format=gray','-f','rawvideo','-'])
        return np.frombuffer(buf,np.uint8).reshape(300,118,145).astype(float)
    a,b=decoded(first),decoded(late)
    shifted=np.mean(abs(a[74:165]-b[80:171]))
    fixed=np.mean(abs(a[74:165]-b[74:165]))
    assert shifted<fixed*.3
    print('decoded hand window mean error aligned vs unshifted',round(shifted,3),round(fixed,3))

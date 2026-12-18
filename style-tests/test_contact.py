"""Render and decode two complete native timelines. Run from style-tests."""
import json, subprocess as sp
from pathlib import Path
import numpy as np
import soundfile as sf
import scene
from sound import design

def probe(style, contact, target):
    scene.B["contact"]=contact
    path=target/str(contact)
    path.mkdir(parents=True,exist_ok=True)
    _,mix=next(design(style,path))
    sf.write(path/'audio.wav',mix,48000,subtype='FLOAT')
    dest=path/'proof.mkv'
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24',
         '-video_size','480x270','-framerate','30','-i','-','-i',path/'audio.wav',
         '-c:v','ffv1','-c:a','pcm_f32le',dest]
    colors=scene.palette(style)
    with sp.Popen(cmd,stdin=sp.PIPE) as enc:
        for i in range(450):
            enc.stdin.write(colors[scene.draw(style,i)[0]].tobytes())
    assert enc.returncode==0
    pts=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v',
        '-show_entries','frame=best_effort_timestamp_time','-of','json',dest]))['frames']
    assert all(abs(float(row['best_effort_timestamp_time'])-i/30)<.00051 for i,row in enumerate(pts))
    def raw(*args):
        return sp.check_output(['ffmpeg','-v','error','-i',dest,*args,'-'])
    video=np.frombuffer(raw('-pix_fmt','rgb24','-f','rawvideo'),np.uint8).reshape(450,270,480,3)
    audio=np.frombuffer(raw('-f','f32le'),np.float32).reshape(-1,2)
    assert np.array_equal(audio,mix.astype(np.float32))
    assert np.flatnonzero(sf.read(path/'foley.wav')[0][:,0])[0]==contact*1600
    return video,audio

if __name__=='__main__':
    out=Path('out/contact')
    style=json.loads(Path('styles/tuesday.json').read_text())
    # Lock camera for the pixel-exact action comparison.
    style['pan']=0
    start=scene.B['contact']
    a,x=probe(style,start,out)
    b,y=probe(style,start+6,out)
    assert np.array_equal(a[:75],b[:75]) and np.array_equal(a[135:],b[135:])
    assert np.array_equal(x[:start*1600],y[:start*1600]) and np.array_equal(x[135*1600:],y[135*1600:])
    for name,roi in {'hand':(slice(125,201),slice(154,280)),
                     'prop':(slice(65,165),slice(309,375)),
                     'sparks':(slice(48,114),slice(251,354))}.items():
        l=a[(slice(start-5,start+18),*roi)]
        r=b[(slice(start+1,start+24),*roi)]
        assert np.array_equal(l,r) and np.any(l!=r[0]),name
        print(name,'23 aligned decoded frames match at +6')
    for stem in ['music','ambience','moth']:
        assert (out/str(start)/(stem+'.wav')).read_bytes()==(out/str(start+6)/(stem+'.wav')).read_bytes()
    assert np.array_equal(sf.read(out/str(start)/'foley.wav')[0][172800:192000],
                          sf.read(out/str(start+6)/'foley.wav')[0][182400:201600])
    print('PASS: decoded picture, PCM and fixed beats')

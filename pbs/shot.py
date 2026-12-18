"""Opt-in local shot adapter. The existing PBS build path remains the default."""
import hashlib, json, os, subprocess as sp, time
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import soundfile as sf
from PIL import Image
from pbs.events import Action
from pbs.engine.palette_candidate import CANDIDATE
from pbs.stages import mux
from pbs.shot_audio import verify

ROOT = Path(__file__).resolve().parents[1]
SR = 48000

def validate(plan):
    action = Action(**{k:plan['action'][k] for k in ('contact','lead','settle')})
    if (plan['fps']!=30 or plan['bounds'][0]!=0 or plan['palette']!='candidate'
        or action.contact+action.settle >= plan['bounds'][1] or plan['camera']['hz']!=30):
        raise ValueError('unsupported clock, palette or action bounds')
    for track in ('sound','effects','light'):
        if plan[track]['anchor']!='contact':
            raise ValueError('unknown event anchor')
    return action

def project(camera, frames, mode):
    if mode=='three':
        module=Path(os.environ.get('PBS_THREE',ROOT/'build/three/package/build/three.cjs')).resolve()
        data=json.dumps(dict(lens_deg=camera['lens_deg'],frames=frames))
        return json.loads(sp.check_output(['node',ROOT/'pbs/blocking/camera.cjs',module],input=data.encode()))
    # Simple front-view painted perspective control without an orbital camera.
    out=[]
    lens=135/np.tan(np.deg2rad(camera['lens_deg']/2))
    for frame in frames:
        h,d=frame['height'],frame['distance']
        horizon=135-(h-.9)*lens/d
        out.append([(240+x*lens/(d-z),horizon+(h-y)*lens/(d-z)) if d-z>.15 else None
                    for x,y,z in frame['points']])
    return out

def sound(plan,action,folder,asset):
    count=plan['bounds'][1]*1600
    t=np.arange(count)/SR
    rng=np.random.default_rng(135)
    cfg=plan['sound']
    stems={k:np.zeros((count,2)) for k in ['dialogue','foley','music','ambience']}
    for ch in range(2):
        drift=np.interp(t,np.arange(0,t[-1]+.001,.001),rng.normal(size=int(t[-1]*1000)+2))
        stems['ambience'][:,ch]=cfg['bed']*drift*(.6+.2*np.sin(2*t+ch))
    for j,ratio in enumerate([1,1.5,2,2.5,3,2,1.5]):
        x=np.maximum(0,t-j*1.32)
        v=.08*np.sin(2*np.pi*x*cfg['note']*ratio)*np.exp(-1.45*x)*(1-np.exp(-9*x))
        stems['music']+=v[:,None]*np.array([1,.8] if j%2 else [.8,1])
    k=action.sample()
    x=np.arange(count-k)/SR
    hit=.22*np.exp(-38*x)*rng.normal(size=len(x))+.32*np.exp(-9*x)*np.sin(2*np.pi*x*cfg['hz'])
    stems['foley'][k:]+=hit[:,None]
    asset.sound(stems,t,x,k,rng)
    fade=np.minimum(1,t*5)*np.minimum(1,(t[-1]-t)*4)
    for name,a in stems.items():
        a*=fade[:,None]
        sf.write(folder/(name+'.wav'),a,SR,subtype='FLOAT')
    sf.write(folder/'mix_raw.wav',sum(stems.values()),SR,subtype='FLOAT')

def build(ep,mode='flat',preview=False,shift=0):
    started=time.perf_counter()
    plan=ep.cfg
    plan['action']['contact']+=shift
    action=validate(plan)
    dependencies=[ROOT/'pbs/shot_audio.py',ep.dir/'shots.py',Path(__file__),ROOT/'pbs/events.py',ROOT/'pbs/engine/palette_candidate.py',
                  ROOT/'pbs/engine/palette.py',ROOT/'pbs/stages/mux.py',ROOT/'pbs/engine/motion.py']
    if plan.get('acting'):
        dependencies.append(ROOT/'pbs/acting.py')
    if mode=='three':
        dependencies+=[ROOT/'pbs/blocking/camera.cjs',Path(os.environ.get('PBS_THREE',ROOT/'build/three/package/build/three.cjs'))]
    h=hashlib.sha256(json.dumps([plan,mode,preview],sort_keys=True).encode())
    for path in dependencies:
        h.update(path.read_bytes())
    folder=ep.build/h.hexdigest()[:16]
    output=folder/(plan['id']+'.mp4')
    if (folder/'done.json').exists() and output.exists():
        print('cache hit',output)
        return
    folder.mkdir(parents=True,exist_ok=True)
    (folder/'plan.json').write_text(json.dumps(plan,indent=2))
    asset=ep.module('shots')
    frames=plan['bounds'][1]
    samples=[]
    for i in range(frames):
        sample=SimpleNamespace(n=i,t=i/30,dt=i-action.contact,
            phase=action.tick(i,plan['drawing_hz']),state=action.state(i),
            light=0<=i-action.contact<plan['light']['frames'],
            fx=0<=i-action.contact<plan['effects']['frames'])
        samples.append(sample)
    projected=project(plan['camera'],[asset.block(plan,s) for s in samples],mode)
    pal=np.array(CANDIDATE,dtype=np.uint8)
    rows=['frame,pose_s,state,light,fx,native_sha256']
    sheet=Image.new('RGB',(1440,540))
    picks=[0,action.contact-action.lead//2,action.contact-1,action.contact,action.contact+9,frames-1]
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','480x270','-r','30','-i','-',
         '-vf','null' if preview else 'scale=1920:1080:flags=neighbor','-c:v','libx264','-preset','veryfast',
         '-crf','16','-pix_fmt','yuv420p',folder/'video.mp4']
    with sp.Popen(cmd,stdin=sp.PIPE) as proc:
        for sample,coords in zip(samples,projected):
            indexed=asset.paint(plan,sample,coords,preview)
            data=pal[np.asarray(indexed)]
            raw=data.tobytes()
            proc.stdin.write(raw)
            rows.append(f'{sample.n},{sample.phase:.5f},{sample.state},{int(sample.light)},{int(sample.fx)},'+hashlib.sha256(raw).hexdigest())
            if sample.n in picks:
                i=picks.index(sample.n)
                sheet.paste(Image.fromarray(data),(480*(i%3),270*(i//3)))
    if proc.returncode:raise RuntimeError('encode failed')
    sheet.save(folder/'sheet.png')
    (folder/'frames.csv').write_text('\n'.join(rows)+'\n')
    sound(plan,action,folder,asset)
    mux.run(SimpleNamespace(build=folder,dir=ep.dir),str(output))
    levels=verify(output)
    sp.run(['ffmpeg','-v','error','-xerror','-i',output,'-f','null','-'],check=True)
    (folder/'done.json').write_text(json.dumps(dict(mode=mode,preview=preview,levels=levels,elapsed=time.perf_counter()-started)))
    print('built',output)

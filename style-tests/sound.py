"""Original stereo procedural sound, fixed event markers and optional local speech."""
import numpy as np, soundfile as sf, subprocess as sp
from scipy.signal import butter,sosfilt,resample
from pathlib import Path
from scene import B
R=48000
N=15*R
def voices():
 p=Path('out/voice');p.mkdir(parents=True,exist_ok=True)
 for k,(_,phrase) in zip(['first','second'],B['phrases']):
  if not (p/(k+'.wav')).exists():
   sp.run(['say','-v','Samantha','-r','166','-o',p/(k+'.aiff'),phrase],check=True)
   sp.run(['ffmpeg','-v','error','-y','-i',p/(k+'.aiff'),'-ar','48000','-ac','1','-af','silenceremove=start_periods=1:start_threshold=-55dB,areverse,silenceremove=start_periods=1:start_threshold=-55dB,areverse',p/(k+'.wav')],check=True)
 a,b=[sf.read(p/(k+'.wav'))[0] for k in ['first','second']]
 # Stretch without moving pitch. Pad or trim the small WSOLA tail to exact duration.
 raw=sp.check_output(['ffmpeg','-v','error','-i',p/'first.wav','-af','atempo=0.8333333333','-f','f32le','-'])
 slow=np.frombuffer(raw,np.float32);length=round(len(a)*1.2)
 slow=np.pad(slow,(0,max(0,length-len(slow))))[:length]
 timelines=[]
 for first in [a,slow]:
  voice=np.zeros(N)
  for (frame,_),clip in zip(B['phrases'],[first,b]):
   k=frame*1600;voice[k:k+len(clip)]=clip*.46/max(.01,abs(clip).max())
  timelines.append(np.column_stack([voice,voice]))
 assert np.array_equal(timelines[0][600000:],timelines[1][600000:])
 return timelines
def design(s,p):
 rng=np.random.default_rng(78)
 stems={k:np.zeros((N,2)) for k in ['ambience','music','foley','moth']}
 def add(k,t,v,pan=0):
  i=round(t*R);v=v[:N-i];stems[k][i:i+len(v)]+=v[:,None]*np.sqrt([1-pan,1+pan])
 def tone(k,t,f,v,d,pan=0,bend=0):
  x=np.arange(round(d*R))/R
  phase=2*np.pi*(f*x+bend*(1-np.exp(-x*12)))
  attack=350 if k=='foley' else 2.6
  env=(1-np.exp(-attack*x))*np.exp(-(5 if k=='foley' else 2.5)*x/d)*np.clip(15*(d-x),0,1)
  add(k,t,v*env*(np.sin(phase)+.19*np.sin(2.003*phase)+.07*np.sin(3*phase)),pan)
 def rustle(t,d,level,freq,pan,k='foley'):
  x=np.arange(round(d*R))/R
  z=sosfilt(butter(2,freq,fs=R,output='sos'),rng.normal(size=len(x)))
  env=np.sin(np.pi*x/d)**2 if k=='ambience' else np.exp(-6*x/d)
  add(k,t,z*level*env,pan)
 for side in [-.73,.73]:
  for i in range(-1,8):
   # Overlapping gusts and short grass swishes.
   rustle(max(0,i*2+.08*side),3.9,.065,570+2*s['root'],side,'ambience')
  for i in range(36):rustle(rng.uniform(0,14.8),rng.uniform(.18,.72),.009,6100,side,'ambience')
 h=B['contact']/30;root=s['root'];tail=s['decay']
 rustle(h,.102,.115,6900,-.1);tone('foley',h,root*4.2,.14,.11+tail*.3,-.12,6)
 tone('foley',h+.034,root*2,.12,.14,-.1,2)
 rustle(4.51,.69,.074,1200,-.37);tone('foley',4.52,root*.92,.065,.88,-.4,4)
 if s['flash']:rustle(6.2,.39,.127,2200,.3)
 x=np.arange(round(5.25*R))/R
 a=np.clip(x/2,0,1);pitch=root*2.5+210*a+26*np.sin(5*x)
 phase=np.cumsum(pitch)*2*np.pi/R
 wave=(np.sin(phase)+.18*np.sin(phase*2))*(1-np.exp(-5*x))*np.minimum(1,(5.25-x)*3)*(.036+.014*np.sin(9*x))
 k=round(4.95*R)
 stems['moth'][k:k+len(x)]=wave[:,None]*np.sqrt(np.stack([1.68-1.36*a,.32+1.36*a],axis=1))
 reveal=B['reveal']/30
 for i,r in enumerate([1,1.5,2,2.5,3,4]):
  tone('music',reveal+i*.084,root*r,.096 if i<3 else .054,4+tail,(i%3-1)*.47)
 for f in B['steps']:
  rustle(f/30,.26,.12,1410,.1-(f-408)/70);tone('foley',f/30,91,.1,.19,-.3,2)
 fade=np.minimum(1,np.arange(N)/1600)*np.minimum(1,np.arange(N)[::-1]/14400)
 for name,v in stems.items():
  v*=fade[:,None];assert abs(v).max()<.99
  sf.write(p/(name+'.wav'),v,R,subtype='PCM_24')
 assert np.flatnonzero(abs(stems['foley'][:,0])>1e-7)[0]==B['contact']*1600
 base=sum(stems.values())
 yield 'film',base
 for name,v in zip(['narrated','retimed'],voices()):
  sf.write(p/(name+'-dialogue.wav'),v,R,subtype='PCM_24')
  yield name,base*.77+v

import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
def mix(cfg,out):
 sr=48000;N=sr*cfg['duration'];rng=np.random.default_rng(cfg['seed'])
 tracks={k:np.zeros((N,2)) for k in ['music','ambience','foley','dialogue']}
 def add(k,t,v,p=0):
  i=round(t*sr);v=v[:N-i];tracks[k][i:i+len(v)]+=v[:,None]*np.sqrt([1-p,1+p])
 def bell(t,f,d,v,p=0,k='music',bend=0):
  x=np.arange(round(d*sr))/sr;phase=2*np.pi*(f*x+bend*(1-np.exp(-7*x)))
  a=(1-np.exp(-x*(210 if k=='foley' else 14)))*np.exp(-4*x/d)*np.minimum(1,(d-x)*12)
  add(k,t,v*a*(np.sin(phase)+.21*np.sin(2.005*phase)+.08*np.sin(3*phase)),p)
 def noise(t,d,v,f,p,k='foley'):
  x=np.arange(round(d*sr))/sr
  a=sosfilt(butter(2,f,fs=sr,output='sos'),rng.normal(size=len(x)))
  add(k,t,v*a*(np.exp(-7*x/d) if k=='foley' else np.sin(np.pi*x/d)**2),p)
 for i in range(17):
  for p in [-.78,.78]:noise(i*2,4.8,.11,850 if cfg['world']=='coast' else 2200,p,'ambience')
 notes=cfg['score']
 for j in range(16):
  if j==6 or j==7:continue
  chord=([0,2,4],[1,3,5],[2,3,4],[0,3,5])[j//2%4]
  bell(2*j,notes[chord[0]]/2,4,.13)
  for i,index in enumerate(chord):bell(2*j+i*.37,notes[index]*(2 if j>8 else 1),3.4,.065,(i-1)*.46)
 for t in (4.2,6.2,8.75,10.9,12.75,15.1,20.5,24.5,28.4):
  bell(t,440 if t<12 else 315,.37,.085,-.3,'foley',14);bell(t+.17,660,.29,.06,.25,'foley')
 h=cfg['contact']
 for t in (h,h+.5):
  noise(t,.18,.55,6600,-.08);bell(t,105,.44,.41,0,'foley',8);bell(t,1100,.16,.125,.22,'foley')
 for i in range(12):bell(cfg['reveal']+i*.105,notes[i%6]*(1+i//6),2,.076,(i-6)/9,'foley')
 for j in [21,25,29]:
  if cfg['world']=='coast':bell(j,117,2,.16,.36,'foley',1.2)
  else:
   for i in range(4):bell(j+i*.14,870+120*i,.63,.05,.4,'foley',-7)
 if 'line' in cfg:
  for path,mark in [(cfg['line'],15.5),('light.wav',cfg['reveal'])]:
   data,rate=sf.read(path);assert rate==sr and data.ndim==1
   add('dialogue',mark,data*.58)
 fade=np.minimum(1,np.arange(N)[::-1]/sr*1.15)*np.minimum(1,np.arange(N)/sr*3)
 for k,v in tracks.items():
  v*=fade[:,None];sf.write(out/(k+'.wav'),v*.5,sr,subtype='PCM_24')
 mix=sum(tracks.values());sf.write(out/'mix.wav',mix*.86/abs(mix).max(),sr,subtype='PCM_24')

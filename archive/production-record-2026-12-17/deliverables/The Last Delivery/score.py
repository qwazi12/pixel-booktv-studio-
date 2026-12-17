import numpy as np,soundfile as sf,subprocess as sp,textwrap
from scipy.signal import resample_poly,butter,sosfilt
from pathlib import Path
from types import SimpleNamespace
from pbs.stages import mux
sr=48000
N=sr*120
vo=np.zeros(N);music=vo.copy();fx=vo.copy()
rng=np.random.default_rng(73)
def add(b,start,y):
 x=int(start*sr);end=min(N,x+len(y));b[x:end]+=y[:end-x]
def tone(f,a,d,g,b=music,attack=.12):
 t=np.arange(int(sr*d))/sr
 env=np.minimum(1,t/attack)*np.clip(1-t/d,0,1)**1.6
 w=2*np.pi*t*f
 add(b,a,g*env*(np.sin(w)+.34*np.sin(w*2.003)+.12*np.sin(w*3.002)))
def stamp(t):
 n=round(t*1000);return f'00:{n//60000:02}:{n//1000%60:02},{n%1000:03}'
srt=''
for i,line in enumerate(Path("narration.txt").read_text().splitlines()):
 a,r=sf.read(f'audio/{i}.wav')
 a=resample_poly(a,sr,r)
 start=i*10+[.65,.44,.38,.54,.36,.5,.43,.48,.26,.26,.24,.24][i]
 add(vo,start,.107*a/np.std(a))
 tokens=line.split()
 split=min(range(4,len(tokens)-3),key=lambda j:abs(len(tokens)/2-j)-(5 if tokens[j-1][-1] in '.?' else 0))
 for j,phrase in enumerate([' '.join(tokens[:split]),' '.join(tokens[split:])]):
  a1=start+(0 if not j else len(a)/sr*split/len(tokens))
  a2=start+(len(a)/sr*split/len(tokens) if not j else len(a)/sr+.44)
  srt+=f'{i*2+j+1}\n{stamp(a1)} --> {stamp(a2)}\n{textwrap.fill(phrase,42)}\n\n'
Path('The Last Delivery.srt').write_text(srt)
# scored air, distant terminal, hull resonance
for at in [0,10,20,30,40,50,60,70,80,90,100,110]:
 for j,note in enumerate([0,7,14,15 if at<80 else 16]):
  key=[38,34,38,31,34,33,38,41,34,36,38,38][at//10]
  if at not in [20,30,110]:tone(440*2**((key+note-69)/12),at+j*.28,11.4,.022,attack=1.8)
  if at in [0,10,40,50,60,70,80,90,100] and j<3:tone(440*2**((key+note+24-69)/12),at+7.1+j*.61,3.2,.023,attack=.025)
for at in [25.65,107.18,116.95]:
 for k,f in enumerate([98,73.416]):
  tone(f,at+k*.86,2.3,.117,fx,.11);tone(f*1.004,at+k*.86,2.5,.05,fx,.16)
 for k in range(8):tone(1360+k%3*51,at+1.54+k*.062,.15,.021,fx,.004)
for at in [35,41.5,42.8,43.25,104.2,104.55,105.3,105.85,106.24]:
 t=np.arange(15000)/sr
 add(fx,at,sosfilt(butter(2,[1700,5300],fs=sr,btype='bandpass',output='sos'),rng.normal(size=len(t)))*np.sin(np.pi*t/t[-1])*.04)
for at in [10.4,20.2,51,94,110]:
 t=np.arange(sr*4)/sr
 add(fx,at,sosfilt(butter(2,260,fs=sr,output='sos'),rng.normal(size=len(t)))*np.sin(np.pi*t/4)**2*.25)
for at in [16.1,35.2,63.2,70,85.8]:
 tone(110,at,.32,.09,fx,.003);tone(338,at,.15,.05,fx,.003)
noise=sosfilt(butter(2,[750,7400],fs=sr,btype='bandpass',output='sos'),rng.normal(size=N))
rain=noise*np.interp(np.arange(N)/sr,[0,1,22,24,30,31,49,50,54,55,69,70,78,79,91,94,97,98,107,110,120],[0,.018,.016,.003,.003,.019,.014,0,0,.015,.014,.002,.002,.013,.013,0,0,.014,.012,0,0])
a=vo+music+fx
stereo=np.stack((a+rain,a+np.roll(rain,725)),axis=1)
stereo[-sr:]*=np.linspace(1,0,sr)[:,None]
sf.write('mix_raw.wav',stereo*.89/np.max(abs(stereo)),sr,subtype='PCM_24')
mux.run(SimpleNamespace(build=Path('.')),Path('temp.mp4'))
sp.run(['ffmpeg','-v','error','-y','-i','video.mp4','-i','mix.wav','-i','The Last Delivery.srt','-map','0:v','-map','1:a','-map','2:s','-metadata:s:s:0','language=eng','-disposition:s:0','0','-af','volume=-0.45dB','-c:v','copy','-c:a','aac','-b:a','224k','-c:s','mov_text','-movflags','+faststart','The Last Delivery.mp4'],check=True)

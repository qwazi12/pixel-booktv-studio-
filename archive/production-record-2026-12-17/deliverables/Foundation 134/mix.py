from film import *
from pathlib import Path
from scipy.signal import resample_poly
from types import SimpleNamespace
from pbs.stages import mux
root=Path('audio') if Path('audio/11.wav').exists() else Path('backup')
print(root)
S=Sound(120);v=np.zeros(S.N)
for i in range(12):
 a,sr=sf.read(root/f'{i}.wav')
 if a.ndim==2:a=a.mean(1)
 a=resample_poly(a,SR,sr)
 k=np.where(abs(a)>.002)[0];a=a[max(0,k[0]-1200):k[-1]+1800]
 target=9.30 if i!=11 else 9.35
 factor=max(.89,len(a)/SR/target)
 if abs(factor-1)>.015:
  a=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-f','f32le','-ar','48000','-i','-','-filter:a',f'atempo={factor}','-f','f32le','-'],input=a.astype('float32').tobytes()),dtype='float32')
 print(i,len(a)/SR)
 S.add(v,a,i*10+.28,.112/max(np.std(a),.0001))
 for j in range(4):
  note=[38,34,41,36,38,34,41,36,34,36,33,38][i];at=i*10+j*2.5
  if j==0:S.pad([S.mid(note+h) for h in [0,7,12,15 if note==38 else 16]],at,10.6,.022)
  S.chime(at,.018,S.mid(note+[24,31,36,26][j]))
  S.boom(at,.035,S.mid(note))
 if i in (0,1,6,9,10):S.whoosh(i*10+4.68,.55,.065)
for i in range(5):S.chime(95.1+i*.46,.04,S.mid(57+i*2))
for i in range(12):S.click(54+i*.25,.035,850+i*80)
for i in range(8):S.thud(65.25+i*.5,.04)
S.chime(118,.04,587)
mix=(v+S.mus+S.sfx)[:120*SR];mix[-SR:]*=np.linspace(1,0,SR)
sf.write('mix_raw.wav',np.column_stack([mix,mix])*.84/np.max(abs(mix)),SR,subtype='PCM_24')
if Path('video.mp4').is_symlink():Path('video.mp4').unlink()
Path('video.mp4').symlink_to('picture.mp4')
mux.run(SimpleNamespace(build=Path('.')),Path('Foundation.mp4'))

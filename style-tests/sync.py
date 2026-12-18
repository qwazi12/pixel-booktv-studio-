from scene import B
"""Locate authored events in decoded AAC with matched filters. Times are signal alignment, not a listening test."""
from pathlib import Path
import numpy as np,soundfile as sf,subprocess
from scipy.signal import correlate
rows=[]
for p in sorted(Path('out').glob('*/metrics.json')):
 root=p.parent
 def wav(k):return sf.read(root/(k+'.wav'))[0].mean(axis=1)
 for k in ['film','narrated','retimed']:
  signal=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',root/(k+'.mp4'),'-vn','-ac','1','-ar','48000','-f','f32le','-']),np.float32)
  events=[('contact',B['contact'],wav('foley')),('swell',B['reveal'],wav('music'))]
  if k!='film':events.extend([('first',75,wav(k+'-dialogue')),('second',375,wav(k+'-dialogue'))])
  for name,frame,stem in events:
   t=frame*1600;size=4000 if name=='contact' else 21000
   a=stem[t:t+size];b=signal[t-2400:t+size+2400]
   c=correlate(b,a,mode='valid',method='fft');energy=np.r_[0.,np.cumsum(b.astype(float)**2)];score=c/(np.linalg.norm(a)*np.sqrt(energy[size:]-energy[:-size]+1e-12));i=int(score.argmax());match=score[i]
   rows.append([root.name,k,name,frame,round((i-2400)/48,3),round(match,3)])
Path('logs/sync.tsv').write_text('style\tversion\tevent\tframe\tlag_ms\tcorrelation\n'+''.join('\t'.join(map(str,r))+'\n' for r in rows))
for event in ['contact','swell','first','second']:
 sub=[r for r in rows if r[2]==event];print(event,max(abs(r[4]) for r in sub),min(r[5] for r in sub))

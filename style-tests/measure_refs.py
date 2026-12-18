"""Run against ref-ID.mp4 in input folder. Never writes reference pictures."""
import csv,sys,subprocess,json
from pathlib import Path
import numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
ids='xd3qCSHqJ4I 0pwZ1XAqE-k Ulj3-G5yySk nnneLbP8iQQ NVNVJxZ6ks0 jY-gvzO75GA EHCsINlvXHo LfW1AOG-Fe8'.split()
def measure(i):
 p=Path(sys.argv[1])/('ref-'+i+'.mp4')
 def decode(*args):return subprocess.check_output(['ffmpeg','-v','error','-i',p,*args,'-'])
 fps=next(float(x['fps']) for x in csv.DictReader(open('../benchmarks/2026-12-17/Metrics.tsv'),delimiter='\t') if x['id']==i)
 a=np.frombuffer(decode('-vf','scale=160:90:flags=area,format=gray','-fps_mode','passthrough','-f','rawvideo'),np.uint8).reshape(-1,90,160)
 count=len(a);dur=len(a)/fps
 diff=abs(np.diff(a.astype('int16'),axis=0));jump=diff.mean((1,2))
 cuts=[0]
 for j in np.where(jump>18)[0]:
  if j+1-cuts[-1]>.4*fps:cuts.append(int(j+1))
 rates=[]
 for thresh in [.001,.003,.01]:
  changes=np.where((diff>12).mean((1,2))>thresh)[0]+1
  counts=np.histogram(changes/fps,bins=np.arange(int(dur)+1))[0]
  holds=np.diff(changes)
  rates.append([round(float(np.mean(counts)),2),float(np.percentile(counts,90)),np.percentile(holds,[25,50,75]).tolist()])
 rgb=np.frombuffer(decode('-vf','fps=1,scale=160:90:flags=neighbor','-pix_fmt','rgb24','-f','rawvideo'),np.uint8).reshape(-1,90,160,3)
 sizes=[];colors=[]
 for frame in rgb:
  im=Image.fromarray(frame).quantize(64,dither=Image.Dither.NONE)
  n=sorted(im.getcolors(),reverse=True)
  sizes.append(sum(v>72 for v,k in n)); colors.extend([im.getpalette()[3*k:3*k+3] for v,k in n[:5]])
 pal=Image.fromarray(np.asarray(colors,np.uint8).reshape(-1,1,3)).quantize(6)
 tones=[bytes(pal.getpalette()[3*k:3*k+3]).hex() for v,k in sorted(pal.getcolors(),reverse=True)]
 return dict(id=i,source_fps=fps,frames=count,mean_interval=round(dur/len(cuts),2),intervals=len(cuts),change_rates=rates,colors=np.percentile(sizes,[25,50,75]).tolist(),dominants=tones)
with ThreadPoolExecutor(2) as pool:
 data=list(pool.map(measure,ids))
Path('measured.json').write_text(json.dumps(data,indent=2))
for x in data:print(x)

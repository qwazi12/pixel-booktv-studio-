import json,subprocess as sp, numpy as np, re, concurrent.futures as cf
from pathlib import Path
from PIL import Image, ImageDraw
import sys
out=Path(sys.argv[1])
out.mkdir(parents=True,exist_ok=False)
def study(p):
 id=p.stem.removeprefix("ref-")
 meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',p]))['streams'][0]
 a,b=map(int,meta['avg_frame_rate'].split('/'));fps=a/b
 frames=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',p,'-vf','scale=96:54:flags=area,format=gray','-fps_mode','passthrough','-f','rawvideo','-']),np.uint8).reshape(-1,54,96)
 t=len(frames)/fps
 signal=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','16000','-f','f32le','-']),np.float32)
 rms=20*np.log10(np.maximum(1e-7,np.mean(signal[:len(signal)//1600*1600].reshape(-1,1600)**2,axis=1)**.5))
 stats=sp.run(['ffmpeg','-hide_banner','-i',p,'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary:')[-1]
 levels=re.findall(r'(?:I:|LRA:|Peak:)\s+(-?[.\d]+)',stats)
 delta=np.abs(np.diff(frames.astype('int16'),axis=0)); diff=delta.mean((1,2)); moving=(delta>10).mean((1,2))
 cuts=[]
 for i in np.where(diff>18)[0]:
  if not cuts or i/fps-cuts[-1]>.4:cuts.append(round((i+1)/fps,3))
 im=Image.new('RGB',(4*192,5*123));d=ImageDraw.Draw(im)
 raw=sp.check_output(['ffmpeg','-v','error','-i',p,'-vf',f'fps=20/{t},scale=192:108:flags=area','-pix_fmt','rgb24','-f','rawvideo','-'])
 for j,img in enumerate(np.frombuffer(raw,np.uint8).reshape(-1,108,192,3)):
  x=j%4*192;y=j//4*123;im.paste(Image.fromarray(img),(x,y));d.text((x+4,y+108),f'{(j+.5)*t/20:.2f}')
 im.save(out/('sheet-'+id+'.jpg'),quality=90)
 row=[id,round(t,2),round(fps,3),len(frames),*levels,len(cuts),round(100*np.mean(moving<.005),1),round(100*np.median(moving),2),round(rms.argmax()/10,1)]
 (out/(id+'.tsv')).write_text('second\tmedian_changed_pct\tmax_luma_delta\tmono_peak_100ms_RMS_dBFS\n'+''.join(f'{j}\t{np.median(moving[round(j*fps):round((j+1)*fps)])*100:.2f}\t{max(diff[round(j*fps):round((j+1)*fps)],default=0):.2f}\t{max(rms[j*10:j*10+10],default=-140):.2f}\n' for j in range(int(t))))
 print(row,flush=True);return row
rows=[study(Path(f)) for f in sys.argv[2:]]
(out/'Metrics.tsv').write_text('id\tduration_s\tfps\tframes\tLUFS\tLRA_LU\ttrue_peak_dBTP\tlarge_changes\tnear_static_pct\tmedian_changed_pct\tloudest_100ms_s\n'+'\n'.join('\t'.join(map(str,r)) for r in rows))

def events(p):
 id=p.stem.removeprefix("ref-")
 fps=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=avg_frame_rate','-of','csv=p=0',p],text=True)
 a,b=map(int,fps.split('/'));fps=a/b
 data=sp.check_output(['ffmpeg','-v','error','-i',p,'-vf','scale=96:54:flags=area,format=gray','-fps_mode','passthrough','-f','rawvideo','-'])
 frames=np.frombuffer(data,np.uint8).reshape(-1,54,96)
 signal=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','16000','-f','f32le','-']),np.float32)
 diff=np.abs(np.diff(frames.astype('int16'),axis=0));amount=(diff>10).mean((1,2));jump=diff.mean((1,2));cuts=[0]
 for i in np.where(jump>18)[0]:
  if i+1-cuts[-1]>.4*fps:cuts.append(i+1)
 cuts.append(len(frames));rows=[]
 for a,b in zip(cuts,cuts[1:]):
  audio=signal[round(16000*a/fps):round(16000*b/fps)]
  power=(audio[:len(audio)//800*800].reshape(-1,800)**2).mean(1) if len(audio)>=800 else np.array([0])
  rows.append([id,round(a/fps,3),round(b/fps,3),round((b-a)/fps,3),round(np.mean(frames[a:b]),1),round(100*np.mean(amount[a:b-1]<.005),1) if b>a+1 else '-',round(a/fps+power.argmax()*.05,3),round(10*np.log10(max(power.max(),1e-12)),1)])
 return rows
groups=[events(Path(f)) for f in sys.argv[2:]]
(out/'Visual-events.tsv').write_text('id\tstart_s\tend_exclusive_s\tlength_s\tmean_luma\tnear_static_pct\tloudest_block_s\tmono_rms_dbfs_50ms\n'+''.join('\t'.join(map(str,row))+'\n' for g in groups for row in g))

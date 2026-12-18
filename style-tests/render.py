from scene import *
from sound import design
import csv,hashlib,subprocess as sp,re,sys,shutil,soundfile as sf
from itertools import groupby
def run(*args):return sp.run(['ffmpeg','-hide_banner','-nostats','-y',*args],capture_output=True,check=True).stderr.decode()
def levels(path):
 text=run('-i',path,'-vn','-af','ebur128=peak=true','-f','null','-').split('Summary:')[-1]
 return list(map(float,re.findall(r'(?:I:|LRA:|Peak:)\s+(-?[.\d]+)',text)))
def mux(p,k,v):
 sf.write(p/'temp.wav',v,48000,subtype='FLOAT')
 gain=0;limit=.67
 for tries in range(14):
  run('-i',p/'silent.mp4','-i',p/'temp.wav','-map','0:v','-map','1:a','-c:v','copy','-af',f'loudnorm=I=-14:TP=-2.8:LRA=9,volume={gain}dB,alimiter=limit={limit}:level=false:latency=true','-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart',p/(k+'.mp4'))
  l,ran,tp=levels(p/(k+'.mp4'))
  if abs(l+14)<.06 and tp<=-1.5:break
  if tp>-1.5:limit*=.82
  gain+=(-14-l)*(.23 if tries>7 else .6 if tries>2 else 1)
 (p/'temp.wav').unlink()
 if abs(l+14)>.05:
  # Refine after AAC on short masters near a loudness gating boundary.
  original=p/(k+'.mp4')
  for correction in [.07,.12,.16,.2,.25]:
   delta=correction if l< -14 else -correction
   run('-i',original,'-c:v','copy','-af',f'volume={delta}dB','-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart',p/'adjusted.mp4')
   candidate=levels(p/'adjusted.mp4')
   if candidate[0]==-14 and candidate[2]<=-1.5:
    (p/'adjusted.mp4').replace(original);l,ran,tp=candidate;break
 assert tp<=-1.5 and abs(l+14)<.11,(p,k,l,tp)
 return [l,ran,tp]
def lengths(seq):return [sum(1 for _ in g) for _,g in groupby(seq)]
def render(f):
 s=json.loads(f.read_text());p=Path('out')/f.stem;p.mkdir(exist_ok=True,parents=True)
 pal=palette(s);log=[];images=[];used=set()
 process=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','480x270','-r','30','-i','-','-vf','scale=1920:1080:flags=neighbor','-c:v','libx264','-threads','3','-crf','16','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',p/'silent.mp4'],stdin=sp.PIPE)
 prev=None
 for n in range(450):
  a,info=draw(s,n);rgb=pal[a];used.update(np.unique(a).tolist())
  framesig=hashlib.sha256(rgb.tobytes()).hexdigest()
  if n in [36,108,161,223,352,437]:images.append(Image.fromarray(rgb))
  log.append([n,round(n/30,5),*info,int(prev==framesig),framesig]);prev=framesig
  process.stdin.write(rgb.tobytes())
 process.stdin.close();assert process.wait()==0
 with open(p/'frames.csv','w') as h:
  writer=csv.writer(h,lineterminator='\n');writer.writerow('frame seconds beat pose_s flight_s wind_s pan_px lit surprise smear duplicate native_sha256'.split());writer.writerows(log)
 sheet=Image.new('RGB',(1440,540))
 for i,img in enumerate(images):sheet.paste(img,(i%3*480,i//3*270))
 sheet.save('sheets/'+f.stem+'.png');images[4].save(p/'reveal.png')
 result={'used':len(set(s['colors'][i] for i in used)),'holds':{},'longest_identical':max(lengths([r[-1] for r in log])),'duplicates':sum(r[-2] for r in log),'smears':[r[0] for r in log if r[-3]],'surprise_frames':sum(r[-4] for r in log)}
 for i,label in enumerate(['pose','flight','wind'],3):
  runs=lengths([r[i] for r in log]);result['holds'][label]=[round(len(runs)/15,2),{k:runs.count(k) for k in sorted(set(runs))}]
 for k,v in design(s,p):result[k]=mux(p,k,v)
 (p/'metrics.json').write_text(json.dumps(result,indent=2))
 print(f.stem,result,flush=True)
if __name__=='__main__':
 Path('sheets').mkdir(exist_ok=True)
 for f in sys.argv[1:]:render(Path(f))

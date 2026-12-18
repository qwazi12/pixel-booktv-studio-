import numpy as np,subprocess as sp,json,re,sys
from pathlib import Path
from PIL import Image, ImageDraw
for f in map(Path,sys.argv[1:]):
 def run(*a):return sp.check_output(a)
 v,a=json.loads(run('ffprobe','-v','error','-show_streams','-of','json',f))['streams'][:2]
 print(f,v['width'],v['height'],v['r_frame_rate'],v['nb_frames'],v['duration'],a['duration'],a['channels'],flush=True)
 stats=sp.run(['ffmpeg','-hide_banner','-i',f,'-vn','-af','silencedetect=n=-45dB:d=0.25,ebur128=peak=true','-f','null','-'],capture_output=True).stderr.decode()
 print(stats.split('Summary:')[-1][-400:],re.findall(r'silence_\w+: [0-9.]+',stats)[:14])
 audio=np.frombuffer(run('ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar','16000','-f','f32le','-'),np.float32)
 i=np.argmax(abs(audio))
 print('highest mono sample',i/16000,'end dB',20*np.log10(1e-9+np.std(audio[-1600:])),flush=True)
 rate=eval(v['r_frame_rate'],{'__builtins__':{}})
 arr=np.frombuffer(run('ffmpeg','-v','error','-i',f,'-an','-vf','scale=96:54:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'),np.uint8).reshape(-1,54,96,3)
 diff=np.abs(np.diff(arr.astype('int16'),axis=0)).mean((1,2,3))
 cuts=[0]
 for k in np.argsort(-diff):
  if diff[k]<9:break
  if min(abs(k+1-x) for x in cuts)>rate*.65:cuts.append(int(k+1))
 cuts.sort()
 print('cuts', [round(x/rate,3) for x in cuts],flush=True)
 frames=sorted(set([min(x+int(rate*.55),len(arr)-1) for x in cuts]+list(range(int(rate*1.5),len(arr),int(rate*3)))+[len(arr)-2]))
 out=Image.new('RGB',(5*192,125*((len(frames)+4)//5)))
 d=ImageDraw.Draw(out)
 for j,k in enumerate(frames):
  x,y=j%5*192,j//5*125
  out.paste(Image.fromarray(arr[k]).resize((192,108)),(x,y))
  d.text((x,y+108),f'{k/rate:.3f}',fill='white')
 out.save(f.stem+'.jpg',quality=90)

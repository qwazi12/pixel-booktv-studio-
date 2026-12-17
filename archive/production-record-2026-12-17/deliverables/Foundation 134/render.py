from film import *
from pathlib import Path
import textwrap
labels=['TRANTOR','GALACTIC CAPITAL','HARI SELDON','ONE PERSON  /  MANY PEOPLE','THE FORECAST','THE PLAN','THE OUTER RIM','ENCYCLOPEDIA GALACTICA','THE FIRST CRISIS','THE COMMISSION','GENETIC DYNASTY','TWO FUTURES']
script=Path('narration.txt').read_text().replace('Harry Seldon','Hari Seldon').splitlines()
def stamp(n):
 m,s=divmod(round(n*1000),60000)
 return f'00:{m:02}:{s//1000:02},{s%1000:03}'
subs=[]
for i,s in enumerate(script):
 words=s.split()
 a=min(range(6,len(words)-5),key=lambda k:abs(k-len(words)/2)-(4 if words[k-1][-1] in '.?,' else 0))
 if i==10:a=8
 if i==5:a=5
 parts=[' '.join(words[:a]),' '.join(words[a:])]
 split=max(4,min(6,10*len(parts[0])/len(s)))
 for j,msg in enumerate(parts):subs.append((10*i+(split if j else 0),10*i+(10 if j else split),textwrap.fill(msg, max(32, min(48,len(msg)//2+6)))))
Path('Foundation.srt').write_text(''.join(f'{i+1}\n{stamp(a)} --> {stamp(b)}\n{m}\n\n' for i,(a,b,m) in enumerate(subs)))
proc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','480x270','-framerate','12','-i','-','-vf','fps=30,scale=1920:1080:flags=neighbor,format=yuv420p','-c:v','libx264','-threads','5','-preset','veryfast','-crf','16','picture.mp4'],stdin=sp.PIPE)
for n in range(1440):
 i=n//120;t=(n%120)/12
 a=frame(i,t)
 z=int(9*(1-cos(pi*(t%5)/5)))
 if i in (3,9,10) and t>=5:z+=14
 if i==3 and t<5:z+=22
 if i in (4,5):z//=2
 a=a.crop((z,z*9//16,480-z,270-z*9//16)).resize((480,270),Image.Resampling.NEAREST)
 g=ImageDraw.Draw(a);g.fontmode='1'
 if not (i==11 and t>=9.75):
  g.rectangle((0,225,479,269),fill=P[36])
  g.rectangle((0,268,n//3,269),fill=P[23])
  m=subs[2*i+(n/12>=subs[i*2][1])][2]
  g.multiline_text((240,246),m,font=font(12),fill=P[45],anchor='mm',align='center',spacing=3)
 if (i in (0,6,7,8) and t<3) or (i==9 and 5<t<9.7) or (i==10 and t<4) or (i==3 and t<4):
  g.rectangle((10,9,24+len(labels[i])*6,27),fill=P[36]);g.rectangle((10,9,12,27),fill=P[23]);g.text((18,18),labels[i],font=font(10),fill=P[23],anchor='lm')
 if n<6 or n>1428:a=Image.blend(Image.new('RGB',a.size,P[36]),a,min(n/6,(1439-n)/11))
 proc.stdin.write(a.tobytes())
proc.stdin.close();assert proc.wait()==0

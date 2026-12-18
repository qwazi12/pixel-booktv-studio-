from film import *
from PIL import ImageFilter,ImageChops
cuts=[0,4.4,10,15.7,20,23.8,30,33.5,37,40,44.4,50,54,57,60,63,70,75,80,82.8,85.8,90,94,97,100,103.5,107.4,110,114,117,120]
proc=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','960x540','-r','30','-i','-','-vf','scale=1920:1080:flags=neighbor,format=yuv420p','-c:v','libx264','-threads','5','-preset','veryfast','-crf','16','video.mp4'],stdin=sp.PIPE)
j=0
for n in range(3600):
 t=n/30
 if t>=cuts[j+1]:j+=1
 f=int(t*12+.00001)
 if n==0 or f!=old or j!=prev:
  a=scene(n//300,(f%120)/12)
  if j not in [7,9,13,25,28,29]:
   bright=a.point([max(0,int((q-135)*.46)) for q in range(256)]*3)
   a=ImageChops.add(a,bright.filter(ImageFilter.BoxBlur(5)))
  old=f;prev=j
 u=(t-cuts[j])/(cuts[j+1]-cuts[j])
 z=(1-u if j%3==0 else u)
 if j==29:z=0
 m=[12,53,24,31,36,22,29,20,60,26,22,27,56,16,27,12,29,21,65,57,32,24,14,40,56,17,32,21,24,0][j]
 x=[240,272,240,240,242,240,240,250,275,240,240,240,277,240,240,240,240,240,280,162,240,203,240,270,165,240,240,240,240,240][j]
 v=m*(.3+.7*z)
 left=v*x/240
 out=a.resize((960,540),Image.Resampling.NEAREST,box=(left,v*.5625,480-2*v+left,270-v*.5625))
 g=ImageDraw.Draw(out);g.rectangle((0,0,960,43),P[36]);g.rectangle((0,496,960,540),P[36])
 if n<21 or n>3570:out=Image.blend(Image.new('RGB',out.size,P[36]),out,min(n/21,(3599-n)/29))
 proc.stdin.write(out.tobytes())
proc.stdin.close();assert proc.wait()==0

"""PBS native indexed scene fixture. python3 film.py harbor.json output"""
import sys,json,random,subprocess,hashlib
from pathlib import Path
from math import sin,cos,pi,exp
import numpy as np
from PIL import Image,ImageDraw
from pbs.engine.palette_candidate import CANDIDATE
from pbs.engine.motion import spring
from score import mix
cfg=json.loads(Path(sys.argv[1]).read_text())
out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
name=Path(sys.argv[1]).stem
if '--line' in sys.argv:
 import soundfile as sf
 path=Path(sys.argv[sys.argv.index('--line')+1])
 # A separate leading phrase can change duration without moving the hand contact.
 cfg['line']=str(path)
 cfg['reveal']=round((15.5+sf.info(path).duration)*30)/30
 assert 16<=cfg['reveal']<18
(out/'cues.json').write_text(json.dumps(cfg,indent=2))
garden=cfg['world']=='garden'
pal=np.array(CANDIDATE,dtype='uint8')
assert len(pal)==134
def ease(x):
 x=max(0,min(x,1));return x*x*(3-2*x)
def box(x,y,w,h,c):d.rectangle((round(x),round(y),round(x+w-1),round(y+h-1)),c)
def dot(x,y,r,c,v=None):
 v=r if v is None else v;d.ellipse((round(x-r),round(y-v),round(x+r),round(y+v)),c)
def ln(x,y,X,Y,c,w=1):d.line((round(x),round(y),round(X),round(Y)),c,w)
def poly(c,*p):d.polygon([(round(x),round(y)) for x,y in zip(p[::2],p[1::2])],c)
def flare(x,y,r):
 for j,k in [(1,L[0]),(.77,L[1]),(.48,L[2]),(.31,L[3])]:dot(x,y,r*j,k)
 ln(x-r*2,y,x+r*2,y,104);ln(x,y-r*1.4,x,y+r*1.4,104)
def terrain(y,c,amp,speed):
 prev=y
 for x in range(-5,490,3):
  p=x+cam*speed
  Y=y+amp*(.57*sin(p*.027+speed)+.26*sin(p*.063)+.15*sin(p*.177)+.1*sin(p*.578))
  poly(c,x-3,prev,x,Y,x,275,x-3,275);prev=Y
def sky():
 for i,y in enumerate([0,47,84,112,143,166]):
  box(0,y,480,270,S[i])
  if i:
   for j in range(75):box(r.randrange(480),y-r.randrange(1,9),r.randrange(2,32),1,S[i])
 for j in range(90):
  x,y=r.randrange(480),r.randrange(110)
  if sin(t*2+j)>.82:ln(x-1,y,x+1,y,S[4])
  box(x,y,1,1,S[5])
 x=353-cam*.2;y=69+12*sin(.13*t)
 dot(x,y,32,S[3]);dot(x,y,26,17 if on else 5);dot(x-7,y-6,23,S[2])
 for j in range(24):
  x=(r.randrange(640)-cam*.6-q*(2+j%4))%640-80;y=r.randint(20,145)
  for k in range(6):
   w=r.randrange(8,57);h=r.randrange(2,9)
   box(x+k*8,y-h,w,h,S[max(0,min(3,y//36-1))]);box(x+k*8,y,w,1,S[min(5,y//36+1)])
 terrain(168,S[2],31,.42);terrain(182,S[1],23,.9)
 if garden:
  for j in range(14):
   x=j*43-40-cam;Y=152+r.randrange(32)
   ln(x,Y,x,203,0,3)
   for k in range(4):poly(0,x,Y+6*k-13,x-5-k*2,Y+6*k+3,x+5+k*2,Y+6*k+3)
  for x in range(-100,600,90):
   X=x-cam*1.5;ln(X,0,X+27,205,39,5);ln(X+3,0,X+30,205,41)
  for y in [24,28,127]:box(0,y,480,3,39)
  terrain(203,82,14,1.6)
 else:
  box(0,193,480,77,S[1])
  for j in range(510):
   y=r.randrange(194,270);x=(r.randrange(500)+sin(q*2+j)*6-cam*1.2)%500-10
   k=S[r.choice([0,2,2,3])] if abs(x-350)>r.randrange(5,51) else S[5]
   box(x,y,r.randrange(2,18),1+(j%9==0),k)
def tower(x,y):
 if garden:
  for X in [x-20,x+20]:
   ln(X,0,X,54,36,4);ln(X,0,X,54,41)
  box(x-27,40,55,17,36);box(x-24,43,48,10,40)
  for j in range(-19,22,6):box(x+j,44,3,8,42)
  poly(36,x-21,54,x+21,54,x+42,82,x-42,82)
  poly(82,x-19,56,x+19,56,x+34,77,x-34,77)
  box(x-38,80,77,4,42);box(x-28,84,57,4,L[2] if on else 39)
  if on:flare(x,89,12)
  return
 poly(36,x-32,y,x-17,y-117,x+17,y-117,x+32,y)
 for a,b,c in [(-28,28,40),(-20,26,42),(-7,26,43),(7,25,44)]:
  poly(c,x+a,y,x+a*.55,y-110,x+b*.55,y-110,x+b,y)
 for k in [21,72]:
  poly(26,x-27+k*.12,y-k,x-25+k*.12,y-k-15,x+25-k*.12,y-k-15,x+27-k*.12,y-k)
  poly(28,x+2,y-k,x+2,y-k-15,x+24-k*.12,y-k-15,x+26-k*.12,y-k)
 for k in [12,54,98]:
  box(x-1,y-k,7,12,0);box(x+1,y-k+2,3,7,23 if on else 2)
 for k in range(-24,25,6):box(x+k,y-124,1,12,36)
 for Y in [y-124,y-113]:box(x-26,Y,53,3,36)
 box(x-17,y-145,35,31,36);box(x-14,y-142,29,25,L[1] if on else 1)
 for k in [-8,7]:box(x+k,y-143,2,27,39)
 poly(36,x-24,y-145,x,y-164,x+24,y-145);poly(28,x-5,y-148,x,y-161,x+18,y-148)
 ln(x,y-160,x,y-176,36,2)
 if on:flare(x,y-130,10)
def boat(x,y,s):
 def pt(a,b):return x+a*s,y+b*s
 def line(a,b,c,e,k,w=1):ln(*pt(a,b),*pt(c,e),k,max(1,round(s*w)))
 def rect(a,b,w,h,k):box(*pt(a,b),w*s,h*s,k)
 for j in range(29):
  a=r.randrange(28,100);b=r.randrange(0,8)
  line(a,b,a+r.randrange(1,11),b,4 if j%3 else 5)
 poly(36,*pt(-43,-17),*pt(37,-14),*pt(31,0),*pt(-28,0))
 line(-39,-13,35,-11,28,4);line(-40,-17,36,-15,17)
 rect(-14,-34,34,17,39);rect(-17,-36,38,3,36)
 for a in [-12,-2,8]:rect(a,-32,7,9,104 if on else 3)
 rect(16,-46,7,12,36);rect(16,-46,7,3,28)
 line(-7,-36,-7,-64,36,2);line(-7,-59,-37,-17,39);line(-7,-59,30,-15,39)
 poly(28,*pt(-7,-63),*pt(8,-61+sin(q*5)*2),*pt(-7,-56))
 if sin(t*5)>0 or on:flare(*pt(-7,-65),3*s)
 for j in range(6):
  a=(q*13+j*4)%24;dot(*pt(20+a,-48-a*.8),s*(1+a*.14),S[2])
 for j in range(14):
  X=-38+(q*20+j*5)%78;line(X,2+sin(X)*2,X+4,2+sin(X)*2,5)
def flower(x,y,s):
 a=ease((q-18)/6);h=s*(44+23*a);X=x+s*(sin(q*2)*2-10*(1-a));Y=y-h
 ln(x,y,X,Y,76,round(6*s));ln(x+2*s,y,X+s,Y,108,round(2*s))
 for j in [-1,1]:
  poly(107,x,y-8*s,x+j*17*s,y-24*s,x+j*32*s,y-(20+12*a)*s,x+j*20*s,y-7*s)
  ln(x,y-8*s,x+j*27*s,y-(18+10*a)*s,109,round(s))
 for j in range(10):
  u=2*pi*j/10+q*.06;dx=cos(u)*s;dy=sin(u)*s
  X1=X+dx*22*a;Y1=Y+dy*21*a-(1-a)*s*5
  dot(X1,Y1,s*(6+5*a),98 if j%2 else 32,s*11);dot(X1,Y1-s,s*(5+4*a),126 if j%2 else 127,s*9)
  ln(X,Y,X1,Y1,128,max(1,round(s)))
 if a>.01:flare(X,Y,10*s*a)
 box(x-25*s,y,50*s,8*s,14);poly(20,x-23*s,y+8*s,x+23*s,y+8*s,x+17*s,y+31*s,x-17*s,y+31*s)
 box(x-14*s,y+10*s,29*s,3*s,21)
def robot(x,y,s):
 bounce=round(2*sin(q*3));look=ease((q-8.6)*1.8)-ease((q-10.7)*2)
 def B(a,b,w,h,c):box(x+s*a,y+s*b,s*w,s*h,c)
 for i in [-13,5]:B(i,17,9,12,36);B(i-1,25,13,5,40)
 B(-16,-3,32,24,36);B(-13,0,26,17,21);B(-9,1,20,13,22);B(-4,4,10,5,36);B(-3,5,8,2,L[2] if on else 100)
 for j in range(13):
  dy=sin(q*5-j*.43)*3;B(-16-j*2,-4+dy,3,6,27);B(-16-j*2,-4+dy,3,1,28)
 y+=s*(bounce-3*look)
 X=x+s*(9+sin(q*4)*3);ln(x,y-24*s,X,y-41*s,36,round(s*2));dot(X,y-41*s,s*3,100 if not on else 109)
 for a,b,w,h,c in [(-21,-27,42,27,36),(-17,-30,34,33,36),(-18,-25,36,24,21),(-15,-27,30,26,22),(-11,-27,22,2,104),(-13,-23,33,21,36),(-10,-21,28,16,0),(-20,-18,6,13,40),(-19,-17,3,9,43)]:B(a,b,w,h,c)
 for i in [-4,9]:
  H=1 if (q+.6)%3<.16 else 6
  B(i+look*3,-15-look*2,4,H,5 if not on else 104)
 B(-14,1,30,4,27);B(-11,1,23,1,28)
def panel():
 box(0,0,480,270,37)
 for x in [8,133,346]:
  box(x,9,118 if x!=133 else 205,248,40);box(x+4,14,109 if x!=133 else 196,238,39)
  for y in [22,238]:
   dot(x+12,y,4,42);ln(x+10,y+2,x+14,y-2,36)
 for i in range(7):
  box(25,141+i*12,78,7,36);box(28,147+i*12,70,1,41)
  box(362,45+i*26,81,18,36);box(365,48+i*26,round(9+65*(.5+.5*sin(q*4+i))),9,L[1] if on else 27)
 dot(66,76,43,36);dot(66,76,38,17)
 for i in range(13):
  a=pi*i/12;ln(66+30*cos(a),76-30*sin(a),66+35*cos(a),76-35*sin(a),20,2)
 a=2.9-2.55*spring((q-hit)/2)+.03*sin(q*9);ln(66,76,66+30*cos(a),76-30*sin(a),27,3);dot(66,76,5,36)
def frame(n):
 global d,q,t,r,cam,S,L,on,hit
 t=n/30;q=(n*12//30)/12;hit=cfg['contact'];on=t>=hit
 start,shot=max(i for i in cfg['shots'] if i[0]<=t);cam=round(27*ease((t-start)/4));r=random.Random(cfg['seed'])
 im=Image.new('L',(480,270));d=ImageDraw.Draw(im)
 L=cfg['signal'];S=cfg['warm' if t>=cfg['reveal'] else 'sky']
 if shot in ('wide','home','subject','keeper'):
  sky()
  if shot=='subject':
   if garden:flower(248-cam,202,2.15)
   else:boat((324 if not on else 275)-cam*4,214+6*sin(q*2.6),2.6)
  else:
   if on and garden:
    poly(107,84-cam,85,130-cam,85,408-cam,211,288-cam,211);poly(108,107-cam,85,118-cam,85,366-cam,207,338-cam,207)
   elif on:
    Y=152+46*sin(t*1.8);poly(L[1],106-cam,80,480,Y-27,480,Y+24);poly(L[2],106-cam,80,480,Y-17,480,Y-9)
   tower(106-cam,210);terrain(226,37,20,1)
   if garden:
    box(256-cam,227,172,13,20);box(255-cam,224,174,5,15);flower(344-cam,187,1.23)
   else:boat(420-cam-189*ease((q-20)/12),200+3*sin(q*3),.86)
   if shot=='keeper':robot(215-cam,179,4.2)
   elif shot=='home':robot(171-cam,201,1.8)
   else:robot(168-cam,197,1.1)
  for j in range(54):
   x=(r.randrange(560)-2*cam)%560-40;y=r.randrange(247,276)
   if garden:dot(x,y,16,6,9);ln(x,y,x+8,y-12,76,2)
   else:poly(36,x-38,270,x,y,x+23,270)
  if not garden and not on:
   for i in range(175):
    x=(r.randrange(500)-q*98)%500;y=(r.randrange(280)+q*203)%280;ln(x,y,x-3,y+6,3)
  if garden or on:
   for i in range(70):
    x=(r.randrange(500)+q*5)%500;y=(r.randrange(280)-q*9+sin(q+i)*4)%280
    if sin(q*2+i)>.1:box(x,y,2,2,L[2])
 elif shot=='switch':
  panel()
  box(189,48,100,174,36);box(197,56,84,158,40);box(213,64,52,143,37)
  for i in range(9):box(174,71+16*i,10,3,43)
  press=ease((q-hit)/.5);Y=83+103*press
  box(202,Y-16,74,33,36);box(205,Y-13,68,26,28);box(208,Y-11,62,6,132)
  X=round(202-225*(1-ease((q-hit+1.25)/1.25))-222*ease((q-hit-1)/.75)-16*sin(pi*ease((q-hit+1.7)/.45)))
  for w,c in [(45,36),(37,40),(25,41),(10,43)]:ln(-12,193,X-38,Y,c,w)
  for i in range(4):box(X-82+i*10,Y-18,5,37,39)
  box(X-42,Y-29,42,58,36);box(X-39,Y-25,36,50,22);box(X-35,Y-23,31,9,104)
  for j in [-1,1]:
   dy=j*(29-7*ease((q-hit+.16)/.16));box(X-13,Y+dy-6,43,13,36);box(X-10,Y+dy-4,36,8,43)
  if 0<=q-hit<.33:
   for i in range(15):
    a=r.random()*6.28;R=38+145*(q-hit);ln(230+R*cos(a),Y+R*sin(a),230+(R+9)*cos(a),Y+(R+9)*sin(a),104,2)
 else:
  panel()
  for radius,c in [(122,36),(115,41),(111,39),(96,36),(87,0)]:dot(237,134,radius,c)
  for i in range(36):
   a=i*pi/18;dot(237+103*cos(a),134+103*sin(a),3,43 if i%3==0 else 37)
  grow=ease((t-cfg['reveal'])/1.7)
  for i in range(12):
   a=i*pi/6+grow*2+q*.12
   def pt(rad,off):return (237+rad*cos(a+off),134+rad*sin(a+off))
   poly(41 if i%2 else 2,*pt(86,0),*pt(86,.51),*pt(8+58*grow,1.2),*pt(8+58*grow,.69))
   ln(*pt(86,0),*pt(8+58*grow,.69),5)
  flare(237,134,7+60*grow+sin(q*5)*3)
  if grow>.3:box(0,133,480,2,104)
 return im
if __name__=='__main__':
 sheet=Image.new('RGB',(1440,810))
 for i,t0 in enumerate([2,5,9,13,14,14.75,18,22,30]):
  sheet.paste(Image.fromarray(pal[np.asarray(frame(round(t0*30)))]),(480*(i%3),270*(i//3)))
 sheet.save(out/'board.png')
 if '--board' in sys.argv:sys.exit()
 mix(cfg,out)
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','480x270','-framerate','30','-i','-','-i',str(out/'mix.wav'),'-vf','scale=1920:1080:flags=neighbor','-c:v','libx264','-threads','4','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-af','loudnorm=I=-14:TP=-1.8:LRA=10','-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart',str(out/(name+'.mp4'))]
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 log=['frame\tseconds\tshot\tpose12\tcamera_px\tstate\tchanged_pixels\tsha256_native'];prev=None
 for n in range(cfg['duration']*30):
  a=np.asarray(frame(n));assert a.max()<134
  log.append(f'{n}\t{t:.5f}\t{max(i for i in cfg["shots"] if i[0]<=t)[1]}\t{n*12//30}\t{cam}\t{int(on)}\t{np.sum(a!=prev)}\t{hashlib.sha256(a.tobytes()).hexdigest()}')
  p.stdin.write(pal[a].tobytes());prev=a
 p.stdin.close();assert p.wait()==0
 (out/'frames.tsv').write_text('\n'.join(log)+'\n')

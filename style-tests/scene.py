"""The Latch. Geometry in native pixels, colors are semantic slots in a preset."""
import sys,json,random,math
from math import sin,cos,pi,exp
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pbs.engine.palette_candidate import CANDIDATE
from pbs.engine.motion import spring
from pbs.events import Action
B=json.loads(Path(__file__).with_name('beats.json').read_text())

def latch_action():
 up=B['latch_up']
 if isinstance(up,dict) and up['after']!='contact':raise ValueError('invalid latch anchor')
 duration=up['frames'] if isinstance(up,dict) else up-B['contact']
 a=Action(B['contact'],B['reach_frames'],duration,B['fps'])
 if a.contact-a.lead<B['beats'][1] or a.contact+a.settle>=B['beats'][2]:
  raise ValueError('latch action outside insert')
 return a
def ease(a):
 a=max(0,min(1,a));return a*a*(3-2*a)
def lerp(x,y,a):return x+(y-x)*a
def pt(x,y):return round(x*Z+X),round(y*Z+Y)
def box(x,y,w,h,c):
 a,b=pt(x,y);d.rectangle((a,b,a+max(1,round(w*Z))-1,b+max(1,round(h*Z))-1),c)
def line(x,y,u,v,c,w=1):d.line([pt(x,y),pt(u,v)],c,max(1,round(w*Z)))
def oval(x,y,w,h,c):
 a,b=pt(x-w,y-h);u,v=pt(x+w,y+h);d.ellipse((a,b,u,v),c)
def shape(c,*args):
 p=[pt(x,y) for x,y in zip(args[::2],args[1::2])];d.polygon(p,c)
def view(z=1,x=0,y=0):
 global Z,X,Y
 Z,X,Y=z,x,y
def glow(x,y,r):
 for k,f in enumerate([1,.69,.41,.19]):oval(x,y,r*f,r*f,32+k)
def sky():
 view()
 rng=random.Random(104)
 for y in range(211):
  level=(y/205)*4.85
  b=min(4,int(level));f=level-b
  threshold=(.13,.69,.37,.89)[y%4]
  c=2+b+(5 if day>threshold else 0)
  if 0<day<1:
   # A warm front advances from the horizon rather than blinking whole scanlines.
   c=2+b+5*int(day*1.24>(1-y/205)*.92+threshold*.075)
  box(0,y,480,1,c)
  if s['grain']>=2 and f>.79 and b<4:
   for x in range((y%2)*3,480,7):box(x,y,2,1,c+1)
 for j in range(135):
  x,y=rng.randrange(480),rng.randrange(155)
  if j/135>day:
   box(x,y,1,1,31 if j%4 else 35)
   if j%21==0 and sin(w*3+j)>.1:line(x-1,y,x+1,y,35)
 mx=353-round(cam*.2);my=54+round(day*23)
 if s['rim']:
  oval(mx,my,44,44,4 if day<.55 else 9)
 oval(mx,my,29,29,31 if day<.6 else 11)
 oval(mx-8,my-6,26,26,3 if day<.6 else 8)
 for j in range(19):
  x=(rng.randrange(640)-round(w*(1+j%3))-cam*.4)%640-95;y=rng.randint(54,158)
  k=4+int(y>116)+5*int(day>.55)
  for i in range(6):
   h=rng.randint(1,6);width=rng.randint(9,54)
   box(x+i*7,y-h,width,h,k);box(x+i*7,y,width,1,min(11,k+1))
 for j in range(3):
  for x in range(-4,485,2):
   u=x+cam*(.2+j*.15)
   y=162+j*16+sin(.021*u+j*2)*15+sin(.059*u+j)*6+sin(.21*u)*2
   box(x,y,2,260-y,[4+5*int(day>.54),13,12][j])
   if j==1 and rng.random()<.45:
    h=rng.randrange(5,22);shape(13,x-4,y+3,x,y-h,x+4,y+3)
 box(0,213,480,57,12)
 for j in range(350):
  x=rng.randrange(480);y=rng.randint(208,270)
  box(x,y,rng.randint(1,12),1,13 if j%3 else 1)
 if s['rim']:
  for j in range(160):
   x=rng.randrange(480);y=round(97-.21*x+rng.gauss(0,14))
   box(x,y,1,1,5 if not lit else 10)
 if s['foliage']:
  for j in range(95):
   x=rng.randrange(480);y=28-42*sin(pi*x/480)+rng.randint(-8,9)
   oval(x,y,16,13,1)
   for k in range(9):box(x+rng.randrange(-10,12),y+rng.randrange(7,21),2,rng.randint(2,6),[12,13,14,15][k%4])
def grass(front=False):
 rng=random.Random(417)
 for i in range(270 if front else 165):
  x=rng.randrange(-30,510)-round(cam*(1.5 if front else .7))
  y=rng.randrange(246,283) if front else rng.randrange(197,221)
  h=rng.randrange(5,28) if front else rng.randrange(3,12)
  dx=round(sin(w*4+x*.06)*h*.31)+3
  c=0 if front and i%3 else 13+(i%3)
  shape(c,x-2,y,x+dx,y-h,x+1,y)
  if i%8==0:line(x+dx,y-h,x+dx+2,y-h-5,20 if lit else 14,2)
def shed(opening):
 # asymmetric gambrel roof, hand-hewn planks and braces
 box(42,107,155,111,0)
 for i in range(15):
  x=45+i*10;c=17+i%2 if i%4 else 16
  box(x,108,9,105,c)
  for k in range(3):
   y=116+(i*13+k*31)%80
   box(x+2+k*2,y,1,10+i%9,16 if k!=1 else 19)
 shape(16,42,110,99,47,195,109)
 for j in range(7):
  y=66+j*6;line(88-j*5,y,121+j*9,y,17,3)
 oval(104,89,14,14,0);oval(104,89,11,11,4 if not lit else 33)
 line(104,76,104,101,16,2);line(91,89,117,89,16,2)
 shape(0,22,119,62,57,98,35,170,65,214,119,201,125,160,78,98,49,72,70,35,124)
 for x,y,u,v in [(25,116,67,62),(67,62,98,42),(98,42,165,71),(165,71,209,117)]:
  line(x,y,u,v,17,7);line(x,y-4,u,v,20 if lit or s['rim'] else 19,2)
  for j in range(0,10,2):line(lerp(x,u,j/10),lerp(y,v,j/10),lerp(x,u,j/10)-2,lerp(y,v,j/10)+5,0)
 if s['grain']>=2:
  for i in range(46):
   x=54+(i*17)%129;y=113+(i*31)%96;box(x,y,3,1,19)
 if s['rim']:
  line(99,38,166,67,34 if lit else 31,2);line(166,67,211,116,34 if lit else 31,2)
 box(49,117,142,6,16);box(55,130,42,42,0)
 for i in range(2):
  for j in range(2):
   box(59+i*18,134+j*18,15,15,32 if lit else 3)
   line(59+i*18,144+j*18,67+i*18,134+j*18,33 if lit else 4)
 box(51,171,51,4,19);box(110,123,76,95,16);box(114,127,68,89,0)
 if opening>.12:
  for j in range(9):
   box(118+j*6,134+(j*13)%40,1,14,1)
  box(121,198,27,15,16);line(121,199,147,212,17,2)
 width=round(66*(1-opening))
 if width>1:
  box(115,128,width,86,18)
  for i in range(6):line(115+width*i/6,128,115+width*i/6,213,16)
  for j in [136,199]:box(115,j,width,6,19)
  line(115,200,115+width,139,17,5)
  line(111+width,171,111+width,184,0,3)
  line(110+width,175,101+width,175-8*int(t>=4.5),30,3)
  if s['rim'] or lit:box(114+width,128,2,85,20)
 box(104,215,84,4,19)
def lantern(x,y,z,light):
 global Z,X,Y
 old=(Z,X,Y);a,b=pt(x,y);view(Z*z,a,b)
 oval(0,-14,6,7,0);oval(0,-14,4,5,18 if light else 3)
 box(-10,-10,21,24,0);box(-8,-8,17,19,33 if light else 3)
 if light:
  oval(0,1,6,8,34);oval(0,1,3,6,35)
 else:line(-6,3,0,-6,30,2)
 for i in (-7,7):line(i,-8,i,11,29 if not light else 32)
 shape(0,-13,-9,-5,-16,5,-16,13,-9);box(-11,-10,22,2,20 if light else 30)
 box(-11,12,23,4,16);box(-9,12,17,1,20)
 view(*old)
def face(x,y,size,expression,flip=1):
 # Hood seams, separate curls, brows, lids and cheek clusters
 global Z,X,Y
 old=Z,X,Y;a,b=pt(x,y);view(Z*size,a,b)
 o=s['outline'];r=1 if flip==1 else -1
 oval(0,0,22+o,23+o,0 if o else 21)
 oval(0,0,22,23,21);oval(-2,-2,19,21,22);oval(-3,-4,17,19,23)
 shape(23,-17,-13,-12,-23,-3,-26,10,-22,16,-13)
 line(-11,-20,-2,-23,24,2);line(-2,-23,8,-20,24)
 oval(r*4,2,17,18,0);oval(r*5,4,15,15,25);oval(r*6,4,13,14,26)
 oval(r*8,4,11,12,27)
 for i in range(6):
  u=-9+i*5;oval(u*r,-9+(i%3),5,5+(i%2)*2,16);line(u*r-2,-11,u*r,-12,18)
 for u in (-1,12):
  xx=r*(u+1)
  if expression==2:
   line(xx-2,4,xx,2,0);line(xx,2,xx+2,4,0)
  else:
   h=4 if expression==1 else 3
   oval(xx,3,2,h,0);box(xx,1,1,2,35)
  line(xx-2,-4-(expression==1),xx+2,-5-(expression==1),16)
 for i in range(3):box(r*(-5+i*2),8-i%2,1,1,25)
 if expression==1:oval(7*r,12,2,2,16)
 elif expression==2:
  line(3*r,11,6*r,13,0);line(6*r,13,10*r,10,0);line(6*r,14,8*r,14,28)
 else:line(5*r,12,8*r,12,16)
 if lit or s['rim']:line(16*r,-14,21*r,-4,34 if lit else 31,2);line(21*r,-4,21*r,5,35 if lit else 31)
 view(*old)
def traveler(x,y,size,turn=1,lift=0,walk=0):
 global Z,X,Y
 old=Z,X,Y;a,b=pt(x,y);view(Z*size,a,b)
 for j in [-1,1]:
  xx=8*j+walk*j;line(7*j,-24,xx,-5,0,8);box(xx-4-(turn<0)*4,-6,13,6,0);box(xx-4,-6,8,2,19)
 shape(0,-13,-52,13,-52,21,-15,-21,-15)
 shape(22,-11,-50,11,-50,18,-18,-17,-18)
 shape(23,-3,-50,10,-49,17,-19,0,-19)
 line(2,-40,3,-20,24);box(6,-31,6,4,21)
 for i in range(8):
  xx=-turn*(11+4*i);yy=-49+round(3*sin(w*5-i*.63))
  box(xx,yy,5,7,21);box(xx,yy,5,2,24)
 face(0,-67+round(sin(q*3)*.8),.94,2 if lit else 0,turn)
 box(-15,-50,31,6,21);box(-13,-50,26,2,24)
 arm=turn
 if lift>.99:arm=1-2*ease((q-13.18)/.54)
 hand=(arm*(16+lift*22),-25-lift*58+12*sin(pi*ease((q-13.18)/.54)))
 line(11*turn,-43,*hand,0,10);line(11*turn,-43,*hand,23,7);oval(*hand,5,5,27)
 view(*old)
def insect(x,y,size,clock,tail=True):
 if tail:
  for j in range(s['trail'],0,-1):
   u,v=path(clock-j*.024);oval(u,v,max(1,4-j*.32),max(1,3-j*.25),36 if j>2 else 37)
 h=.28+.72*abs(sin(clock*17))
 for side in [-1,1]:
  k=size*side
  shape(36,x,y,x+14*k,y-13*h*size,x+11*k,y-2*h*size,x+6*k,y+5*size)
  shape(37,x,y,x+11*k,y-10*h*size,x+6*k,y+2*size)
  line(x,y,x+7*k,y-5*h*size,38)
 oval(x,y,2*size,5*size,38)
def path(a):
 f=max(0,min(1,(a-4.95)/2.02))
 k=f**(1.35-s['speed']*.56)
 return 145+390*k,171-106*sin(k*pi)-45*k+26*sin(k*2*pi)
def insert(sparks=True):
 view(1.07,-15-cam,-10)
 rng=random.Random(91)
 for i in range(-1,10):
  x=i*61;box(x,0,61,300,16);box(x+3,0,56,300,17+i%2)
  box(x+4,0,2,300,19)
  for j in range(22):
   u=x+rng.randint(6,55);v=rng.randrange(310)
   line(u,v,u+1,v+rng.randrange(9,69),16 if j%3 else 19)
  oval(x+24,i*61%256,7,16,16);oval(x+24,i*61%256,4,11,17)
 box(302,0,10,300,0)
 for x in [112,321]:
  box(x,85,55,108,0);box(x+3,88,49,101,29);box(x+3,88,48,3,31)
  for y in (99,177):
   oval(x+24,y,6,6,0);oval(x+24,y-1,4,4,30);line(x+21,y+2,x+27,y-3,29)
 action=latch_action()
 elapsed=n-action.contact
 local=action.tick(n,s['draw'])
 rise=1 if elapsed>=action.settle else ease(local*action.fps/action.settle)
 dy=-60*rise
 line(139,139,348,139+dy,0,24);line(139,137,348,137+dy,29,19);line(140,129,348,129+dy,31,3)
 oval(140,139,12,12,0);oval(140,139,8,8,30);oval(139,137,4,4,31)
 box(337,144,23,17,0);box(339,144,18,12,30)
 reach=ease(1+local/(action.lead/action.fps-s['wait']))
 if elapsed<0:reach*=.90
 x=round(lerp(-83,249,reach));y=round(lerp(239,139,reach)-28*sin(reach*pi)+dy*110/209)
 grip=ease(1+local/.27)
 shape(0,x-260,y+124,x-80,y-1,x-20,y+61,x-178,y+187)
 shape(22,x-260,y+130,x-81,y+4,x-26,y+60,x-182,y+185)
 shape(23,x-260,y+131,x-82,y+5,x-72,y+19,x-242,y+151)
 line(x-84,y,x-30,y+65,21,17);line(x-79,y,x-25,y+64,24,5)
 shape(25,x-68,y+6,x-39,y-24,x+14,y-27,x+38,y,x+22,y+27,x-30,y+49)
 shape(26,x-64,y+5,x-36,y-24,x+14,y-24,x+36,y,x+21,y+22,x-29,y+44)
 for j in range(4):
  u=x-27+j*15;v=y-21+abs(1-j)*3
  tip=u+round((1-grip)*24);ty=v+round(19*grip-26*(1-grip))
  line(u,v,tip,ty,25,17);line(u,v,tip,ty,27,13);oval(tip,ty,6,6,27);line(tip-3,ty,tip+2,ty,28,2)
 line(x-45,y+7,x+4,y+8,25,22);line(x-46,y+4,x+4,y+5,27,18);oval(x+5,y+5,9,9,27);box(x,y,10,6,28)
 if sparks and 0<=elapsed<5:
  for j in range(4):
   angle=-.55-j*.45;u=303+cos(angle)*(28+elapsed);v=116+sin(angle)*(28+elapsed)
   line(u,v,u+cos(angle)*12,v+sin(angle)*12,35,2)
def draw(preset,frame):
 global s,n,t,q,w,m,lit,day,cam,d,Z,X,Y
 s=preset;n=frame;t=n/30;lit=n>=B['reveal'];day=ease((t-10.24)/2.24)
 beat=max(i for i,v in enumerate(B['beats']) if v<=n)
 def tick(rate):return (n*rate//30)/rate
 q,w,m=[tick(s[k]) for k in ['draw','wind','flight']]
 if beat==1:q=B['contact']/30+latch_action().tick(n,s['draw'])
 cam=round(s['pan']*ease((t-B['beats'][beat]/30)/2.3)) if beat not in [4,5] else 0
 im=Image.new('L',(480,270),1);d=ImageDraw.Draw(im)
 sky();grass()
 if beat in (0,4,5):
  z=s['scale'];view(z,240*(1-z)-cam,215*(1-z))
  shed(.97 if beat else 0)
  box(313,123,9,98,16);box(315,125,3,94,19);box(282,120,44,7,16);line(316,148,295,125,18,5)
  line(283,128,283,139,29,3)
  lift=ease((q-12.5)/.55);turn=-1 if q>=13.5 or beat==0 else 1
  walk=ease((q-13.5)/1.3)
  x=241+10*lift-51*walk
  bob=round(sin(q*14)*2) if 13.55<q<14.65 else 0
  if lit:
   shape(1,x-9,216,x+9,216,x-19,229,x-104,239,x-97,231)
   shape(1,317,219,325,219,387,235,367,235)
  traveler(x,215+bob,.86,turn,lift,round(6*sin(q*14)) if bob else 0)
  arc=ease((q-13.18)/.54)
  lx=283 if q<13.1 else x+(1-2*arc)*32
  ly=157 if q<13.1 else 157-8*sin(pi*ease((q-13.05)/.28))+10*sin(pi*arc)+bob
  # Carry by hoop after lifting the container off the hook.
  if q>=13.05:line(lx,144+10*sin(pi*arc)+bob,lx,ly-16,26,4)
  lantern(lx,ly,1,lit)
  if beat==4 and not lit:
   a=ease((m-9.5)/.7);insect(390-107*a,72+84*a-12*sin(pi*a),.8,m,False)
  if lit:lightpos=pt(lx,ly)
  view();grass(True)
 elif beat==1:insert()
 elif beat==2:
  # One trajectory. Change lens and re-anchor the path at the cut.
  z=1.37 if n<174 else 1.18
  view(z,172-148*z-cam if n<174 else 302-280*z-cam,148-153*z if n<174 else 102-87*z)
  shed(min(.99,.95*spring(max(0,q-4.5)*(.92+s['speed']*.7),1.05,.6)))
  traveler(237,217,.89,-1)
  if m>=4.95:
   u,v=path(m);insect(u,v,1+1.15*ease((m-5.7)/.55),m)
   if s['flash'] and 184<=n<187:line(u-78,v+6,u,v,37,4)
  view();grass(True)
 elif beat==3:
  view();z=4.3*s['face']
  for j in range(20):oval((j*163)%480,(j*47)%270,1+j%5,1+j%5,5)
  x=218+cam
  shape(21,x-152,270,x-88,196,x+72,191,x+134,270)
  shape(22,x-117,270,x-74,198,x+60,197,x+90,270)
  pose=1 if q<7+s['hold']+.25 else (0 if q<8.22 else 2)
  face(x,118+round(6*ease((q-7.9)/.36)),z,pose)
  shape(21,x-118,192,x+23,212,x+105,189,x+85,233,x-26,248,x-103,226)
  line(x-98,206,x+17,222,24,6)
  insect(385+28*sin(m*3),94+33*sin(m*4),1.5,m,False)
 a=np.array(im)
 if not s['outline'] and not s['grain']>1:
  # Low-contrast contour values leave interiors readable.
  a[a==0]=1
 if s['outline']==2 and s['grain']==0:
  # Deliberately coarser ink along structural seams.
  stroke=(a==0)
  a[:,1:][stroke[:,:-1]]=0
 if lit:
  u,v=lightpos;dist=np.hypot(GX-u,GY-v)
  radius=round(195*ease((t-10.17)/.75))
  # Palette-only, surface-selective reflected light and spill.
  for band in (1,2,3):
   mask=(dist+NOISE*9<radius*(1.32-.32*band))&(a>=12)&(a<32)&((a<21)|(band==1)|(dist<26))
   a[mask]=RAMP[a[mask]]
  # Soft dithered light behind the glass, restricted to its immediate halo.
  halo=(a>=2)&(a<=11)&(dist<min(radius,38))&(NOISE<(1-dist/38)*.63)
  a[halo]=34
  for rad,c in [(9,33),(6,34),(3,35)]:a[dist<rad]=c
 if s['grain']:
  mask=(NOISE<s['grain']*.006)&(a>1)&(a<32)
  a[mask]=RAMP[a[mask]]
 if s['dark'] and 206<=n<210:a[:]=0
 if s['flash'] and n==186:a[:]=35
 return a,(beat+1,round(q,4),round(m,4),round(w,4),cam,int(lit),int(beat==3 and q<7+s['hold']+.25),int(s['flash'] and 184<=n<187))
GY,GX=np.ogrid[:270,:480]
NOISE=np.random.default_rng(6).random((270,480))
RAMP=np.arange(39,dtype='uint8')
for start,stop in [(1,6),(7,11),(12,15),(16,20),(21,24),(25,28),(29,31),(32,35)]:RAMP[start:stop]+=1
RAMP[[6,15,20,24,28,31]]=[10,15,33,24,28,34]
def palette(p):
 assert 24<=len(set(p['colors']))<=45 and len(CANDIDATE)==134
 return np.asarray(CANDIDATE,dtype=np.uint8)[p['colors']]

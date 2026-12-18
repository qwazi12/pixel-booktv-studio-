from pbs.episode import Episode
from pbs.stages import compose as C
import episodes.delivery.shots as S
from episodes.delivery.shots import b,l,o,p,P,T,ease,scene,spec,Image,ImageDraw,np,random,sin,pi,X,Y
from functools import lru_cache
import subprocess as sp,sys
from multiprocessing import Pool
@lru_cache(None)
def dock():
 S.canvas(c=30);r=random.Random(483)
 M=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])[Y%4,X%4]/16
 def ramp(a,cols):
  k=np.clip(a+M,0,len(cols)-1).astype(int)
  S.im=Image.fromarray(np.array([P[i] for i in cols],dtype='uint8')[k]);S.d=ImageDraw.Draw(S.im)
 ramp((Y-15)/25,[0,114,119,120,130,131,132])
 for j,c in enumerate([119,114,30,0]):
  x=-10
  while x<480:
   w=r.randint(8,28);y=r.randint(57+j*20,112+j*15)
   if 80<x<120 and j==1:y=31
   b(x,y,w,190-y,c);b(x+3,y-5,w-6,6,c);l(x+5,y-13,x+5,y,c)
   if r.random()<.38:b(x+5,y-14,1,2,126)
   for i in range(x+2,x+w-1,4):
    for h in range(y+3,168,5):
     if r.random()<.16:b(i,h,1,2,r.choice([130,23,120,3]))
   x+=w+r.randint(1,6)
 for x in [51,148,346,431]:
  b(x,0,7,180,37);b(x,0,1,164,119)
 b(0,155,480,6,37);b(0,156,480,1,120)
 for x in range(0,480,15):b(x,159,2,25,37)
 b(0,177,480,12,37);b(0,179,480,2,1)
 b(0,189,480,81,0)
 for i in range(-15,16):l(120+i*24,189,120+i*91,270,37,2)
 for y in [190,195,203,215,234,263]:
  b(0,y,480,2,37);b(0,y+2,480,1,1)
 for j in range(480):
  x=r.randrange(480);y=r.randrange(190,270);b(x,y,r.randint(1,6),1,r.choice([1,38]))
 for flip in [0,1]:
  def beam(x,y,w,h,c):b(480-x-w if flip else x,y,w,h,c)
  for x,w,h,c in [(0,45,195,36),(44,13,195,38),(57,2,196,2),(0,70,29,37),(0,66,14,1),(0,69,5,36)]:
   beam(x,0,w,h,c)
  for j in range(55):beam(58+j,28,1,55-j,37)
  for j in range(7):beam(12,35+j*20,25,13,0)
  for j in range(3):beam(46+j*4,39,2,115,0)
  for x,y in [(4,153),(63,162),(7,110)]:
   beam(x,y,58,43,37);beam(x+2,y+1,54,39,1);beam(x+3,y+3,52,36,38)
   for k in [5,46]:beam(x+k,y,5,42,0)
   beam(x+14,y+7,17,6,40)
 b(0,0,480,25,36);b(0,24,480,4,0)
 for x in range(0,480,52):l(x,0,x+27,23,0,4);l(x+27,23,x+52,0,0,4)
 for x in [127,353]:
  l(x,0,x,55,36,2);b(x-9,49,19,6,37);b(x-7,55,15,2,23)
 for x in [222,268]:l(x,0,x,57,36,2)
 b(207,50,77,10,37);b(212,52,67,2,40);b(210,60,71,3,104)
 a=np.array(S.im)
 glow=np.clip((34+(Y-60)*.47-abs(X-245))/33,0,1)*np.clip((224-Y)/184,0,.65)*(Y>62)
 glow+=np.exp(-((X-245)/109)**2-((Y-213)/13)**2)*.91
 for k,c in enumerate([114,129,130,14]):
  a[glow*3.3>M+k+.03125]=P[c]
 S.im=Image.fromarray(a);S.d=ImageDraw.Draw(S.im)
 for x,w in [(179,18),(302,17),(245,44)]:
  S.d.ellipse((x-w,211,x+w,218),P[37])
  p(37,(x-9,214),(x+9,214),(x+9+(x-245)//2,232),(x-8+(x-245)//2,232))
 for j in range(2):
  y=247+j*9;b(0,y,480,5,37);b(0,y,480,1,40)
  for x in range(-10,480,23):b(x+j*9,y,6,5,36)
 return S.im.convert('RGBA')
def shot(t):
 u=int(t*12)/12;q=ease((t-2.8)/3.7)
 S.im=dock().copy();S.d=ImageDraw.Draw(S.im)
 for j in range(30):
  x=int(190+j*79%115+4*sin(u+j));y=68+int((j*47+u*6)%99)
  if abs(x-245)<30+(y-60)*.33:b(x,y,1,1,17 if j%4==0 else 120)
 for i in range(7):
  x=int(60+(i*67+u*16)%352);y=74+i*9
  if x<161 or x>336:b(x,y,6,1,23);b(x-6,y,5,1,13)
 # the clerk asks, then bends to read
 scene.state['rim']='holo'
 a=T.pose_for({'pose':'reach','at':.5},min(u,2.9-u))
 a['lean']+=7*ease((u-4.45)/.7)
 T.put(S.im,T.figure(spec,'clerk',a,2,1.55<u<1.7 or 4.45<u<4.6),179,215)
 # shipping case and brass fittings
 b(208,165,74,50,18)
 for j in range(5):
  y=166+j*9;b(210,y,70,8,13);b(210,y,70,1,14)
  for i in range(5):b(212+(i*37+j*7)%54,y+2+i,8,1,12 if i%2 else 20)
 for x in [214,270]:
  b(x,165,6,49,37);b(x+1,165,4,48,40)
  for y in [169,205]:b(x+2,y,2,2,16)
 b(208,164,74,4,18);b(209,164,72,1,22);b(240,167,10,8,20);b(241,168,8,3,23)
 S.d.fontmode='1';S.text(244,190,'07',17,16)
 lift=ease((u-3.5)/.95);rot=ease((u-3.95)/.87)
 y=round(162-26*lift+3*ease((u-4.45)/.35));h=round(20*rot)
 b(207,y-h-2,76,5+h*2,18);b(208,y-h-2,74,2,16);b(208,y-h,74,2*h+2,14)
 if h>2:
  b(211,y-h+1,68,2*h-1,0)
  for i in range(214,277,6):b(i,y-h+1,1,2*h-1,1)
  for i in range(y-h+3,y+h,5):b(211,i,68,1,1)
  for x in [224,266]:
   b(x-3,y-h//2,7,h,4);b(x-2,y-h//2,5,h,0)
   for k in [-1,1]:b(x-5,y+k*(h//2),11,2,5)
  b(227,y-2,36,5,4);b(227,y-1,36,3,0)
  for r,c in [(h*.65,5),(h*.56,0),(h*.46,3),(h*.39,0)]:o(245,y,int(r),c)
  for j in range(8):l(245,y,245+int(h*.44*sin(j*pi/4)),y+int(h*.44*sin((j+2)*pi/4)),4)
  o(245,y,2,104)
 a=T.pose_for({'pose':'idle'},u);g=ease((u-2.72)/.72)
 a['lean']=g*(12-12*lift);from pbs.engine.motion import ik2
 sx=2+32*sin(a['lean']*pi/180)
 a1,a2,_=ik2((sx,-30-a['breath']*1.2),(6+15*g,-7+(y+9*rot-174)*g),13,11,-1)
 a['near_arm']=(a1,a2-a1)
 T.put(S.im,T.figure(spec,'traveller',a,2,2.5<u<2.65 or 5.75<u<5.9),302,215,True)
 return dict(layers=[(S.im,1,0,0)],cam=(241+4*q,139+8*q,1.06+.53*q),bloom=.32,gain=(.96,.92,1))
def init():
 C.setup(Episode('episodes/delivery'));C.SHOTS=[(0,7.6,shot,[],'dusk')]
if __name__=='__main__':
 init()
 if len(sys.argv)==1:
  for i in [30,104,127,160]:Image.fromarray(C.frame(i)).save(f'dock{i}.png')
 else:
  with Pool(4,initializer=init) as pool:
   proc=sp.Popen('ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 30 -i - -ss 80.133333 -t 7.6 -i'.split()+['The Last Delivery.mp4']+' -map 0:v -map 1:a -af afade=in:d=0.08,afade=out:st=7.5:d=0.1 -c:a aac -b:a 192k -c:v libx264 -preset fast -crf 15 -pix_fmt yuv420p -movflags +faststart Reveal.mp4'.split(),stdin=sp.PIPE)
   for buf in pool.imap(C._frame_bytes,range(228)):proc.stdin.write(buf)
   proc.stdin.close();assert proc.wait()==0

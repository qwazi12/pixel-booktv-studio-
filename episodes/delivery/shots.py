from PIL import Image,ImageDraw,ImageFont
from pbs.engine.palette_candidate import CANDIDATE as P
import numpy as np,random,math,subprocess as sp,sys
from math import sin,cos,pi
from functools import lru_cache
W,H=480,270
def canvas(w=480,h=270,c=36):
 global im,d
 im=Image.new("RGB",(w,h),P[c]);d=ImageDraw.Draw(im);d.fontmode='1'
def b(x,y,w,h,c):
 if min(w,h)>0:d.rectangle((int(x),int(y),int(x+w-1),int(y+h-1)),P[c])
def l(x,y,X,Y,c,w=1):d.line((int(x),int(y),int(X),int(Y)),P[c],w)
def o(x,y,r,c):d.ellipse((int(x-r),int(y-r),int(x+r),int(y+r)),P[c])
def p(c,*v):d.polygon(v,fill=P[c])
@lru_cache(None)
def ft(sz,serif):
 from pbs.engine.pix import _find_font
 return ImageFont.truetype(_find_font(),sz)
def text(x,y,s,c=23,sz=10,ser=False):d.text((x,y),s,font=ft(sz,ser),fill=P[c],anchor='mm')
def ease(x):x=min(1,max(0,x));return x*x*(3-2*x)
def rain(t,n=175):
 for i in range(n):
  x=(i*79-int(t*(19+i%4*7)))%490;y=(i*41+int(t*(120+i%17*9)))%270
  l(x,y,x-2,y+8,3 if i%7==0 else 2)
@lru_cache(None)
def towers(j):
 global im,d
 save=im,d
 canvas(700,270);r=random.Random(j+13)
 for x in range(0,700,13+j*10):
  y=r.randrange(23+32*j,112+40*j);w=r.randrange(14,37)+j*8
  c=[2,1,0][j]
  b(x,y,w,270,c);b(x+3,y-5,w-9,7,c);b(x+6,y-16,2,15,c);b(x,y,2,255,c+1)
  for a in range(x+4,x+w-3,5):
   for u in range(y+3,247,7):
    if r.random()<.62:b(a,u,3,2,r.choice([c+1,c+1,3,4,22 if j else 4]))
  if j:b(x+6,y-16,2,2,28)
 mask=im.convert('L').point(lambda x:255 if x>14 else 0)
 res=im,mask;im,d=save;return res
def freighter(x,y):
 for a in (42,33,25,19):b(x-95-a,y-4,a,7,3 if a>25 else 5)
 p(36,x-101,y-16,x+60,y-16,x+94,y+2,x+80,y+13,x-90,y+13)
 b(x-75,y-29,34,17,0);b(x-73,y-27,30,2,4);b(x-71,y-24,18,4,23)
 b(x-64,y-41,2,14,37);o(x-63,y-41,1,28)
 for i in range(7):
  a=x-89+21*i;b(a,y-14,19,19,40);b(a,y-14,19,3,42);b(a+2,y-9,15,11,1);b(a+3,y-7,2,8,2);b(a+1,y+7,16,2,22)
 p(41,x+60,y-15,x+87,y,x+60,y);b(x+61,y-5,14,3,5);b(x-102,y-11,7,18,4)
def port(t,ship=True):
 b(0,0,480,270,3);o(350,81,63,4);o(370,73,52,3)
 for j in range(3):
  a,m=towers(j);im.paste(a,(-int(t*(2+j*3))%160-160,0),m)
 if ship:freighter(int(t*39-42),92+3*sin(t))
 for x in (-7,437):
  b(x,0,42,259,36);b(x+5,0,4,233,1)
  for y in range(0,230,19):b(x+13,y,20,3,39)
 for y in (24,183):
  b(0,y,480,5,36)
  for x in range(0,480,32):l(x,y,x+15,y+16,37,3);l(x+15,y+16,x+32,y,37,3)
  b(0,y+16,480,4,36)
 b(0,202,480,68,37)
 for i in range(185):
  x=(i*63)%480;y=205+(i*13)%44;b(x+int(4*sin(t*5+i)),y,2+i%18,1,[0,1,2,21][i%4])
 rain(t)
def desk(t):
 port(t,False)
 for x in (35,318,459):b(x,0,10,213,36);b(x+9,0,2,205,21)
 b(0,179,480,85,18);b(0,179,480,7,14);b(0,192,480,2,20)
 for i in range(14):b((i*77)%480,196+i*3,40,1,12)
 b(41,138,97,41,36);b(44,141,91,30,40);b(49,146,80,18,0)
 text(89,155,'BAY  07',5)
 b(76,25,3,39,36);p(36,38,80,59,56,95,56,115,80);b(39,79,76,3,23)
 for i in range(6):l(42+i*13,83,15+i*24,177,21)
def ledger(t,n,sketch=False):
 b(0,0,480,270,12)
 for j in range(28):b(j*73%440,j*11,90,1,13)
 b(47,18,386,236,18);b(53,14,374,231,14);b(60,18,361,217,16);b(67,22,347,209,17)
 for x in range(85,409,12):b(x,33,1,186,16)
 for j in range(15):b(76,40+j*12,328,1,16)
 if sketch:
  text(236,52,'RESONANCE   /   LOADED HULL',12,12)
  for x in [114,128,347,362]:l(x,78,x,184,13,2)
  for j in range(int(210*ease(t/3))):
   y=132+int(sin(j*.27)*sin(pi*j/210)**2*34);l(130+j,y,131+j,132+int(sin((j+1)*.27)*sin(pi*(j+1)/210)**2*34),1,2)
  text(235,201,'TRANTOR    •    DOCK 07',13,9)
  x=130+int(210*ease(t/3));y=132+int(sin((x-130)*.27)*sin(pi*(x-130)/210)**2*34)
 else:
  text(232,50,'FREIGHT    /    ARRIVALS',12,13)
  for x in (165,280,367):b(x,66,1,149,14)
  for j in range(8):
   y=79+j*18;text(118,y,'0%d : 40'%(j+1),13,10);text(221,y,'TF–%04d'%(8132+j),1,11)
   if j<8-n:text(325,y,str(8712-j*61),1,11)
   elif j<7 or t>1.3:b(313,y-1,23 if j<7 else int(ease((t-1.3)*3)*23),3,27)
  x=313+int(ease((t-1.3)*3)*23);y=205
 if t<4:
  x+=int(35*ease(t-3));y-=int(33*ease(t-3))
  l(x,y,x+87,y-108,12,8);l(x+6,y-8,x+85,y-107,22,6);l(x+7,y-9,x+85,y-107,23,2)
  p(56,x+28,y-53,x+68,y-73,x+150,y-59,x+161,y+14,x+68,y+18,x+48,y-7)
  l(x+33,y-41,x+79,y-51,59,16);l(x+24,y-29,x+52,y-10,57,12)
def dial(t,mode):
 b(0,0,480,270,37)
 for j in range(23):b(0,10*j,480,2,39)
 for x in (22,410):
  b(x,20,46,230,0)
  for j in range(22):b(x+6,30+9*j,34,4,2 if j<10 else 3)
 for r,c in [(138,36),(129,41),(125,39),(116,36),(109,21),(106,17),(99,16)]:o(240,164,r,c)
 for j in range(41):
  a=pi*(1.13+j*.0185);l(240+94*cos(a),164+94*sin(a),240+(81 if j%5==0 else 88)*cos(a),164+(81 if j%5==0 else 88)*sin(a),12 if j<33 else 27,2)
 a=pi*(1.14+.58*mode*ease(t*.65)+.012*sin(t*15));l(240,164,240+87*cos(a),164+87*sin(a),27,3)
 o(240,164,10,12);o(240,164,6,22)
 b(191,184,98,24,36);text(240,195,'%05d T'%int(8250*mode*ease(t*.65)),23,14)
 text(240,130,'LOAD',12,10)
def glass(t,shake):
 desk(t);b(0,0,480,178,0)
 for i in range(60):
  x=i*137%480;y=i*79%168;o(x,y,2+i%5,[1,2,3,21][i%4])
 rain(t);b(0,178,480,10,14)
 for x in (176,303):l(x,60,190+(x-176)*.78,207,5,3)
 p(2,182,118,296,118,285,203,193,203)
 for x in range(182,296):
  y=118+int(sin(x*.22+20*t)*shake*4)
  b(x,y,1,10,3);b(x,y,1,2,5)
 b(176,58,128,3,5);b(188,204,104,5,4);b(195,128,3,61,5);b(201,128,1,34,4)
 for j in range(6):o(211+12*j,195-(j*17+int(t*12))%59,1,5)
def pump(t,plan):
 b(0,0,480,270,18)
 for j in range(9):b(0,32*j,480,30,12);b(0,32*j,480,2,13)
 b(46,27,388,215,20);b(52,33,376,203,0 if plan else 36)
 if plan:
  for x in range(60,428,12):b(x,33,1,203,1)
  for y in range(39,237,12):b(52,y,376,1,1)
  text(240,51,'PUMP   •   SECTION  04',5,10)
  for x,y in [(159,99),(287,106),(220,183)]:
   l(x,y,x+52,y-24,4);b(x+52,y-25,35,2,5)
 c=[18,20,21,22,23,17] if not plan else [0,1,2,3,4,5]
 for x in (131,311):
  for j in range(5):b(x+j*3,85,38-j*6,102,c[j])
  for y in (81,164):
   b(x-8,y,54,12,c[2]);b(x-8,y,54,3,c[5])
 for j in range(4):b(150,119+j*3,184,42-6*j,c[j])
 for r,k in [(63,0),(58,3),(54,1),(49,2),(45,0),(40,1)]:o(240,141,r,c[k])
 for j in range(8):
  a=j*pi/4+t*.8;l(240,141,240+40*cos(a),141+40*sin(a),c[3],7)
  o(240+52*cos(j*pi/4),141+52*sin(j*pi/4),3,c[5])
 o(240,141,15,c[4]);o(240,141,9,c[1]);o(240,141,5,c[3])
 for x in [75,397]:
  for y in [55,214]:o(x,y,4,21)
def radio(t):
 desk(t);b(75,63,330,145,18);b(80,67,320,135,13);b(86,73,308,122,12)
 for j in range(14):b(98,86+j*7,120,4,36)
 b(234,86,143,44,36);b(239,91,133,34,21)
 for x in range(245,367,5):b(x,94,1,5+x%4,12)
 b(285,91,2,34,17);text(306,114,'IMPERIAL  RADIO',18,9)
 for x in (260,348):
  for r,c in [(23,18),(19,40),(15,37)]:o(x,161,r,c)
  l(x,161,x+8,148,17,2)
 o(305,160,5,23 if sin(t*16)>0 else 28)
@lru_cache(None)
def orbit():
 y,x=np.mgrid[0:270,0:480]
 a=(x-369)/145;v=(y-243)/145;z=np.sqrt(np.maximum(0,1-a*a-v*v))
 rng=np.random.default_rng(923)
 lon=np.arctan2(a,z);lat=np.arcsin(np.clip(v,-1,1))
 field=np.sin(12*lon+3*np.sin(9*lat))+np.cos(19*lat+3*lon)+np.sin(32*lat-14*lon)*.6+np.cos(63*lon+76*lat)*.24
 shade=-.71*a-.65*v-.45*z
 ramp=np.clip(((shade+.39)*3.7+rng.random(z.shape)*.65).astype(int),0,5)
 idx=np.where(field>.35,np.array([36,38,39,40,41,42])[ramp],np.array([36,30,0,1,2,3])[ramp])
 city=(field>.56)&(rng.random(z.shape)>.73)
 idx[city]=np.where(rng.random(city.sum())>.4,22,23)
 idx[(z<.16)&(z>0)]=5
 idx[(z<.32)&(z>.16)]=4
 halo=np.sqrt((x-369)**2+(y-243)**2)-145
 idx[(z==0)&(halo<13)]=np.where(halo[(z==0)&(halo<13)]<4,3,1)
 mask=(halo<13)&((halo<3)|(rng.random(z.shape)>(halo-3)/10))
 return Image.fromarray(np.array(P,np.uint8)[idx]),Image.fromarray(mask)
def space(t):
 for j in range(480):
  x=(j*137-int(t*(j%3+1)))%480;y=(j*j*11+j*47)%265
  b(x,y,1,1,2+j%4)
 for j in range(145):
  w=int(math.sqrt(145**2-j*j))
  for sg in [-1,1]:
   y=243+j*sg;b(369-w,y,w*2,1,0);b(369-w,y,2+int(w*.14),1,2);b(369-w,y,3,1,4)
 for j in range(60):
  y=130+j*7%110;x=367-int(math.sqrt(145**2-(y-243)**2))
  b(x+8+j*27%60,y,j%26+2,1,1)
 a,m=orbit();im.paste(a,(0,0),m)
 for j in range(4):
  x=int(193+18*j+t*6);y=int(124-13*j+4*sin(j+t))
  l(x,y,x+5,y-1,5);b(x+3,y-2,1,4,23)
 freighter(int(t*24-24),98+int(sin(t)*3))

from pbs import templates as T
from pbs.library import rig,scene
from pbs.engine import palette as PAL
from pathlib import Path
import json
spec=json.loads(Path('shows/freight/show.json').read_text())
def side_char(who,t,pose):
 scene.state['rim']='holo'
 return T.figure(spec,who,T.pose_for({'pose':pose,'at':.65},t),s=2,blink=1.25<t<1.35)
def front_char(who,t):
 key='portrait_'+who
 if key not in rig.FRONT_SPECS:rig.register_front(key,spec['cast'][who])
 a,_=rig.front_char(key,scale=4,breath=sin(t*2)*1.2,blink=1.25<t<1.39 or 2.8<t<2.9)
 a=np.array(a);mask=a[...,3]>0;a[mask & ~np.roll(mask,2,axis=1),:3]=P[5]
 a=Image.fromarray(PAL.enforce(a));bb=a.getbbox()
 return a.crop(bb),(0,0)
def hangar(t):
 port(t,False)
 for x in (14,399):
  b(x,0,55,217,37);b(x+6,0,5,214,1)
  for y in range(14,204,22):b(x+11,y,33,4,2)
 b(0,92,480,112,37);b(0,94,480,5,2)
 for x in range(0,480,42):
  b(x,104,40,93,0);b(x+3,108,34,86,37)
  for k in range(5):b(x+9,114+4*k,21,1,1)
  b(x+7,186,22,2,1);b(x+7,186,4,2,21)
 for j in range(6):
  d.ellipse((68+9*j,200+2*j,407-9*j,249-j*3),P[[0,1,2,3,3,4][j]])
 b(174,17,135,8,36);b(186,25,112,3,5)
 for x in [88,372]:
  b(x,110,11,96,1);b(x+3,112,4,81,4)
def cargo(x,y):
 b(x,y,62,48,18)
 for j in range(4):b(x+2,y+2+11*j,58,10,13);b(x+2,y+2+11*j,58,1,15)
 for k in [7,50]:b(x+k,y,5,48,40);b(x+k+1,y+3,2,2,43)
 b(x+20,y+17,24,12,17);b(x+23,y+20,15,2,13);b(x+23,y+24,11,1,13)
Y,X=np.mgrid[:270,:480]
D=np.random.default_rng(22).uniform(0,1,(270,480))

# ---- the lid-reveal dock (Codex's 7.6 s proof, Dec 17), folded into the episode: a deeper terminal with an
# overhead lamp, cast shadows and ordered-dither light; the traveller's hand stays on the lid as it opens.
@lru_cache(None)
def dock():
 global im,d
 canvas(c=30);r=random.Random(483)
 M=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])[Y%4,X%4]/16
 def ramp(a,cols):
  global im,d
  k=np.clip(a+M,0,len(cols)-1).astype(int)
  im=Image.fromarray(np.array([P[i] for i in cols],dtype='uint8')[k]);d=ImageDraw.Draw(im)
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
 a=np.array(im)
 glow=np.clip((34+(Y-60)*.47-abs(X-245))/33,0,1)*np.clip((224-Y)/184,0,.65)*(Y>62)
 glow+=np.exp(-((X-245)/109)**2-((Y-213)/13)**2)*.91
 for k,c in enumerate([114,129,130,14]):
  a[glow*3.3>M+k+.03125]=P[c]
 im=Image.fromarray(a);d=ImageDraw.Draw(im)
 for x,w in [(179,18),(302,17),(245,44)]:
  d.ellipse((x-w,211,x+w,218),P[37])
  p(37,(x-9,214),(x+9,214),(x+9+(x-245)//2,232),(x-8+(x-245)//2,232))
 for j in range(2):
  y=247+j*9;b(0,y,480,5,37);b(0,y,480,1,40)
  for x in range(-10,480,23):b(x+j*9,y,6,5,36)
 return im.convert('RGBA')
def dock_shot(u,talk=False):
 """u: time on the proof's own clock (lid lifts from u=3.5, fully open by 4.8; anything later holds it open)."""
 global im,d
 from pbs.engine.motion import ik2
 q=ease((u-2.8)/3.7)
 im=dock().copy();d=ImageDraw.Draw(im)
 for j in range(30):
  x=int(190+j*79%115+4*sin(u+j));y=68+int((j*47+u*6)%99)
  if abs(x-245)<30+(y-60)*.33:b(x,y,1,1,17 if j%4==0 else 120)
 for i in range(7):
  x=int(60+(i*67+u*16)%352);y=74+i*9
  if x<161 or x>336:b(x,y,6,1,23);b(x-6,y,5,1,13)
 scene.state['rim']='holo'
 a=T.pose_for({'pose':'talk'} if talk else {'pose':'reach','at':.5},min(u,2.9-u) if not talk else u)
 if not talk:a['lean']+=7*ease((u-4.45)/.7)
 T.put(im,T.figure(spec,'clerk',a,2,1.55<u%6<1.7 or 4.45<u%6<4.6),179,215)
 b(208,165,74,50,18)
 for j in range(5):
  y=166+j*9;b(210,y,70,8,13);b(210,y,70,1,14)
  for i in range(5):b(212+(i*37+j*7)%54,y+2+i,8,1,12 if i%2 else 20)
 for x in [214,270]:
  b(x,165,6,49,37);b(x+1,165,4,48,40)
  for y in [169,205]:b(x+2,y,2,2,16)
 b(208,164,74,4,18);b(209,164,72,1,22);b(240,167,10,8,20);b(241,168,8,3,23)
 d.fontmode='1';text(244,190,'07',17,16)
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
  for rr,c in [(h*.65,5),(h*.56,0),(h*.46,3),(h*.39,0)]:o(245,y,int(rr),c)
  for j in range(8):l(245,y,245+int(h*.44*sin(j*pi/4)),y+int(h*.44*sin((j+2)*pi/4)),4)
  o(245,y,2,104)
 a=T.pose_for({'pose':'idle'},u);g=ease((u-2.72)/.72)
 a['lean']=g*(12-12*lift)
 sx=2+32*sin(a['lean']*pi/180)
 a1,a2,_=ik2((sx,-30-a['breath']*1.2),(6+15*g,-7+(y+9*rot-174)*g),13,11,-1)
 a['near_arm']=(a1,a2-a1)
 T.put(im,T.figure(spec,'traveller',a,2,2.5<u%6<2.65 or 5.75<u%6<5.9),302,215,True)
 return dict(layers=[(im,1,0,0)],cam=(241+4*q,139+8*q,1.06+.53*q),bloom=.32,gain=(.96,.92,1))
def make(kind,num):
 def run(t,dur):
  global im,d
  if kind=='reveal':return dock_shot(2.3+t*(3.0/dur))   # reach, lift and open land inside the shot
  if kind=='dockpair':return dock_shot(6.0+t*.8,talk=True)   # the lid stays open: the plan is still in view
  canvas();q=ease(t/dur);u=math.floor(t*12)/12;v=q if num%2 else 1-q
  z=1.03+.11*v;cx=240;cy=135;ui=[];layers=[]
  if kind in ('port','empty','city','loaded'):
   port(1.9+u*1.7,kind=='loaded')
   if kind in ('port','loaded'):
    for j in range(34):
     x=(j*73)%480;y=112+(j*17)%57
     for k in range(4):
      b(x+3*k,y,2,3,23 if (j+k)%3 else 28)
    for j in range(5):
     x=int(510-(j*113+u*(25+j*3))%560);y=118+9*j
     l(x+6,y,x+24,y,21);b(x,y-1,7,3,17);b(x-2,y,3,1,45)
    for x in [63,385]:
     b(x,103,17,67,0);b(x+2,106,13,56,27)
     for k in range(4):b(x+4,111+11*k,9,6,23);b(x+6,113+11*k,5,2,27)
   if kind=='port':ui=[(T.tag('TRANTOR','FREIGHT TERMINAL 07'),14,16)]
   if kind=='empty':text(240,124,'NO ARRIVALS',23,16)
   if kind=='city':z=1.25+.24*q
   layers=[(im.convert('RGBA'),.28,172.8,97.2)]
   im=Image.new('RGBA',(480,270));d=ImageDraw.Draw(im)
   for x in (18,450):b(x,0,12,270,36);b(x+3,0,2,260,1)
   b(0,241,480,6,36)
   for x in range(0,480,37):b(x,245,4,25,36)
   layers.append((im,.68,76.8,43.2))
   im=Image.new('RGBA',(480,270));d=ImageDraw.Draw(im);rain(u,76);cx=233+q*14;z=max(z,1.09)
  elif kind in ('clerk','guest'):
   who='clerk' if kind=='clerk' else 'traveller'
   for j in range(19):o(240,118,230-j*10,[36,37,0,0][min(3,j//6)])
   for j in range(35):o((j*173)%480,int(20+j*37%230+4*sin(t+j)),j%5+1,[1,2,3,21][j%4])
   a,_=front_char(who,u);im.paste(a,(240-a.width//2,62),a);z=1.68+.16*v;cy=128;cx=224 if who=="clerk" else 256
  elif kind in ('walk','arrive','pair','ask','listen','weigh','crate'):
   hangar(u);act=im.convert('RGBA')
   if kind in ('walk','arrive'):
    x=119+round(141*ease(t/(dur*.92)));T.put(act,side_char('clerk' if kind=='walk' else 'traveller',u,'walk' if t<dur*.9 else 'idle'),x,222)
    cx=211+q*42;z=1.19+.06*q
   else:
    T.put(act,side_char('clerk',u,'point' if kind in ('weigh','ask') else 'reach' if kind=='listen' else 'talk'),181,224)
    if kind in ('pair','crate','ask'):T.put(act,side_char('traveller',u,'reach' if num==20 else 'talk'),295,224,True)
    im=act;d=ImageDraw.Draw(im)
    if kind in ('weigh','listen'):
     b(231,160,84,63,40);b(235,164,76,40,0);text(272,182,'FM 07' if kind=='listen' else '8250 T',5,15)
    else:cargo(212,177)
    if kind=='crate':z=1.72+.24*q;cy=176
    elif kind=='ask':z=1.42+.19*q;cx=216;cy=161
    elif num==28:z=1.36-.16*q;cx=265;cy=149
   im=act
  elif kind=='dial':dial(u,1)
  elif kind in ('ripple','still'):glass(u,0 if kind=='still' else max(0,1-u*.27))
  elif kind in ('ledger','dash','draw','page'):ledger(5 if kind in ('page','ledger') else u,1 if kind=='dash' else 8,kind in ('draw','page'))
  elif kind=='radio':radio(u)
  elif kind in ('space','depart'):
   space((5 if kind=='depart' else 3)+u*(2.6 if kind=='depart' else 1.7))
   if num==16:
    for j in range(40):
     x=290+(j*41)%163;y=133+(j*21)%111
     if (x-369)**2+(y-243)**2<19000 and j>q*40:b(x,y,4,2,23)
   elif num==29:ui=[(T.tag('TERMINUS','OUTER RIM'),18,15)]
  elif kind in ('pump','plan'):pump(u,kind=='plan')
  elif kind=='pipes':
   for x in range(20,480,70):
    for j in range(4):b(x+4*j,0,42-j*8,270,[39,40,41,42][j])
    for y in range(10,270,64):b(x-3,y,48,8,1);b(x-3,y,48,2,3)
    for j in range(5):b(x+15,int((j*55+t*44+x)%270),10,15,5)
  elif kind=='end':
   text(240,113,'THE LAST DELIVERY',17,32);text(240,150,'A FOUNDATION STORY',4,16)
   for x in range(130,350):b(x,184+int(10*sin(.25*x-t*6)*math.exp(-((x-240)/35)**2)),1,1,22)
  if kind in ('pair','ask','walk','arrive','weigh','listen','crate'):
   # Diffuse overhead beam and small suspended particles, behind the actors.
   a=np.asarray(im).copy()
   m=(a[:,:,0]<32)&(a[:,:,2]<72)&(Y<201)&(Y>=28)
   beam=np.clip((55+Y*.43-abs(X-240))/95,0,1)*(.47+.12*np.cos(X*.12+u*.22))
   sel=m&(D<beam*(.15 if num==2 else 1))
   a[sel,:3]=P[1]
   im=Image.fromarray(a);d=ImageDraw.Draw(im)
   for j in range(30):
    x=160+j*59%162;y=32+int((j*17+u*6)%137)
    if y<110 or 216<x<263:b(x,y,1,1,3+j%3)
  layers.append((im.convert('RGBA'),1,0,0))
  return dict(layers=layers,cam=(cx,cy,z),ui=ui,gain=(.83,.77,.72) if kind in ('ledger','dash','page','draw') else (1,.96,1.04),bloom=.12 if kind in ('ledger','dash','page','draw') else .42,fade_out=ease((t-dur+.55)/.55) if kind=='end' else 0)
 return run
for j,s in enumerate(json.loads(Path(__file__).with_name('episode.json').read_text())['shots']):globals()[s['id']]=make(s['params']['set'],j+1)

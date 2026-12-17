from PIL import Image,ImageDraw,ImageFont
from pbs.engine.palette_candidate import CANDIDATE as P
from pbs.library.sound import Sound,SR
import numpy as np, random,math,subprocess as sp,soundfile as sf,os
from math import sin,cos,pi
from functools import lru_cache
assert len(set(P))==134
W,H=480,270
def box(x,y,w,h,c):
 if w>0 and h>0:d.rectangle((int(x),int(y),int(x+w-1),int(y+h-1)),P[c])
def line(x,y,a,b,c,w=1):d.line((int(x),int(y),int(a),int(b)),P[c],w)
def dot(x,y,r,c):d.ellipse((int(x-r),int(y-r),int(x+r),int(y+r)),P[c])
def poly(points,c):d.polygon(points,P[c])
@lru_cache(None)
def font(s):return ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',s,index=1)
def txt(x,y,msg,s=11,c=45,anchor='mm'):
 d.fontmode='1'
 d.text((x+1,y+1),msg,font=font(s),fill=P[36],anchor=anchor)
 d.text((x,y),msg,font=font(s),fill=P[c],anchor=anchor)
def sky(t):
 for y in range(180,270):box(0,y,480,1,[37,0,1,2][(y-180)//32])
 for x,y,z in stars:
  x=int(x-t*z*.55)%480
  box(x,y,1,1,2 if sin(t*2+x)<0 else 3+z)
  if z==2 and x%37==0:line(x,y-2,x,y+2,4);line(x-2,y,x+2,y,4)
r=random.Random(13)
stars=[(r.randrange(480),r.randrange(240),r.randrange(3)) for _ in range(410)]
@lru_cache(None)
def planet(radius,kind):
 R=radius
 y,x=np.mgrid[-R:R+1,-R:R+1]/R
 z=np.sqrt(np.maximum(0,1-x*x-y*y))
 v=-.74*x-.48*y+.2*z
 l=np.arctan2(x,z)
 f=np.sin(10*l+3*np.sin(6*y))+np.cos(y*16-l*3)+.48*np.sin(l*27+y*36)+.26*np.sin(y*72)
 q=np.random.default_rng(21)
 a=np.clip(((v+.55)*2.8+(q.random(x.shape)-.5)*.55).astype(int),0,4)
 b=np.array([[36,0,1,2,3],[18,12,13,14,15],[36,30,31,32,33]][kind])[a]
 b=np.where(f>.38,np.array([[37,39,40,41,43],[12,13,14,15,16],[30,31,32,33,35]][kind])[a],b)
 if kind==0:
  b=np.where((q.random(x.shape)>.82)&(f>.45)&(v<.3),22,b)
  b=np.where(((np.arange(len(y))[:,None]%8)==0)&(f>.1),2,b)
 b=np.where((z<.23)&(v>0),[5,17,35][kind],b)
 rgba=np.dstack((np.array(P,dtype='uint8')[b],(z>0).astype('uint8')*255))
 return Image.fromarray(rgba)
def globe(x,y,r,k=0):
 p=planet(r,k);im.paste(p,(int(x-r),int(y-r)),p)
def ship(x,y,s=1):
 x=int(x);y=int(y)
 for a,b,w,h,c in [(-36,-2,19,4,3),(-28,-1,14,2,5),(-19,-6,28,12,40),(-13,-9,16,4,43),(-10,-10,10,2,45),(-16,-5,29,3,44),(-17,2,25,3,1),(-23,-4,6,8,2),(-24,-3,2,6,5),(-10,-2,16,3,21)]:
  box(x+a*s,y+b*s,w*s,h*s,c)
 for i in range(4):box(x+(-9+i*4)*s,y-2*s,2*s,2*s,23)
 poly([(x+9*s,y-5*s),(x+23*s,y+1*s),(x+9*s,y+3*s)],42)
 box(x+4*s,y-5*s,6*s,2*s,4)
@lru_cache(None)
def skyline(j):
 lay=Image.new('RGBA',(640,270));g=ImageDraw.Draw(lay);rng=random.Random(25+j)
 for x in range(0,640,12+j*6):
  w=rng.randint(12,29)+j*5;y=rng.randrange(98+35*j,185+26*j)
  g.rectangle((x,y,x+w,270),P[[1,0,37][j]])
  g.rectangle((x+2,y-6,x+w-5,y),P[[1,0,37][j]])
  g.line((x+5,y-18,x+5,y),P[2]);g.point((x+5,y-18),P[28])
  g.line((x,y,x,270),P[2])
  for u in range(x+3,x+w-2,4):
   for v in range(y+4,250,6):
    if rng.random()>.45:g.rectangle((u,v,u+1,v+1),P[rng.choice([2,3,4,22,23])])
 return lay
def city(t,dark=False):
 globe(345,117,85,2)
 for j in range(3):
  a=skyline(j);im.paste(a,(-int(t*(j+1)*3)%140-140,0),a)
 for x in (87,387):
  box(x,80,23,190,37);box(x+5,67,13,14,0);box(x+10,36,2,41,3)
  for y in range(83,227,7):box(x+3,y,17,2,21 if dark else 4)
  dot(x+11,35,2,28 if int(t*3)%2 else 22)
 if not dark:ship(40+t*43,102+6*sin(t),2)
def crowd(x,y,s,t,coat):
 k=round(3*sin(t*9+x*.04))
 for a in [-1,1]:
  line(x+a*s*2,y-8*s,x+a*k*s,y,36,s*3)
  box(x+a*k*s-s,y-2*s,4*s,2*s,39)
 box(x-4*s,y-16*s,9*s,10*s,coat);box(x-4*s,y-16*s,2*s,9*s,coat+1)
 box(x-3*s,y-22*s,7*s,6*s,59);box(x-3*s,y-23*s,7*s,3*s,38);box(x+2*s,y-20*s,s,s,36)
 line(x-2*s,y-14*s,x-k*s,y-9*s,coat+1,2*s)
def hall(t,n):
 for j in range(9):
  x=j*60;box(x,0,58,206,30);box(x+4,5,50,185,0);box(x+8,8,42,175,1)
  box(x+12,10,34,150,31 if n==3 else 22);box(x+26,10,4,150,30)
  box(x,185,60,5,21)
 for y in range(200,270,12):box(0,y,480,1,2)
 for x in range(-500,1000,65):line(240,189,x,270,1)
 if n==3:
  for i,x in enumerate([117,240,363]):
   box(x-41,43,82,159,36);box(x-38,46,76,153,21);box(x-36,48,72,149,30)
   for j in range(44):
    a=sin(j*.24+t*2)*20
    if j%4==0:line(x-a,69+j*2,x+a,69+j*2,2)
    box(x+a,69+j*2,3,3,5);box(x-a,69+j*2,3,3,23)
   txt(x,179,['DAWN','DAY','DUSK'][i],13,23 if t>i*1.3 else 42)
 else:
  for j in range(5):
   x=88+76*j
   box(x-25,95,50,82,36);box(x-21,99,42,77,19);box(x-16,103,32,72,13)
   if t>5.1+j*.46:dot(x,124,10,22);txt(x,124,str(j+1),11,36)
  box(28,156,425,48,12);box(28,156,425,5,23)
  for x in range(36,443,41):box(x,166,35,33,13);box(x+2,168,31,29,12)
  box(203,200,74,40,20);box(198,198,84,6,23)

def station(t,i):
 for y in range(0,240,25):box(0,y,480,24,39 if y<140 else 40)
 for x in range(0,480,60):box(x,0,1,260,37)
 for x in (30,395):
  box(x,0,56,233,37);box(x+3,0,6,233,2)
  for y in range(10,220,32):box(x+15,y,28,15,1);box(x+18,y+3,22,4,5)
 box(92,25,295,53,36);txt(240,51,'DEPARTURES   >>>',19,23)
 for j in range(3):
  for k in range(5):
   x=100+(k*56+int(t*30)+j*31)%284
   if i==3 and j==1 and k==2: x=100+(k*56+int(t*30)+j*31)%284
   crowd(x,127+j*48,2,t+j,21 if i==3 and j==1 and k==2 else [2,7,13,26,32][(k+j)%5])
def library(t):
 for x in range(0,480,60):
  for y in range(0,200,35):
   box(x,y,59,33,12)
   for z in range(7):
    a=x+3+z*8;h=14+(a*y+z*19)%15
    box(a,y+31-h,6,h,[2,7,13,26,31,40][(a+y)%6]);box(a,y+27,5,1,23)
   box(x,y+32,60,2,14)
 box(0,191,480,79,18);box(0,193,480,3,22)
 for j in range(5):dot(240,145,128-j*10,[36,0,1,2,3][j])
 for s in [-1,1]:
  poly([(240,120),(240+108*s,92),(240+108*s,187),(240,212)],21)
  poly([(240,114),(240+103*s,86),(240+103*s,179),(240,206)],17 if s==1 else 16)
  for j in range(8):line(240+s*12,125+9*j,240+s*(92-j%3*8),103+9*j,14,2)
 for j in range(23):
  x=240+sin(j*19+t*.6)*75;y=112-(t*20+j*11)%98
  box(x,y,2,2,5 if j%2 else 23)
def outpost(t,lit):
 globe(363,68,50,1)
 for j in range(3):
  for x in range(-24,540,24):
   y=140+22*j+int(12*sin(x*.03+j*8))
   poly([(x-26,y+40),(x,y),(x+28,y+40)],(31,12,13)[j]);box(x-24,y+40,50,70,(31,12,13)[j])
 box(0,198,480,72,12)
 for x,s in [(84,39),(155,26),(306,54),(411,33)]:
  dot(x,190,s,41);dot(x+4,192,s-3,39);box(x-s,190,s*2+2,60,12)
  for j in range(-2,3):box(x+j*10-3,177,7,7,23 if lit else 0)
  box(x-s-2,189,2*s+6,6,40)
 box(224,59,5,135,41);line(226,65,188,187,42);line(226,65,260,187,42)
 for j in range(4):box(218,79+j*24,17,3,43)
 dot(226,57,4,28 if int(t*3)%2 else 23)
 if lit:
  for j in range(3):
   a=int((t*32+j*25)%75);d.arc((226-a,57-a,226+a,57+a),207,333,P[4],2)
 for j in range(2):crowd(132+int(t*8)+j*50,225,2,t+j,[2,7][j])
def galaxy(t,fade=0):
 for j in range(950):
  a=j*1.619;rr=9+176*(j/950)**.7
  b=rr*.031+j%3*2.094+.24*sin(a)+t*.04
  x=240+rr*cos(b)+11*sin(a*7);y=123+.52*rr*sin(b)+10*cos(a)
  c=([23,17,5,3,2][int(rr/40)] if j/950<1-fade else 38)
  box(x,y,2,2,c)
 dot(240,123,6,23);dot(240,123,3,45)
def frame(i,t):
 global im,d
 im=Image.new('RGB',(480,270),P[36]);d=ImageDraw.Draw(im);sky(t)
 u=t%5
 if i==0:
  if t<5:city(t)
  else:
   globe(82,142,137);ship(302+u*35,90+u*9,2)
   for j in range(4):
    y=56+j*44;line(163,130,393,y,2 if u<j+.8 else 27);dot(393,y,4,23 if u<j+.8 else 28)
 elif i==1:
  if t<5:
   galaxy(t);box(71,88,338,72,36);txt(240,115,'FOUNDATION',42,23);txt(240,148,'I S A A C   A S I M O V',10,5)
  else:
   globe(240,125,79)
   for j in range(12):
    a=j*pi/6+.08*t;x=240+190*cos(a);y=125+103*sin(a)
    line(240+78*cos(a),125+78*sin(a),x,y,3);dot(x,y,4,23)
 elif i in (2,3):
  if i==2 and t<5:
   galaxy(t)
   for j in range(3):
    coords=[(x,155-j*20+int(sin(x*.027+j)*17-x*x*.00033)) for x in range(32,33+int(410*min(1,t/3.5)))]
    if len(coords)>1:d.line(coords,P[[23,5,35][j]],2)
   txt(240,38,'PSYCHOHISTORY',20,45)
  else:station(t,i)
 elif i in (4,5):
  if i==4 and t<5:galaxy(t,t*.17)
  else:
   n=30000 if i==4 or t<4 else round(30000-29000*min(1,(t-4)/3))
   txt(240,50,'THE DARK AGE',14,5);txt(240,107,f'{n:,}',54,23);txt(240,151,'YEARS',13,45)
   for j in range(30):box(46+j*13,179,10,23,22 if j<n/1000 else 1)
 elif i==6:
  if t<5:
   galaxy(t);v=min(1,t/4);line(240,123,240+v*174,123-v*65,5,2);dot(414,58,6,23);ship(240+v*174,123-v*65)
   txt(387,33,'TERMINUS',13,23)
  else:outpost(t,True)
 elif i==7:
  if t<5:library(t)
  else:outpost(t,t>7)
 elif i==8:
  outpost(t,t>5)
  if t<5:
   for j in range(3):ship(40+u*24+110*j,76+j*18,2)
 elif i==9:
  if t<5:
   library(t);box(118,94,244,57,36);txt(240,123,'BOOK  /  SCREEN',22,23)
  else:hall(t,5)
 elif i==10:hall(t,3)
 elif i==11:
  if t<4:hall(5+t,3)
  elif t<8:city(t-4)
  else:galaxy(t);box(57,91,366,72,36);txt(240,115,'FOUNDATION',39,23);txt(240,148,'P I X E L   S T U D I O',10,5)
 return im
if __name__=='__main__':
 a=Image.new('RGB',(960,6*135))
 for j in range(24):a.paste(frame(j//2,2.5+(j%2)*5).resize((240,135)),(240*(j%4),135*(j//4)))
 a.save('shots.png')


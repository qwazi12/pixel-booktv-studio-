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
def ft(sz,serif):return ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia Bold.ttf' if serif else '/System/Library/Fonts/Menlo.ttc',sz)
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
def face(t,smile=False):
 # hand-pixelled profile against the freight window
 h=int(sin(t*2)*2);y=68+h
 o(331,y+51,76,36);o(397,y+54,42,36);o(404,y+45,34,0)
 p(36,242,265,254,y+113,293,y+84,361,y+83,432,218,460,269)
 p(1,257,248,260,y+121,307,y+97,343,y+94,410,221,423,260)
 p(2,328,214,365,201,391,209,422,249,341,249)
 p(13,292,y+77,340,y+57,341,y+111,298,y+130)
 p(56,264,y+12,318,y+4,338,y+52,319,y+87,293,y+103,261,y+103,254,y+93,255,y+76,241,y+71,254,y+55,252,y+31)
 p(57,259,y+23,294,y+14,281,y+47,286,y+66,272,y+92,257,y+95,256,y+74,244,y+70,255,y+54)
 p(60,254,y+53,255,y+31,269,y+22,261,y+55,245,y+69,254,y+70)
 p(36,241,y+29,252,y+3,282,y-20,327,y-16,367,y+8,345,y+72,315,y+80,308,y+48,288,y+23,265,y+35,277,y+18)
 p(0,251,y+12,277,y-9,310,y-12,336,y-2,290,y-2)
 l(244,y+21,266,y-3,3,2);l(266,y-3,290,y-12,3,2)
 l(258,y+38,276,y+34,18,3)
 if t%3.4>.15:
  p(17,258,y+48,265,y+43,278,y+47,269,y+51,260,y+51);b(261+int(t%6>3)*3,y+44,6,7,36);b(262+int(t%6>3)*3,y+44,2,2,45)
 l(257,y+48,264,y+43,36,2);l(264,y+43,279,y+46,36,2)
 l(254,y+82,268,y+82-int(smile)*4,19,2);b(257,y+85,6,1,60)
 for j in range(5):b(270+j*4,y+57+j%2*3,2,1,13)
 for r,c in [(21,36),(18,21),(16,39),(12,0),(8,2),(4,5)]:o(323,y+58,r,c)
 l(322,y+39,318,y-3,40,7);l(316,y-3,289,y-17,40,7)
 p(20,259,y+122,278,y+107,318,y+115,365,y+94,354,y+123,308,y+146)
 l(262,y+121,305,y+134,22,4);l(305,y+134,353,y+111,22,4)
 for i in range(4):b(370+i*4,228,2,8,23)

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
 freighter(int(t*24-24),98+int(sin(t)*3))

def passenger(t,smile=False):
 port(t,False)
 # opposite side of booth, in a saffron weather hood
 x=155+int(7*sin(t*.7));y=95+int(2*sin(t*2))
 p(18,x-115,250,x-89,156,x-68,143,x-57,66,x-32,45,x+22,44,x+54,79,x+68,164,x+107,239)
 p(21,x-108,236,x-81,161,x-60,148,x-51,72,x-29,49,x+19,48,x+47,78,x+60,157,x+99,239)
 p(22,x-62,147,x-51,72,x-32,52,x+19,48,x+47,78,x+26,69,x-34,94)
 p(12,x-36,119,x-18,81,x+18,66,x+38,87,x+47,147,x+2,164)
 p(55,x-19,y,x+15,y-19,x+34,y-3,x+34,y+15,x+42,y+19,x+34,y+24,x+29,y+42,x+7,y+46,x-16,y+33)
 p(54,x-21,y+2,x+11,y-16,x+9,y+12,x+22,y+39,x+8,y+45,x-16,y+30)
 for a in (-3,24):
  l(x+a-6,y+5,x+a+4,y+4,18,2)
  if t%3.2>.16:b(x+a-4,y+10,8,3,17);b(x+a,y+9,3,5,36)
 l(x+8,y+31-4*int(smile),x+21,y+32,18,2);l(x+21,y+32,x+28,y+29,18,2)
 p(20,x-60,145,x-9,153,x+52,136,x+56,160,x-6,180)
 l(x-60,145,x-11,163,23,3);l(x-11,163,x+51,137,23,3)
 b(0,211,480,46,18);b(0,210,480,5,14)
 b(286,0,10,211,36);b(292,0,2,210,2)
 for a in range(5):
  b(299,130+a*16,146,15,13);b(303,131+a*16,132,2,14)
 for a in [309,422]:b(a,127,11,85,37);b(a+3,133,3,3,43)
 b(295,123,155,8,14);b(355,130,23,15,21);b(360,132,13,10,18)
 text(373,173,'TERMINUS',17,11)
def scene(i,t):
 canvas();q=t%5
 if i==0:
  if t<4.4:port(t,False)
  else:desk(t);face(t)
 elif i==1:
  if t<5.7:port(t+2)
  else:dial(t-5.7,1)
 elif i==2:
  if t<3.8:port(t+3)
  else:glass(t,max(0,1-abs(t-7)*.55))
 elif i==3:
  if t<3.5:glass(10+t,0)
  elif t<7:ledger(t-3.5,1)
  else:desk(t);face(t)
 elif i==4:
  if t<4.4:ledger(t,8)
  else:radio(t)
 elif i==5:
  if t<4:space(t+2)
  elif t<7:desk(t);face(t)
  else:ledger(t-7,8)
 elif i==6:
  if t<3:desk(t);face(t)
  else:passenger(t)
 elif i==7:
  if t<5:pump(t,False)
  else:port(t+1,False)
 elif i==8:
  if t<2.8:desk(t);face(t)
  elif t<5.8:passenger(t,t>4)
  else:pump(t,True)
 elif i==9:
  if t<4:passenger(t,True)
  elif t<7:space(t)
  else:desk(t);face(t)
 elif i==10:
  if t<3.5:passenger(t,True)
  elif t<7.4:ledger(t-3.5,0,True)
  else:glass(t,.65)
 elif i==11:
  if t<4:space(t+5)
  elif t<7:ledger(t+4,0,True)
  else:
   space(t+6);b(0,0,480,270,36)
   text(240,108,'THE LAST DELIVERY',17,27,True);text(240,146,'A   F O U N D A T I O N   S T O R Y',4,9)
   for x in range(130,350):b(x,179+int(6*sin(.25*x-t*6)*math.exp(-((x-240)/35)**2)),1,1,22)
 b(0,0,480,22,36);b(0,248,480,22,36)
 if i==0 and .55<t<4.25:
  b(31,160,159,36,36);text(110,171,'T R A N T O R',23,12);text(110,186,'FREIGHT TERMINAL  07',5,9)
 return im
if __name__=='__main__':
 sheet=Image.new('RGB',(960,8*135))
 for j in range(32):
  a=[1,6,13,18,22,27,31,35.5,38,42,46,51,55,59,61,65,72,77,81,84.7,88,92,95,98,101,105,108,112,115,117,118,119][j]
  sheet.paste(scene(int(a//10),a%10).resize((240,135)),(j%4*240,j//4*135))
 sheet.save('board.png')


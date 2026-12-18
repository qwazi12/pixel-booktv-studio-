"""A locked morning kitchen insert. The thumb rotates toward the forefinger."""
from math import pi,cos,sin
import random
import numpy as np
from PIL import Image,ImageDraw

def ease(v):
    v=max(0,min(1,v))
    return v*v*(3-2*v)

def block(p,s):
    camera=p['camera']
    return dict(yaw=0,height=camera['height'],distance=camera['distance'],points=[[0,.9,0]])

def paint(p,s,coords,rough):
    im=Image.new('L',(480,270),17)
    d=ImageDraw.Draw(im)
    rng=random.Random(12)
    def box(x,y,w,h,c):
        d.rectangle((round(x),round(y),round(x+w-1),round(y+h-1)),fill=c)
    def line(x,y,X,Y,c,w=1):
        d.line((round(x),round(y),round(X),round(Y)),fill=c,width=w)
    def oval(x,y,w,h,c):
        d.ellipse((round(x-w),round(y-h),round(x+w),round(y+h)),fill=c)
    def poly(c,*args):
        d.polygon([(round(a),round(b)) for a,b in zip(args[::2],args[1::2])],fill=c)
    def pill(x,y,X,Y,r,c):
        line(x,y,X,Y,c,round(2*r));oval(x,y,r,r,c);oval(X,Y,r,r,c)
    def leaf(x,y,dx,dy):
        poly(7,x,y,x+dx*.38-dy*.26,y+dy*.38+dx*.26,x+dx,y+dy,
             x+dx*.62+dy*.21,y+dy*.62-dx*.21)
        line(x,y,x+dx*.85,y+dy*.85,10,2)
    def fruit(x,y,r,sy):
        for k,c in [(1,20),(.95,74),(.84,104),(.73,92)]:
            oval(x,y,r*k,r*sy*k,c)
        for j in range(8):
            a=pi*j/4+.24
            line(x,y,x+cos(a)*r*.76,y+sin(a)*r*sy*.76,104,max(1,round(r/17)))
            oval(x+cos(a+.4)*r*.52,y+sin(a+.4)*r*sy*.52,1,2,75)
        oval(x,y,3,2,104)
    # Green ceramic backsplash with a sunlit window and terracotta herb pot.
    box(0,0,480,170,41)
    for i in range(13):
        for j in range(5):
            x=i*40-4;y=j*38-15
            box(x,y,38,36,111 if i%3 else 112)
            box(x,y,38,2,113);box(x,y,1,35,44)
            if i%2==0 and j%2:
                poly(82,x+16,y+17,x+20,y+12,x+24,y+17,x+20,y+22)
    # Sun through two window mullions. Preserve grout and tile ornament.
    if not rough:
        wall=np.asarray(im).copy()
        yy,xx=np.ogrid[:270,:480]
        u=xx+yy*1.13
        patch=((u>205)&(u<362)|(u>380)&(u<454)) & (yy<163)
        wall[patch&(wall==111)]=112
        wall[patch&(wall==112)&(u>280)]=113
        im=Image.fromarray(wall.copy()).copy()
        d=ImageDraw.Draw(im)
    box(310,0,170,126,80);box(319,0,161,117,5)
    oval(409,31,26,26,104)
    for i in range(20):
        x=320+i*9;h=rng.randrange(21,62)
        box(x,120-h,12,h,111);box(x,120-h,12,3,112)
    for x in [326,394,467]:box(x,0,6,122,17)
    box(319,51,161,5,17);box(302,118,178,12,15)
    box(302,118,178,3,61)
    for i in range(7):
        x=429+rng.randrange(-29,27);y=rng.randint(38,92)+2*sin(s.t*2+i)
        line(427,115,x,y,7,2);leaf(x,y,(-1)**i*21,-14);leaf(x,y,12,10)
    poly(13,405,94,447,94,442,118,410,118);box(401,89,50,8,28)
    # A stack of hand-thrown bowls and the edge of a linen towel.
    for j in range(3):
        y=139-14*j
        oval(63,y,52,23,39);oval(63,y-3,50,22,82)
        oval(63,y-7,51,13,113);oval(63,y-8,47,10,41)
        line(26,y+8,46,y+13,4,2)
    box(0,163,480,107,14);box(0,165,480,6,16)
    for y in (181,216,248):line(0,y,479,y,80)
    if not rough:
        for j in range(220):
            x=rng.randrange(480);y=rng.randrange(171,270)
            line(x,y,x+rng.randrange(4,29),y,15 if j%3 else 13)
    poly(17,353,164,480,164,480,269,259,269)
    for j in range(10):
        line(365+j*20,164,271+j*20,269,97,4)
        line(366+j*20,164,272+j*20,269,61)
    for j in range(7):line(355-j*14,166+j*16,480,166+j*16,97,3)
    oval(153,232,149,28,13);oval(151,227,147,26,15);oval(148,224,144,24,16)
    oval(96,218,59,14,14);fruit(95,209,32,.52);fruit(132,217,26,.55)
    # The rim and its foreground reflection are separate occluders.
    gx=252
    oval(gx-19,239,80,12,80);oval(gx,236,48,10,40)
    poly(41,197,142,307,142,298,235,206,235)
    poly(5,201,143,303,143,294,234,210,234)
    oval(gx,143,55,12,45);oval(gx,143,51,9,41);oval(gx,144,48,7,4)
    amount=ease((s.dt-14)/72)
    top=195-29*amount
    poly((23 if amount>.35 else 11) if amount else 4,207,top,297,top,293,231,211,231)
    oval(gx,top,45,8,75 if amount else 5)
    for j in range(4):
        x=217+17*j;y=181+(j%2)*19-16*amount+round(2*sin(s.t*2+j))
        poly(113,x,y,x+17,y-6,x+23,y+10,x+7,y+16)
        poly(118,x+8,y+5,x+21,y+1,x+22,y+10,x+8,y+15)
        line(x+2,y,x+15,y-4,45,2)
    for i in range(14):
        x=217+rng.randrange(70);y=222-int((s.t*13+i*7)%36)
        oval(x,y,1,2,104)
    line(202,143,211,230,45,3);line(297,157,292,223,113,3)
    line(207,151,210,178,113,3);line(214,234,284,234,45,2)
    # Four curled digits behind the citrus, thumb in front.
    a=s.phase
    approach=ease(1+a*30/p['action']['lead'])
    release=ease((a-2.15)/1.42)
    squeeze=(.28*ease((a+.54)/.54)+.72*ease(a/.48))*(1-release)
    wobble=round(2*sin(a*16)*squeeze)
    x=round(coords[0][0]+10-135*(1-approach)-76*release)+wobble
    y=round(82-45*(1-approach)-84*release+4*squeeze)
    skin=p['skin']
    poly(skin[0],x-187,y-127,x-132,y-134,x+35,y-59,x-13,y+8,x-90,y-6)
    poly(skin[1],x-184,y-127,x-130,y-132,x+33,y-56,x-14,y+5,x-88,y-9)
    poly(skin[2],x-164,y-128,x-132,y-128,x+14,y-54,x-14,y-19,x-89,y-29)
    # Blue rolled sleeve with a seam and two narrow highlight bands.
    for dx,c,r in [(0,0,41),(-5,1,40),(-18,2,36),(-28,3,34)]:
        pill(x-104+dx,y-45,x-198+dx,y-123,r,c)
    line(x-133,y-15,x-80,y-80,4,3)
    for i in range(4):
        u=x+37-i*12+round(10*(1-squeeze));v=y-18-i*10
        bend=round((8+i*3)*squeeze)
        for j,r in enumerate([13,11,8]):
            pill(x-30,v-24+j,u,v+j,r,skin[j])
            pill(u,v+j,u-4-bend,v+24+j,r,skin[j])
        line(u-7,v+1,u+4,v+3,skin[1],1)
    fruit(x,y,37-round(6*squeeze),.88-.15*squeeze)
    for j,r in enumerate([15,13,10]):
        pill(x-61,y-20-j,x-31,y+4-j,r,skin[j])
        pill(x-31,y+4-j,x-9+16*squeeze,y-7-j,r,skin[j])
    oval(x-8+16*squeeze,y-9,9,7,63);oval(x-7+16*squeeze,y-10,7,5,64)
    line(x-13+16*squeeze,y-12,x-6+16*squeeze,y-14,70,2)
    line(x-37,y-6,x-31,y,skin[1])
    if s.fx:
        for j in range(5):
            drop=(s.dt+7*j)%24
            if s.dt<7*j:continue
            yy=y+24+drop*drop*.116
            if yy<top:oval(x+sin(j*5)*5,yy,2,4,104)
        if 8<s.dt<55:
            line(x,y+25,gx,top,92,3);line(x+1,y+25,gx+1,top,104)
        if s.dt>=12:
            for j in range(7):
                u=(s.dt-12+j*3)%23/23
                oval(gx+(j-3)*12*u,top-28*sin(pi*u),2,2,104)
    if s.light:
        line(x+16,y+13,x+28,y+4,45,2)
    d.arc((197,131,307,155),0,180,fill=45,width=2)
    for i in range(9):
        leaf(435-i*7,251,(-1)**i*23,-14-i*2)
    return im

def sound(stems,t,x,k,rng):
    # A softer squeeze leaves room for the following ice clinks.
    stems["foley"]*=.16
    for j in range(8):
        a=np.maximum(0,x-.24-j*.208)
        drop=.043*np.sin(2*pi*(640+j*37+820*a)*a)*np.exp(-23*a)
        stems['foley'][k:]+=drop[:,None]*[.71,1]
    stems['ambience']+=.009*np.sin(2*pi*121*t[:,None])
    stems['foley'][:]=.038*np.tanh(stems['foley']/.038)

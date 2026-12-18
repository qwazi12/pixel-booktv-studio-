"""Salt Run. A low-slung cargo coupe on a raised salt-marsh road."""
from math import sin,cos,pi,exp
import random
from PIL import Image,ImageDraw
import numpy as np

def geometry(p,s):
    # Metres. Reverse z points down the track. Geometry is painter ordered.
    speed=p['speed']
    offset=s.dt/30*speed+1.9
    rise=max(0,sin(pi*(1+s.phase*30/p['action']['lead']))) if -p['action']['lead']<=s.dt<0 else 0
    height=p["jump"]*rise
    drift=.65*sin(s.t*1.55)
    surfaces=[]
    def face(c,*v):surfaces.append((c,v))
    def road(x,z,w,length,c,y=0):
        face(c,(x,y,z),(x+w,y,z),(x+w,y,z+length),(x,y,z+length))
    def cube(x,y,z,w,h,l,a,b,c):
        road(x,z,w,l,c,y+h)
        for xx in [x,x+w]:
            face(b,(xx,y,z),(xx,y+h,z),(xx,y+h,z+l),(xx,y,z+l))
        face(a,(x,y,z+l),(x+w,y,z+l),(x+w,y+h,z+l),(x,y+h,z+l))
    for i in range(-25,3):
        z=i*4+offset%4
        if z>5: continue
        index=i-int(offset//4)
        if 0<=index<12:continue
        for side in [-1,1]:
            x=side*4.4
            cube(x-.11,-3,z,.22,3.26,.6,0,114,119)
            road(x-.19,z,.4,4,22,.06)
            if index%3==0:
                cube(x-.13,.1,z,.26,2.6,.27,0,31,131)
                cube(x-.17,2.35,z,.34,.19,.33,104,132,104)
        road(-4.2,z,8.4,4.02,40 if index%2 else 39)
        for x in [-4.05,3.9]:road(x,z,.13,4.02,44,.02)
        for x in [-1.65,1.65]:road(x,z,.08,1.9,43,.025)
        if index in [-1,12]:
            for k in range(12):road(-4+.68*k,z,.65,.61,36 if k%2 else 74,.045)
    if not rise:road(drift-1.4,-1.65,2.8,3.55,36,.04)
    else:road(drift-.85,-1,1.7,2,114,-2.8)
    # Body compresses on landing. Rear lamps and suspension have independent recovery.
    y=height+.06
    comp=.19*exp(-s.dt/8)*cos(s.dt*.52) if s.dt>=0 else 0
    for side in [-1,1]:
        for z in [-1.47,.78]:
            cube(drift+side*.97-.21,y,z,.42,.69,.79,36,37,39)
            for i in range(3):cube(drift+side*.97-.17,y+.09+i*.17,z+.79,.34,.035,.02,39,40,40)
    y+=.39-comp
    dark,red,hot,sun=p['paint']
    def part(x,h,z,w,b,l,a,c,d):cube(x+drift,y+h,z,w,b,l,a,c,d)
    part(-1.16,0,-1.99,2.32,.48,3.87,dark,red,hot)
    part(-1.21,.08,-1,2.42,.13,2.99,36,0,0)
    part(-.9,.48,-1.22,1.8,.52,2.03,1,0,hot)
    part(-.85,.53,.81,1.7,.38,.03,36,1,2)
    for j in range(4):part(-.8,.54+.1*j,.85,1.6,.034,.02,2,2,2)
    part(-.92,.99,-1.12,1.84,.09,1.9,red,red,sun)
    part(-1.15,.29,1.877,2.3,.18,.09,36,0,37)
    for x in [-1.08,.46]:
        part(x,.32,1.97,.62,.10,.03,104 if s.light else 100,28,132)
        part(x+.14,.78,1.3,.08,.34,.08,0,0,1)
    part(-1.31,1.09,1.16,2.62,.10,.49,red,28,sun)
    part(-.26,.06,2.01,.52,.19,.04,44,1,45)
    part(-.91,.52,1.16,1.82,.04,.68,red,dark,hot)
    for x in [-.85,.76]:
        part(x,.525,1.16,.09,.045,.68,44,43,104)
        part(x,-.065,1.91,.17,.105,.14,40,41,42)
    for j in range(7):
        part(-.39+.115*j,.29,1.984,.058,.115,.015,40,36,41)
    part(-.81,1.085,-.95,.1,.02,1.69,44,44,104)
    if s.fx:
        for j in range(20):
            a=s.dt/24;x=(-1 if j%2 else 1)*(1+.4*a*(1+j%5))
            z=2+a*(j%7)*.75
            face(104 if j%3 else 132,(drift+x,.14,z),(drift+x+.045,.16,z),(drift+x+.2*sin(j),.13+sin(pi*a)*.5,z+.52))
    return surfaces

def block(p,s):
    c=p['camera']
    return dict(yaw=c['orbit']*sin(s.t*.83),height=c['height']+.85*cos(s.t*1.18),
                distance=c['distance']+1.05*cos(s.t*1.3),
                points=[v for _,vs in geometry(p,s) for v in vs])

def paint(p,s,coords,rough):
    im=Image.new('L',(480,270),30);d=ImageDraw.Draw(im)
    sky=p['sky'];rng=random.Random(12)
    for i,c in enumerate(sky):d.rectangle((0,i*18,479,269),fill=c)
    d.ellipse((289,21,371,103),fill=104)
    for y in range(63,107,6):d.line((286,y,374,y),fill=sky[min(y//18,6)],width=1+y//37)
    for j in range(14):
        x=(rng.randrange(600)-s.t*(2+j%3))%600-60;y=rng.randrange(18,94)
        d.rectangle((x,y,x+46,y+1),fill=sky[max(0,y//18-1)])
    for layer,c in enumerate([123,98,31]):
        for i in range(12):
            x=(i*61+layer*27-26*sin(s.t*.83)*(layer+1))%720-105
            h=rng.randrange(5,58)-layer*4
            d.polygon([(x,128),(x+17,106-h*.61),(x+22,108-h),(x+50,104-h),(x+56,124-h*.5),(x+82,130)],c)
            d.polygon([(x+50,104-h),(x+56,124-h*.5),(x+65,126),(x+54,105-h)],131)
    d.rectangle((0,125,479,269),fill=119)
    if not rough:
        for i in range(340):
            x=rng.randrange(480);y=125+int((rng.random()*145+s.t*13)%145)
            d.line((x,y,x+rng.randint(2,29),y),rng.choice([114,120,130,131,132] if abs(x-330)<38 else [114,120]))
    idx=0
    for c,verts in geometry(p,s):
        points=coords[idx:idx+len(verts)];idx+=len(verts)
        if any(pt is None for pt in points):continue
        pix=[(round(x),round(y)) for x,y in points]
        d.polygon(pix,fill=c,outline=36 if rough else None)
    if s.fx and not rough:
        for j in range(48):
            a=s.dt/p['effects']['frames']
            x=238+(-1 if j%2 else 1)*(48+a*rng.randrange(30,220));y=180+a*rng.randrange(4,75)-sin(a*pi)*rng.randrange(5,30)
            d.line((x,y,x+(-1 if j%2 else 1)*(1-a)*15,y+2),fill=[104,74,132][j%3])
    return im

def sound(stems,t,x,k,rng):
    pitch=61+20*np.sin(t*1.4)+23*np.clip((t-k/48000+2)/2,0,1)
    a=np.cumsum(pitch)*2*pi/48000
    stems['ambience']+=((np.sin(a)+.27*np.sin(3*a))*.051)[:,None]
    stems['foley'][k:]+=(.21*np.sin(2*pi*46*x)*np.exp(-7*x))[:,None]

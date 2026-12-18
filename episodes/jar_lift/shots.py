"""Lantern hour. A slip-fit brass lid, an open window and a last visitor."""
import math
import random
import numpy as np
from PIL import Image, ImageDraw
from pbs.acting import blink, drawing_time, track
from pbs.grip import LID, far, near
from pbs.face import eye


class Pen:
    def __init__(self, image, x=0, y=0):
        self.image, self.d, self.x, self.y = image, ImageDraw.Draw(image), round(x), round(y)

    def move(self, x, y):
        return Pen(self.image, self.x+x, self.y+y)

    def points(self, xy):
        return [(self.x+round(x), self.y+round(y)) for x,y in zip(xy[::2],xy[1::2])]

    def line(self, c, *xy, w=1):
        self.d.line(self.points(xy), c, width=w, joint='curve')

    def poly(self, c, *xy):
        self.d.polygon(self.points(xy), c)

    def oval(self, c, *xy):
        self.d.ellipse(self.points(xy), c)

    def box(self, c, *xy):
        self.d.rectangle(self.points(xy), c)


def block(plan, s):
    return dict(height=.9, distance=2, yaw=0, points=[[0,.9,0]])


def garden(b,t):
    rng=random.Random(18)
    for y,c in [(0,30),(28,31),(65,115),(93,130),(115,131),(140,132)]:
        b.box(c,0,y,479,269)
    for _ in range(48):
        x,y=rng.randrange(480),rng.randrange(105)
        b.line(121,x,y,x+1,y)
    b.oval(75,62,27,101,66)
    b.oval(31,71,22,105,60)
    for y,c in [(145,31),(164,0),(181,105)]:
        for x in range(-18,510,17):
            h=rng.randrange(8,48)
            b.oval(c,x-22,y-h,x+22,y+35)
            b.box(c,x-18,y,x+18,210)
    for x in [28,310,439]:
        b.box(36,x,0,x+15,210)
        b.box(40,x+11,0,x+13,210)
    b.box(36,0,80,479,90)
    b.line(41,0,90,479,90)
    for x in (0,36,415,455,476):
        for j in range(7):
            y=185-j*17
            u=x+round(7*math.sin(t*.057+j*.6+x))
            b.line(6,x,206,u,y,w=3)
            for sign in (-1,1):
                v=u+sign*rng.randint(13,31)
                b.poly(105,u,y,v,y-16,v-3*sign,y-4,u,y+3)
                b.line(82,u,y,v,y-16)
    b.box(18,0,202,479,269)
    for y in (205,228,255):
        b.box(12,0,y,479,y+19)
        b.line(14,0,y,479,y)
        for _ in range(24):
            x,v=rng.randrange(480),y+rng.randrange(2,19)
            b.line(13,x,v,x+rng.randrange(4,60),v)


def glow(b,x,y,t):
    a=b.move(x,y)
    r=7+round(2*math.sin(t*.23))
    for z,c in [(r,21),(5,74),(3,92),(1,70)]:
        a.oval(c,-z,-z,z,z)
    wing=2+int(t)%4
    a.line(75,-1,-3,-5,-wing-3,0,-4,5,-wing-3,2,-3)


EYE_Y=24


def glance(b,t):
    back=t>0
    h=b.move(*head(t))
    h.oval(36,-170,-180,174,194)
    h.poly(82,-198,220,-86,144,75,135,210,221)
    h.poly(48,-59,126,50,124,46,169,-16,202,-61,170)
    h.poly(57,-45,153,47,133,40,166,-16,193)
    h.poly(105,-118,164,-77,139,-20,195,-25,214)
    h.poly(84,-24,196,66,141,109,158,5,212)
    h.poly(48,-143,-40,97,-75,117,91,59,145,-30,164,-104,121,-147,49)
    h.poly(57,-139,-40,84,-64,108,80,55,139,-28,159,-99,117,-142,43)
    h.poly(58,-139,-40,-65,-41,-86,54,-57,126,-102,110,-141,42)
    h.oval(48,96,-3,141,69)
    h.oval(57,101,2,134,64)
    h.oval(49,108,17,125,46)
    h.oval(23,110,57,122,70)
    for x,y,r in [(-123,-76,58),(-72,-92,61),(-8,-100,75),(68,-76,71),(121,-33,52),(142,25,33)]:
        h.oval(36,x-r,y-r,x+r,y+r)
        h.oval(30,x-r+5,y-r+3,x+r-6,y+r-8)
        h.line(115,x-r+6,y+3,x-r+12,y+20,x-r+24,y+29,w=3)
        h.line(31,x-r+10,y+2,x-r+19,y+18,x-r+32,y+25,w=5)
        h.line(115,x-r+18,y+9,x-r+11,y+1,w=2)
    h.line(23,80,-41,120,-65,w=5)
    h.line(74,91,-32,131,-56,w=3)
    if back:
        look,down=eyeline(t)
    else:
        look=track(t,(-122,4),(-117,-8))
        down=track(t,(-122,0),(-117,4))
    for x,inner in [(-88,1),(24,-1)]:
        e=h.move(x,EYE_Y)
        e.oval(59,-27,22,24,33)
        p=dict(open=1.18*(1-blink(t,-151,111)),squint=.12,look=look,look_y=down,
               worry=2 if not back else 0,**{'raise':3 if back else 0})
        eye(e,27,p,inner,dict(line=24,white=69,iris=6,pupil=36,shine=45,brow=18,skin=57,crease=59))
        for i in range(4):
            e.box(49,-16+i*8,35+i%2*4,-14+i*8,37+i%2*4)
    h.poly(56,-47,31,-64,73,-36,75)
    h.line(48,-64,73,-42,77,-34,73,w=3)
    smile=track(t,(90,0),(116,1))
    h.line(48,-63,107-7*smile,-43,107,-24,106,-8,105-10*smile,w=4)
    h.line(60,-50,114,-31,114,w=3)
    if back:
        glow(b,*fly_return(t),t)


def fly_insert(t):
    """Firefly in the insert. After the lid comes off it climbs out through the top left."""
    return (track(t,(-100,112),(-67,169),(-31,122),(2,93),(33,189),(60,110),(74,60)),
            track(t,(-100,197),(-72,173),(-38,187),(-9,112),(31,55),(60,8),(74,-30)))


def fly_return(t):
    """The same flight in her close-up: it enters at the bottom still climbing left, then hangs near her eyes."""
    return (track(t,(74,150),(90,118),(110,95),(135,55)),
            track(t,(74,290),(90,200),(110,110),(135,35)))


def head(t):
    """Where the return close-up draws her head."""
    return 300+track(t,(-120,0),(-101,-12),(78,-12),(116,7)),95+5*math.sin(t*.064)


def eyeline(t):
    """Her eyes follow the firefly about three frames late, within the eye's range."""
    fx,fy=fly_return(t-3)
    hx,hy=head(t)
    look=max(-8,min(4,(fx-(hx-32))/20))
    down=max(-3,min(4,(fy-(hy+EYE_Y))/15))
    return look,down


def pose(t):
    x=track(t,(-53,148),(-12,349),(0,345))
    y=track(t,(-56,123),(-36,73),(-14,105),(0,213))
    palm=track(t,(-94,0),(-70,1),(10,1),(36,0))
    load=round(track(t,(-70,0),(-63,5),(-55,3),(-4,2),(3,6),(11,0)))
    curls=[track(t,(-91+i*2,0),(-75+i,1),(8+i*2,1),(27+i*2,0)) for i in range(4)]
    return round(x),round(y),palm,load,curls


def pickup(b,t):
    x,y,palm,load,curls=pose(t)
    b.oval(18,x-86,224,x+75,244)
    b.oval(18,45,220,256,246)
    j=b.move(148,123)
    for w,c in [(83,36),(80,41),(76,105),(69,0)]:
        j.box(c,-w,36,w,97)
        j.oval(c,-w,78,w,114)
        j.oval(c,-w,16,w,55)
    j.oval(36,-70,82,70,107)
    j.oval(105,-64,86,64,101)
    j.box(105,-67,11,67,40)
    j.oval(43,-71,4,71,30)
    j.oval(36,-65,7,65,25)
    j.oval(1,-58,11,58,24)
    j.line(5,-70,18,-62,24,-43,27,w=2)
    j.line(4,-72,44,-72,84,-64,96,w=3)
    j.line(43,-66,48,-66,62,w=2)
    j.line(3,71,51,71,87,62,95,w=2)
    j.line(43,-39,109,18,111,44,107)
    j.line(3,-64,33,-48,37,35,37,60,33)
    j.line(43,-49,41,-34,42,-10,42)
    j.line(41,44,48,52,51,52,83,45,89)
    j.line(5,-54,99,-37,103,-12,103)
    j.line(41,56,47,61,49,61,68)
    for i in range(7):
        j.line(1,-51+5*i,64,-28+5*i,49)
    j.line(43,-73,79,-68,79)
    j.line(43,-71,76,-71,82)
    glow(b,*fly_insert(t),t)
    rim=b.move(x,y)
    hand=rim.move(track(t,(-100,55),(-88,0),(34,0),(68,157)),
                  track(t,(-100,-58),(-88,0),(34,0),(68,-193)))
    far(hand,LID,palm,load)
    # Raised off the jar towards eye height the lid is seen from lower down: more of its rolled side
    # shows. Seated on the jar (y 123) or set on the bench it shows none.
    u=min(1,max(0,(123-y)/50))
    side=round(8*u)
    rim.oval(18,-74,-14,74,29+side)
    rim.box(18,-74,0,74,16+side)
    rim.line(20,-72,15+side,-48,23+side,0,27+side,48,23+side,72,15+side,w=2)
    rim.oval(21,-72,-13,72,24)
    rim.oval(23,-73,-15,73,12)
    rim.oval(54,-64,-11,64,8)
    rim.oval(22,-58,-9,58,7)
    for i in range(-66,70,6):
        v=round(13-8*(i/70)**2)
        rim.line(20,i,v,i,v+7)
        rim.line(23,i+2,v,i+2,v+5)
    rim.line(75,-52,-9,-23,-13,14,-13,w=2)
    opposing_thumb(hand,load,palm,u,t)
    near(hand,LID,curls,load,palm=palm)


def opposing_thumb(hand,load,palm,u,frame):
    """The thumb holds the lid's far right edge against the fingers. It runs down the outside of the
    rolled side, and its pad shows more and flattens harder as the lid rises and takes its weight."""
    t=hand.move(0,load-54*(1-palm))
    if palm<.5:
        # Off the lid the thumb stays tucked at the hand's right edge.
        t.oval(48,63,-27,83,7)
        t.oval(57,65,-26,81,4)
        t.line(60,78,-12,78,-4,w=2)
        return
    # Unfold from the tucked pose. Keep the outside edge against the rolled lip.
    opened=track(palm,(.5,0),(.96,1))
    # Break the seal, rebound under the smaller carrying load, compress again on landing.
    pressure=track(frame,(-70,0),(-62,2),(-58,2),(-54,5),(-51,5),
                   (-43,2),(-5,2),(3,5),(10,0))
    squash=round(pressure)
    reach=round(-3+opened*(13+8*u))
    tip=round(73+9*opened)
    # Root inside the palm's edge, so the thumb grows out of the hand rather than beside it.
    # Same skin and edge colours as the fingers (grip.near): edge 48, fill 57.
    t.line(48,62,-52,76,-24,tip,reach-4,w=24)
    t.line(57,64,-50,77,-23,tip,reach-5,w=19)
    # Pad: pressed against the rim edge, wider than tall once loaded.
    left=round(63+8*opened)-squash
    right=round(83+13*opened)+squash//2
    t.oval(48,left,reach-9,right,reach+9-squash)
    t.oval(57,left+2,reach-7,right-2,reach+6-squash)
    # The pale contact patch spreads along the rim rather than following the nail.
    t.oval(61 if squash>=4 else 60,tip-3-squash,reach-5,tip+6+squash,reach-squash//2)
    t.line(60,78,-12,78,-4,w=2)


def paint(plan,s,coords,rough):
    t=drawing_time(s.dt,plan)
    b=Pen(Image.new('L',(480,270)))
    garden(b,t)
    if -100<=s.dt<74:
        pickup(b,t)
    else:
        glance(b,t)
    return b.image


def sound(stems,t,x,k,rng):
    # Brass on wood, glass seal opening and a soft rising pair as the insect clears the rim.
    stems['foley']*=.37
    for frame,freq,gain,decay in [(-54,1232,.088,17),(0,794,.105,12),(2,1191,.04,21)]:
        start=k+frame*1600
        u=t[:len(t)-start]
        ring=np.exp(-decay*u)*np.cos(2*np.pi*freq*u)
        pan=[1,.72] if frame<0 else [.7,1]
        stems['foley'][start:]+=gain*ring[:,None]*pan
    for frame,freq in [(-16,784),(19,1175)]:
        start=k+frame*1600
        u=t[:len(t)-start]
        bell=np.sin(2*np.pi*freq*u)*np.exp(-4*u)*(1-np.exp(-36*u))
        stems['music'][start:]+=.035*bell[:,None]

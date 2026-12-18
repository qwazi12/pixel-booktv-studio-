"""Right-hand grips. Draw the far hand, the held prop, then the four near fingers.

Coordinates are relative to the centre of the prop's upper rim. The two poses
use different knuckle spacing, reach and contact depth. Positive load is in px.
"""
from dataclasses import dataclass
from pbs.acting import track


@dataclass(frozen=True)
class Grip:
    roots: tuple
    offsets: tuple
    depth: tuple
    thumb: int


BLOCK = Grip((-43,-18,7,31), (-8,-5,0,4), (24,28,22,12), 52)
LID = Grip((-50,-20,11,40), (-13,-6,6,14), (6,13,13,4), 64)


CUFF=((62,-121),(129,-17))


def cuff(xy):
    """Clip a polygon to the hand side of the cuff line (Sutherland-Hodgman, one edge)."""
    (ax,ay),(bx,by)=CUFF
    side=lambda x,y: (bx-ax)*(y-ay)-(by-ay)*(x-ax)
    pts=list(zip(xy[::2],xy[1::2]))
    out=[]
    for (px,py),(qx,qy) in zip(pts,pts[1:]+pts[:1]):
        sp,sq=side(px,py),side(qx,qy)
        if sp>=0:
            out.append((px,py))
        if (sp>=0)!=(sq>=0):
            k=sp/(sp-sq)
            out.append((round(px+k*(qx-px)),round(py+k*(qy-py))))
    return [c for p in out for c in p]


def far(b, style, close, load, arm=True):
    h=b.move(0,load-54*(1-close))
    # Under load the hand sinks further than the forearm, so the wrist extends.
    fore=b.move(0,round(load*.3)-54*(1-close))
    # Without the sleeve, stop the skin at the cuff line so no bare forearm shows past it.
    cut=(lambda xy: xy) if arm else (lambda xy: cuff(xy))
    h.poly(48,*cut((-45,-51,-26,-95,117,-161,186,-129,172,-63,80,-18,39,-4,-19,-13)))
    h.poly(57,*cut((-39,-51,-21,-91,121,-153,153,-66,81,-25,43,-13,-22,-20)))
    h.poly(59,*cut((-24,-87,123,-156,140,-116,52,-70,8,-57)))
    if load>=3:
        h.line(59,52,-104,74,-66,101,-31,w=2)
    # arm=False leaves the sleeve to a shot that draws the arm from its own camera.
    if arm:
        fore.poly(39,62,-121,171,-225,296,-97,129,-17)
        fore.poly(82,67,-121,178,-221,288,-107,131,-22)
        fore.line(84,76,-126,137,-31,w=6)
        fore.line(107,97,-137,159,-39,w=6)
    # Opposing thumb goes behind the handle. Only its outer edge stays visible.
    thumb=h.move(style.thumb+14*(1-close)-load*.5,0)
    thumb.poly(48,-22,-37,19,-38,22,-12,15,4,1,9,-14,3,-26,-9)
    thumb.poly(57,-20,-38,16,-41,19,-13,12,1,1,6,-12,0,-22,-10)
    thumb.oval(60,3,-13,15,0)
    for root in style.roots:
        h.line(48,root,-45,root+14,-68,w=23)
        h.line(57,root,-45,root+14,-68,w=19)


def joints(style, i, close, load, tap=0, *, palm):
    """Near knuckle, middle joint and finger pad, in prop space."""
    x=style.roots[i]
    # All roots ride the same palm. Curl changes reach below the joint only.
    lift=round(54*(1-palm))
    push=round(load) if i==0 else round(load*.65) if i==1 else 0
    gap=round(tap) if i==2 else 0
    dx=round(style.offsets[i]*close-13*(1-close))
    # Proximal and distal segments are about equal; the middle joint rides on the rim.
    return ((x+8,-46+(2,0,2,6)[i]+round(load)-lift),
            (x+2,-9+(1,0,1,3)[i]+push-lift-gap//2),
            (x+dx,round(style.depth[i]*close)-lift+push-gap))


def near(b, style, curls, load, tap=0, *, palm):
    for i in reversed(range(4)):
        (x,y),(u,v),(p,q)=joints(style,i,curls[i],load,tap,palm=palm)
        radius=(12,13,12,10)[i]
        # The finger tapers: the tip is one pixel narrower than the knuckle each side.
        for c,r in ((48,radius),(57,radius-2)):
            b.line(c,x,y,u,v,w=2*r)
            b.line(c,u,v,p,q,w=2*r-2)
            for a,d,k in ((x,y,r),(u,v,r),(p,q,r-1)):
                b.oval(c,a-k,d-k,a+k,d+k)
        b.line(59,x-3,y-6,u-4,v,p-4,q-6,w=6)
        b.line(60,x-5,y-4,x+2,y-6,x+5,y-5,w=2)
        b.line(56,u-6,v+2,u-1,v+4,u+5,v+3,w=2)
        b.line(56,p-6,q-14,p,q-12,p+5,q-13)
        b.oval(61 if i<2 and load>=4 else 60,p-6,q-8,p+5,q+4)
        b.line(69,p-4,q-5,p-2,q-6,p+2,q-6)
        if load:
            b.line(59,x+6,y-9,x+10+load,y-15-load)


def finger_curls(t):
    return tuple(track(t,(-106+2*i,0),(-93+2*i,1)) for i in range(4))

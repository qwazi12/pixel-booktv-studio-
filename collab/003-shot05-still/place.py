"""Shot 05. Original graphite drawings on flat local coordinates, in metres."""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
from collections import OrderedDict
from dataclasses import dataclass
from functools import lru_cache
from math import sin, cos, pi
import random
import cv2 as cv
import numpy as np

ROOT = Path(__file__).resolve().parent
SPACE = ROOT.parents[1] / 'pillar-08-space'
sys.path[:0] = [str(SPACE), str(ROOT.parent / '002-characters')]
from space import Scene
from proxy import View

W,H = 1920,1080
scene = Scene.load(SPACE/'scenes/last_train')
def camera(t):
    v = View(*scene.camera(scene.shot(t),t),W,H)
    return dict(eye=v.eye,right=v.r,up=v.u,forward=v.f,k=v.k)

def save(name,a):
    if not cv.imwrite(str(ROOT/name),a):
        raise IOError(name)

def values():
    """Four masses, blocked by eye at quarter scale. Keep this independent of finish."""
    m = np.full((270,480),62,np.uint8)
    def shape(g,*p):
        cv.fillPoly(m,[np.int32(p)],g,cv.LINE_AA)
    shape(125,(0,127),(174,123),(480,252),(480,270),(0,270))
    shape(125,(0,21),(141,106),(141,126),(0,181))
    shape(125,(0,160),(141,123),(141,126),(0,181))
    shape(62,(158,164),(220,149),(358,270),(173,270))
    shape(125,(177,115),(370,16),(480,24),(480,231),(395,238),(177,125))
    shape(125,(178,111),(370,17),(366,224),(178,126))
    shape(62,(180,125),(366,166),(366,224))
    shape(62,(178,110),(371,15),(370,22))
    for x,y,w,h in [(385,101,33,55),(318,102,31,54),(288,104,19,43),
                     (244,109,10,29),(235,110,7,24),(212,112,5,17),
                     (202,113,4,15),(189,114,3,11)]:
        shape(191,(x,y),(x+w,y-1),(x+w,y+h),(x,y+h-3))
        if x==318:cv.line(m,(x+3,y+6),(x+w-3,y+5),255,2)
    for x,y,w in [(81,83,3),(113,96,2),(127,102,1),(135,106,1)]:
        cv.line(m,(x,y),(x,233-y),62,w)
        cv.ellipse(m,(x+2,y),(w*2,w),0,0,360,255,-1)
        for j in range(233-y,269,7):
            cv.line(m,(x-1,j),(x+3+j%5,j-1),191,1)
    for x,y,w,h in [(35,86,16,50),(78,98,7,32),(98,103,5,24)]:
        cv.rectangle(m,(x,y),(x+w,y+h),62,-1)
    shape(62,(122,167),(136,152),(137,170),(160,169),(155,215),(130,217))
    shape(191,(128,192),(136,170),(159,169),(158,191))
    cv.circle(m,(388,187),7,62,-1)
    cv.circle(m,(388,187),3,191,-1)
    for x,y in [(294,205),(211,162)]:
        for j in [1,9,15,33,40]:
            cv.line(m,(x-2,y+j),(x+4,y+j-1),125,2)
    shape(191,(242,104),(258,103),(258,129),(242,129))
    cv.ellipse(m,(250,119),(6,6),0,0,360,62,-1)
    shape(191,(245,169),(255,170),(255,193),(249,199),(244,198))
    shape(191,(248,170),(255,169),(262,212),(260,224),(256,224),(255,213))
    shape(255,(246,125),(253,124),(264,129),(277,137),(268,153),(264,152),
          (269,139),(263,136),(263,159),(258,181),(241,179),(240,158),
          (241,138),(235,148),(229,145),(235,133))
    cv.line(m,(260,128),(242,156),125,2,cv.LINE_AA)
    shape(191,(236,153),(245,154),(245,169),(236,168))
    save('values.png',m)


def byte(a):
    return np.clip(a,0,255).astype(np.uint8)

def field(rng,h,w,x,y):
    # Interpolated offsets for clouds, water and broken stroke boundaries
    grid = rng.standard_normal((max(2,int(h/y)),max(2,int(w/x))),dtype=np.float32)
    return cv.resize(grid,(w,h),interpolation=cv.INTER_CUBIC)

def rect(x,y,X,Y):
    return [(x,y),(X,y),(X,Y),(x,Y)]

def oval(x,y,w,h,a=0,b=2*pi,n=42):
    return [(x+w*cos(t),y+h*sin(t)) for t in np.linspace(a,b,n)]

def roundrect(x,y,X,Y,r):
    r=min(r,(X-x)/2,(Y-y)/2)
    return sum([oval(a,b,r,r,k*pi/2,(k+1)*pi/2,9)
                for k,(a,b) in enumerate([(X-r,Y-r),(x+r,Y-r),(x+r,y+r),(X-r,y+r)])],[])

class Pencil:
    """Work on one piece of the picture. Paths in local units. Weights in nib widths."""
    def __init__(self,w,h,seed,xy=lambda x,y:(x,y),base=None,nib=1):
        self.w,self.h,self.xy,self.nib=w,h,xy,nib
        self.g=np.full((h,w),base or 0,np.uint8)
        self.a=np.full_like(self.g,0 if base is None else 255)
        self.r=random.Random(seed)
        self.ng=np.random.default_rng(seed)

    def points(self,p):
        return np.array([self.xy(*q) for q in p],np.float32)

    def fill(self,p,g,ink=None,b=1):
        q=np.int32(self.points(p)*16+.5)
        cv.fillPoly(self.g,[q],int(g),cv.LINE_AA,4)
        cv.fillPoly(self.a,[q],255,cv.LINE_AA,4)
        if ink is not None:
            self.line(p+[p[0]],ink,b)

    def line(self,p,g=48,b=1):
        pts=self.points(p)
        b*=self.nib
        if len(pts)<2 or b<.08:return
        # A pressure envelope plus imperfect return passes on the heavy edges.
        d=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
        if d[-1]<.1 and not getattr(self,"travels",False):return
        n=48 if getattr(self,'travels',False) else max(3,int(d[-1]/5))
        t=np.linspace(0,1,n)
        z=np.column_stack([np.interp(d[-1]*t,d,v) for v in pts.T])
        v=np.gradient(z,axis=0)
        perp=v[:,::-1]*[-1,1]/np.maximum(.01,np.linalg.norm(v,axis=1))[:,None]
        path=z+perp*self.ng.normal(0,min(.29,b*.14),(n,1))
        pressure=.42+.68*np.sin(t*pi)**.55+self.ng.normal(0,.145,n)
        r=perp*(pressure*max(.1,b-.74)*.5)[:,None]
        q=np.int32(np.vstack([path+r,(path-r)[::-1]])*16+.5)
        if b>1.07:
            cv.fillPoly(self.g,[q],int(g),cv.LINE_AA,4)
            cv.fillPoly(self.a,[q],255,cv.LINE_AA,4)
        else:
            self.hair(path,g,min(1,b),screen=True)
        if b>1.65 and d[-1]>13:
            self.hair(path+r*1.55,g,.46,screen=True)

    def hair(self,p,g=50,opacity=1,screen=False):
        q=np.asarray(p) if screen else self.points(p)
        # Work inside a short strip for translucent strokes
        if opacity<.99:
            x,y,w,h=cv.boundingRect(q.astype(np.float32))
            x0,y0=max(x-2,0),max(y-2,0)
            if x0>=self.w or y0>=self.h or x+w+2<=x0 or y+h+2<=y0:return
            sl=np.s_[y0:y+h+2,x0:x+w+2]
            dest=self.g[sl]
            m=dest.copy()
            cv.polylines(m,[np.int32((q-(x0,y0))*16)],False,int(g),1,cv.LINE_AA,4)
            cv.addWeighted(m,opacity,dest,1-opacity,0,dest)
        else:
            cv.polylines(self.g,[np.int32(q*16)],False,int(g),1,cv.LINE_AA,4)
            cv.polylines(self.a,[np.int32(q*16)],False,255,1,cv.LINE_AA,4)

    def box(self,x,y,X,Y,g,ink=None,b=1,r=0):
        self.fill(roundrect(x,y,X,Y,r) if r else rect(x,y,X,Y),g,ink,b)


def family(p,box,angle,pitch,reach,pressure,ink,seed,keep=None):
    """Parallel pencil runs on a bounded piece of the drawing. Angle in page
    coordinates, pitch in pixels. A keep mask reserves openings in the tone.
    Every change of direction or spacing requires another explicit run."""
    r=random.Random(seed)
    (x,y),(X,Y)=p.points([box[:2],box[2:]])
    x,X=sorted([round(x),round(X)])
    y,Y=sorted([round(y),round(Y)])
    x,X=max(0,x),min(p.w,X)
    y,Y=max(0,y),min(p.h,Y)
    w,h=X-x,Y-y
    if min(w,h)<1:return
    # Work in coordinates along and across the stroke. Lift between groups.
    c,d=cos(angle),sin(angle)
    corners=[(0,0),(w,0),(w,h),(0,h)]
    u=[a*c+b*d for a,b in corners]
    v=[b*c-a*d for a,b in corners]
    lines=np.zeros((h,w),np.uint8)
    a=min(v)
    while a<max(v):
        count=r.randrange(6,17)
        step=pitch*r.uniform(.86,1.16)
        along=min(u)-reach*r.random()
        while along<max(u):
            length=reach*r.uniform(.68,1.3)
            slant=r.uniform(-.037,.037)
            bow=r.uniform(-1.35,1.35)
            group=r.uniform(.83,1.14)
            for i in range(count):
                lo=along+r.gauss(0,length*.121)
                hi=along+length+r.gauss(0,length*.127)
                b=a+i*step+r.gauss(0,.21)
                if (max(c*lo-d*b,c*hi-d*b)<-9 or min(c*lo-d*b,c*hi-d*b)>w+9 or
                    max(d*lo+c*b,d*hi+c*b)<-9 or min(d*lo+c*b,d*hi+c*b)>h+9):continue
                pts=[]
                for j in range(10):
                    t=j/9
                    U=lo+(hi-lo)*t
                    V=b+slant*(U-along)+4*t*(1-t)*bow+r.gauss(0,.26)
                    pts.append((round((U*c-V*d)*16),round((U*d+V*c)*16)))
                power=min(255,round(group*r.uniform(132,254)))
                cv.polylines(lines,[np.int32(pts)],False,power,1,cv.LINE_AA,4)
            along+=length*.89
        a+=step*count
    if keep is not None:
        lines=cv.multiply(lines,keep[y:Y,x:X],scale=1/255)
    patch=p.g[y:Y,x:X]
    patch[:]=byte(patch+(float(ink)-patch)*lines*(pressure/255)+.5)

def stops(p,seed,spacing=6,vertical=False):
    """Ragged limits of a hatch group. The mask changes where a stroke
    stops, never its grey."""
    rng=np.random.default_rng(seed)
    def rag(a,b):
        return field(rng,p.h,p.w,b,a) if vertical else field(rng,p.h,p.w,a,b)
    return rag(spacing*2,spacing)*.72+rag(spacing,1.4)*.4

def carriage_tone(p,car):
    # One light ground. The long pull goes along the panels. Break the
    # runs in three steps beside the windows, carrying more light above.
    y,x=np.indices(p.g.shape,dtype='f')
    u,v=(x-8)/224,3.1-(y-8)/224
    loose=stops(p,502+car)
    glass=np.full_like(u,6.)
    for i,a in enumerate([.6,2.3,6.8,8.7,13.6,15.4]):
        if WINDOWS[car][i]<.2:continue
        gap=np.maximum(0,np.abs(u-(a+.6))-.57)
        dv=np.maximum(0,np.abs(v-1.45)-.47)
        glass=np.minimum(glass,np.sqrt(gap*gap+dv*dv)+.17*(1-WINDOWS[car][i]))
    reserve=glass+.036*loose+.022*np.sin(u*6+v*2)
    # Three cut shapes hold the big values when the drawing is reduced.
    # Leave the upper band clear. Below each sill, taper the same long
    # strokes through the shadow. Only cross them at the dirty kick strip.
    base=.82+.039*np.sin(3*u)+.028*loose
    p.g[(v<base+.19)&(p.a==255)]=149
    p.g[(v<base)&(p.a==255)]=118
    p.g[(reserve<.132)&(p.a==255)]=173
    run=np.select([reserve<.137,reserve<.26,reserve<.39],[0,65,139],211)
    run[(v>2.27+.073*loose)&(v<2.69+.041*loose)]=0
    run[v<base]=152
    run[u+.046*loose<.32]=104
    fade=np.select([u<4,u<10],[1.,.72],.48)*[1,.43,.23][car]
    family(p,(0,-.18,18,2.84),-.183,2.64,114,.47,32,41+car,byte(run*fade))
    deep=(v<.012+.029*loose+.021*np.sin(4*u))&(u>.22)
    family(p,(0,-.18,18,.28),.3,2.93,68,.37,23,87+car,byte(255*deep*fade))
    for k,a in enumerate([.6,2.3,6.8,8.7,13.6,15.4]):
        family(p,(a,.906,a+1.19,.95),-.14,2.1,48,.51/(1+car),38,151+k)

def scuffs(p,r,x,y,count,length,fall,ink):
    """Short, low-angle pulls following a ledge, with room between groups."""
    angle=r.uniform(-.14,.11)
    for i in range(count):
        u=x+r.gauss(0,length*.22)
        v=y+fall*r.random()
        d=length*r.uniform(.22,1.05)
        lift=(angle+r.gauss(0,.06))*d
        p.hair([(u,v),(u+d*.45,v+lift*.43+.004),(u+d,v+lift)],ink,r.uniform(.11,.41))

def rear_tone(p):
    # Keep the centre quiet and let the lower apron turn into shadow.
    r=random.Random(701)
    p.fill([(-1.48,-.18),(-1.48,.176),(-1.19,.209),(-.69,.168),
            (.51,.193),(1.18,.16),(1.48,.204),(1.48,-.18)],137)
    for x,n in [(-1.23,9),(-.39,17),(-.22,6),(.63,9),(1.16,13)]:
        scuffs(p,r,x,2.797,n,.228,-.064,87)
    for x in [-1.26,-.88,-.737,.53,1.04]:
        scuffs(p,r,x,-.055,14,.189,.201,63)
    # A few downstrokes where water runs off the window seals.
    for x in [-1.203,-.658,.69,1.15]:
        for j in range(13):
            u=x+r.gauss(0,.036)
            p.hair([(u,.98),(u-.012,.924),(u-.019,r.uniform(.705,.892))],58,r.uniform(.09,.31))

@dataclass
class Layer:
    """Raster pencil marks (straight grey) and their filled coverage, both uint8."""
    marks: np.ndarray
    matte: np.ndarray

    def over(self,ground):
        return byte(ground+(self.marks.astype('f')-ground)*(self.matte.astype('f')/255)+.5)

    def png(self):
        return cv.merge([self.marks]*3+[self.matte])

def layer(p):
    return Layer(p.g,p.a)

def flat(x,y,X,Y,ppm,seed,pad=8):
    return Pencil(round((X-x)*ppm)+2*pad,round((Y-y)*ppm)+2*pad,seed,
                  lambda a,b:(pad+(a-x)*ppm,pad+(Y-b)*ppm),nib=ppm/200)

class Page:
    def __init__(self,cam,w=W,h=H):
        self.w,self.h=w,h
        if callable(cam):
            self.pt=cam
        else:
            def get(name):
                if isinstance(cam,dict):return cam[name]
                if hasattr(cam,name):return getattr(cam,name)
                return getattr(cam,{'right':'r','up':'u','forward':'f'}[name])
            eye=np.array(get('eye'))
            r,u,f=np.array([get(s) for s in ('right','up','forward')])
            k=get('k')
            self.axes=eye,r,u,f,k
            def pt(x,y,z):
                d=(x,y,z)-eye
                s=k/max(.02,d@f)
                return (w/2+s*(d@r),h/2-s*(d@u))
            self.pt=pt

    def pencil(self,seed,xy=None,nib=1):
        return Pencil(self.w,self.h,seed,xy or (lambda x,y:(x,y)),nib=nib)

@lru_cache(maxsize=24)
def reduced(src,sx,sy):
    size=(src.w//sx,src.h//sy)
    return tuple(cv.resize(v,size,interpolation=cv.INTER_AREA) for v in (src.g,src.a))

def transfer(dst,src,coords,project,reduce=(1,1)):
    """Place a drawn cel. Inverse sampling keeps hatches fixed to the artwork."""
    a=src.points(coords)
    b=np.float32([project(*q) for q in coords])
    if np.ptp(b[:,0])<.01 or np.ptp(b[:,1])<.01:return
    x,y=np.maximum(0,np.int32(b.min(0))-10)
    X,Y=np.minimum([dst.w,dst.h],np.int32(b.max(0))+11)
    if X<=x or Y<=y:return
    im,mask=src.g,src.a
    if reduce=='perspective':
        # The nearest car spans a large change of scale. Integrate several
        # hatches across one sample at the distant end of the very same car.
        for level,start in [((1,1),0),((3,1),.06),((9,2),.32),((19,3),.69)]:
            if level!=(1,1):
                im,mask=reduced(src,*level)
            uv=(a+.5)*[im.shape[1]/src.w,im.shape[0]/src.h]-.5
            M=cv.getPerspectiveTransform(uv.astype('f'),(b-[x,y]).astype('f'))
            size=(int(X-x),int(Y-y))
            v=cv.warpPerspective(im,M,size).astype('f')
            k=cv.warpPerspective(mask,M,size).astype('f')
            if start==0:
                g,c=v,k
                yy,xx=np.indices(v.shape,dtype='f')
                inv=np.linalg.inv(M)
                u=(inv[0,0]*xx+inv[0,1]*yy+inv[0,2])/(inv[2,0]*xx+inv[2,1]*yy+inv[2,2])
                u/=src.w
            else:
                factor=np.clip((u-start)/(.17 if start<.1 else .27),0,1)
                g+=factor*(v-g)
                c+=factor*(k-c)
        sl=np.s_[y:Y,x:X]
        dst.g[sl]=byte(g+dst.g[sl]*(1-c/255)+.5)
        dst.a[sl]=byte(c+dst.a[sl]*(1-c/255)+.5)
        return
    if reduce!=(1,1):
        im,mask=reduced(src,*reduce)
        a=(a+.5)*[im.shape[1]/src.w,im.shape[0]/src.h]-.5
    M=cv.getPerspectiveTransform(a.astype('f'),(b-[x,y]).astype('f'))
    sl=np.s_[y:Y,x:X]
    # Prefilter the compressed directions gently for small cels.
    w,h=int(X-x),int(Y-y)
    g=cv.warpPerspective(im,M,(w,h))
    c=cv.warpPerspective(mask,M,(w,h))
    opacity=c.astype('f')/255
    dst.g[sl]=byte(g+dst.g[sl]*(1-opacity)+.5)
    dst.a[sl]=byte(c+dst.a[sl]*(1-opacity)+.5)


def sky(page):
    p=Pencil(page.w,page.h,145,base=57)
    h,w=p.g.shape
    f=lambda x,y:field(p.ng,h,w,x,y)
    horizon=page.pt(0,0,100000)[1]
    y,x=np.indices((h,w),dtype='f')
    bank=f(197,32)+.57*f(57,15)+.24*f(24,7)
    a=cv.remap(bank,x,y+.19*x+20*np.sin(x/221)+f(67,23)*4,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT)
    p.g[:]=byte(52+np.maximum(0,y/horizon)**2.35*68+6*a+f(130,109)*3)
    r=p.r
    p.box(0,horizon,w,h,81)
    for row in range(2):
        for j in range(w//7):
            x=r.randrange(w)
            top=horizon-10+11*row+sin(x/25)*3+r.uniform(-9,4)
            b=r.uniform(5,21)
            g=r.randrange(63,82)-row*16
            p.fill([(x-b,horizon+14)]+[(x-b*cos(t),top+b*.8*(1-sin(t))+r.gauss(0,1.7))
                       for t in np.linspace(0,pi,26)]+[(x+b,horizon+14)],g)
            for i in range(7):
                X=x+r.gauss(0,b*.35)
                p.hair([(X,top+20),(X-2,top+6)],g+31,.5)
    for j in range(w//2):
        x=r.randrange(w)
        p.hair([(x,horizon+35),(x+r.uniform(-6,12),horizon+r.randrange(8,34))],r.randint(66,118),.67)
    # The underside of each cloud gets one loose run of nearly horizontal strokes.
    for a,b,width in [(261,180,432),(675,73,385),(729,224,585),(467,351,470)]:
        for j in range(385):
            u=r.random()*width
            v=b-.146*u+12*sin(u/78)+r.gauss(0,32)
            k=r.uniform(14,84)
            p.hair([(a+u,v),(a+u+.54*k,v-.11*k+r.gauss(0,1)),(a+u+k,v-.17*k+r.gauss(0,3))],27,r.uniform(.05,.22))
    # Dark runs behind the rain, gathered at the tops of the banks.
    for i in range(730):
        a=r.uniform(0,1500)
        b=r.uniform(0,464)
        if sin(b/42+a/128)<-.41:continue
        dy=r.uniform(19,69)
        for k in range(r.randint(4,14)):
            u=a+2.4*k
            v=b+r.uniform(-9,9)
            span=dy*r.uniform(.68,1.3)
            p.hair([(u,v),(u-.23*span,v+.56*span),(u-.39*span,v+span)],16,r.uniform(.06,.29))
    return layer(p)

@lru_cache(None)
def plaster(i):
    p=flat(0,0,6,4.2,128,220+i)
    r=p.r
    p.box(-.012,0,6.012,4.2,157)
    # Draw the light falling down the wall in two irregular steps. These
    # edges stay in plaster coordinates, including the lift near the cap.
    if i%2==0:
        for g,outline in [(177,[(.61,4.09),(5.92,4.09),(5.66,3.54),(5.79,3.32),
              (5.46,2.55),(5.21,1.68),(4.2,.69),(2.66,.73),(2.73,.82),
              (1.98,1.25),(1.42,2.3),(1.04,3.14)]),
            (201,[(2.2,4.06),(5.01,4.06),(4.94,3.64),(5.17,3.44),
              (4.81,2.86),(4.57,2.46),(3.94,2.22),(3.01,2.32),(2.61,2.72),(2.45,3.32)])]:
            broken=[]
            for (x,y),(X,Y) in zip(outline,outline[1:]+outline[:1]):
                for a in np.arange(0,1,.04):
                    broken.append((x+(X-x)*a+r.gauss(0,.036),y+(Y-y)*a+r.gauss(0,.023)))
            p.fill(broken,g)
    # Isolated rubs against ledges, leaving wide intervals of untouched wall.
    for y,fall,starts in [(4.007,-.111,[.29,1.07,2.36,4.89,5.51]),
                          (.497,.091,[.28,2.44,3.29,4.16,5.33])]:
        for x in starts:
            scuffs(p,r,x+r.uniform(-.17,.17),y,r.randrange(7,21),.23,fall,53)
    for j in range(7):
        x,y=r.random()*6,r.random()*4
        for k in range(r.randint(4,19)):
            X,Y=x+r.gauss(-.009,.028),y-r.uniform(.003,.048)
            p.hair([(x,y),(X,Y)],60,r.uniform(.12,.52))
            x,y=X,Y
    p.box(-.01,0,6.01,.45,135)
    p.line([(0,.45),(3,.454),(6,.45)],69,1.25)
    p.line([(0,.443),(6,.443)],201,.8)
    p.line([(0,.02),(6,.018)],65,3)
    p.box(-.01,4.06,6.01,4.2,104)
    for y,g,b in [(4.07,39,3),(4.11,172,1.1),(4.19,230,2)]:
        p.line([(0,y),(6,y)],g,b)
    p.g[p.a==0]=0
    for x in [3.07,3.26,4.38]:
        scuffs(p,r,x,.824,17,.187,-.136,46)
    p.g[p.a==0]=0
    if i>2:
        # Drop the pressure of distant stains while keeping the pools legible.
        area=p.g[31:472,8:-8]
        area[:]=byte(154+(area.astype('f')-154)*(.71 if i<5 else .49))
    return p

@lru_cache(None)
def casement(i):
    p=flat(-.16,.73,1.76,2.75,186,833+i)
    p.box(0,1,1.6,2.7,56,39,2.2)
    # Dark header and left reveal. Four separately flashed panes
    p.fill([(0,1),( .098,1.09),(.098,2.58),(0,2.7)],111)
    p.fill([(1.48,1.1),(1.6,1),(1.6,2.7),(1.48,2.58)],138)
    for a in [.12,.83]:
        for y,Y in [(1.09,1.99),(2.065,2.57)]:
            p.box(a,y,a+.65,Y,92,25,2)
            family(p,(a,y,a+.65,Y),1.66,2.22,48,.61,23,19)
            for j in range(35):
                x=p.r.uniform(a,a+.63)
                v=p.r.uniform(y+.03,Y)
                p.hair([(x,v),(x-.009,max(v-p.r.random()*.073,y))],p.r.randrange(130,240),p.r.uniform(.32,1))
            p.line([(a+.01,Y-.01),(a+.01,y),(a+.65,y)],187,1.55)
            p.line([(a+.644,y),(a+.644,Y)],35,2.3)
    p.line([(.79,1.08),(.79,2.6)],181,4)
    p.line([(.1,2.026),(1.51,2.026)],172,2)
    p.fill([(-.06,1.05),(0,.857),(1.55,.79),(1.64,1)],117)
    p.box(-.09,.918,1.7,1.01,177,52,1.7)
    p.fill([(-.09,1.01),(1.7,1.01),(1.56,1.076),(.07,1.076)],233,70,1)
    p.line([(-.087,1.005),(1.684,1.005)],251,2.3)
    for k in range(61):
        x,y=p.r.uniform(.13,1.43),p.r.uniform(1.21,2.54)
        if abs(x-.8)<.086 or abs(y-2.03)<.059:continue
        p.line([(x,y),(x-.005,y-.028)],p.r.randint(127,245),p.r.uniform(1.1,2.9))
    p.g[p.a==0]=0
    return p

def station(page):
    p=page.pencil(342)
    for i in reversed(range(12)):
        z=43+6*i
        # The last bay stops at the north return.
        xy=lambda s,y:page.pt(-2.2,y,z+s)
        transfer(p,plaster(i),rect(0,0,6,4.2),xy)
        transfer(p,casement(i%3),rect(-.16,.73,1.76,2.75),lambda s,y:xy(s+3,y))
    return layer(p)

def window(p,x,y,w,h,i,power,nearest=False):
    """Rubber, bright inner lip, empty seats and a fluorescent strip seen through glass."""
    X,Y=x+w,y+h
    # Apply the lighting only inside the gasket. Leave the corners of
    # the underlying panel untouched.
    X0,Y0=map(int,p.xy(x-.016,Y+.021))
    X1,Y1=map(int,p.xy(X+.02,y-.023))
    patch=p.g[Y0:Y1,X0:X1]
    before=patch.copy()
    p.box(x-.012,y-.018,X+.011,Y+.014,64,33,2.7,.083)
    p.box(x+.009,y+.011,X-.009,Y-.009,111,None,1.1,.07)
    p.box(x+.024,y+.026,X-.024,Y-.026,48,30,1.9,.061)
    a,b=x+.049,X-.049
    v,u=y+.055,Y-.056
    p.box(a,v,b,u,237,97,1,.038)

    p.fill([(a,u-.022),(a+.02,u),(b-.021,u),(b,u-.02),(b,u-.147),(a,u-.128)],159)
    p.line([(a,u-.155),(b,u-.171)],95,1.2)
    p.box(a+w*.085,u-.092,b-w*.085,u-.043,255,223,.65,.023)
    # far window in the opposite wall
    p.box(a+.064,v+.084,b-.052,u-.228,208,151,1.6,.047)
    p.box(a+.076,v+.103,b-.067,u-.24,249,171,.94,.045)
    if w>.8:
        p.line([(a,u-.193),(b,u-.193)],119,2.1)
        p.line([(a,u-.184),(b,u-.184)],255,1.6)
        l=a+.24+(i%3)*.106
        for k in [l,l+.253]:
            p.line([(k,u-.19),(k,u-.25),(k-.039,u-.308),(k-.036,u-.32),(k+.04,u-.32),
                    (k+.041,u-.306),(k,u-.25)],132,1.5)
    for j in range(2 if w>.8 else 1):
        s=a+.008 if j==0 else b-.302
        p.box(s,v+.005,s+.295,v+.132+.033*j,129,69,1.7,.037)
        p.line([(s+.012,v+.098+j*.033),(s+.032,v+.12+j*.033),(s+.252,v+.12+j*.033)],208,1.3)
    l=a+.139 if i%2 else b-.139
    p.box(l-.014,v+.013,l+.015,u-.078,166,88,1.13,.01)
    p.line([(l-.005,v+.015),(l-.005,u-.091)],248,1.64)
    p.box(l-.025,u-.138,l+.021,u-.102,124,80,.78,.008)
    p.line([(a+.026,v+.003),(b-.029,v+.003)],74,2.4)
    for k in range(43):
        s=p.r.uniform(.01,.135) if k<36 else p.r.uniform(.145,.18)
        p.hair([(a+s,v+.03),(b-.26+s,u-.023)],255,p.r.uniform(.4,.98))
    for k in range(round(w*118)):
        s=p.r.uniform(a+.01,b-.01)
        t=p.r.uniform(v+.014,u-.015)
        p.hair([(s,t),(s-.003,t-.013)],129 if k%3 else 255,.52)
    p.line([(x+.032,Y-.041),(x+.071,Y-.018),(X-.11,Y-.018)],237,1)
    p.line([(a-.037,v+.03),(a-.016,v-.027),(x+.27,y+.008)],43,1.5)

    drawn=patch!=before
    patch[drawn]=byte(patch[drawn]*power+55*(1-power))
    if nearest:
        p.box(a+w*.085,u-.092,b-w*.085,u-.043,255,223,.65,.023)

def doorway(p,x,X,top,paired):
    p.box(x-.028,.021,X+.028,top+.034,94,49,2,.049)
    p.box(x-.016,.035,X+.019,top+.022,122,None,1.3,.038)
    p.box(x,.05,X,top,54,27,2.2,.031)
    m=(x+X)*.5
    for a,b in ([(x+.022,m-.009),(m+.009,X-.022)] if paired else [(x+.025,X-.025)]):
        p.box(a,.076,b,top-.024,113 if paired else 158,44,1.2,.019)
        family(p,(a,top-.136,b,top-.03),1.25,2.51,24,.38,36,201)
        family(p,(b-.063,.126,b-.012,top-.084),1.62,2.66,68,.38,42,203)
        p.line([(a+.014,.31),(a+.014,top-.061),(a+.046,top-.049)],184,1.25)
        p.line([(a,.09),(b,.09)],99,1.16)
    p.box(x-.018,.023,X+.024,.064,138,51,1.7)
    p.line([(x+.01,.052),(X-.069,.052)],221,1.61)
    if not paired:
        for y in [.27,1.73]:
            p.box(x-.019,y,x+.022,y+.092,104,43,1.4,.011)
            p.line([(x-.009,y+.011),(x-.009,y+.089)],225,1.7)
        p.box(X-.119,.84,X-.055,1.021,101,53,1.5,.02)
        p.box(X-.108,.877,X-.067,.992,51,None,1,.017)
        p.box(X-.095,.89,X-.075,.981,189,46,1.1,.008)

def weather(p,x,X,top,bottom,n):
    r=p.r
    for k in range(n):
        a=r.uniform(x,X)
        y=r.choice([top-.1,bottom+r.random()*.66,top-r.uniform(.1,.38)])
        l=min(y-bottom,r.expovariate(4))
        for j in range(r.randint(2,8)):
            b=r.gauss(a,.008)
            p.hair([(b,y),(b+.004,y-l*r.random())],r.choice([54,248]),r.uniform(.065,.26))

def trim(p,x,X,side):
    # Rolled roof, rain gutter and a dirt-catching kick strip
    for y,Y,g in [(2.817,2.89,149),(2.855,2.878,163),(-.195,-.127,130),
                  (-.167,-.14,187),(-.096,-.088,227)]:
        p.box(x,y,X,Y,g if side else g-23)
    for y,g,b in [(2.81,90,1.6),(2.849,178,2.1),(2.89,88,1),(-.191,49,2),(-.118,235,1.3)]:
        p.line([(x,y),(X,y)],g,b)

WINDOWS=((1,.747,.805,.737,.681,.653),(.635,.72,.32,.666,.05,.57),(.595,.33,.65,.26,.52,.43))

@lru_cache(None)
def flank(car=0,turned=False):
    p=flat(0,-.21,18,3.1,224,1107)
    p.box(0,-.196,18,3.096,159,36,3,.074)
    carriage_tone(p,car)
    if not turned:trim(p,.009,17.996,True)
    weather(p,.02,17.98,2.823,-.18,[53,19,6][car])
    for x in [.136,17.856]:
        p.line([(x,-.185),(x,2.986)],105,1.6)
        p.line([(x+.015,.013),(x+.015,2.973)],243,1.44)
    for i,x in enumerate([.6,2.3,6.8,8.7,13.6,15.4]):

        window(p,x,.95,1.2,1,i,min(.824,WINDOWS[car][i]),nearest=car==0 and i==0)
        weather(p,x,x+1.2,.99,.22,[8,4,2][car])
        if car==1 and i==1:
            p.box(x+.32,1.01,x+1.12,1.47,79,49,1.7,.07)
            p.line([(x+.37,1.44),(x+1.08,1.44)],169,2)
    for x in [4.95,11.75]:
        doorway(p,x,x+1.3,2.05,True)
    p.line([(.02,3.06),(17.88,3.06)],174,2.6)
    p.g[p.a==0]=0
    if turned:
        stop=int(p.xy(.176,0)[0])
        p.a[:,:stop]=0
        p.g[:,:stop]=0
        row=int(p.xy(0,2.92)[1])
        p.a[:row]=0
        p.g[:row]=0
    return p

@lru_cache(None)
def end(turned=False):
    p=flat(-1.52,-.23,1.52,3.14,276,119)
    outline=[(-1.5,-.133),(-1.5,2.876)]+oval(-1.288,2.876,.212,.22,pi,pi/2,20)
    outline+=oval(1.288,2.876,.212,.22,pi/2,0,20)+[(1.5,-.13),(1.482,-.195),
             (1.42,-.203),(-1.443,-.203),(-1.487,-.188),(-1.5,-.133)]
    p.fill(outline,151,38,2.7)
    rear_tone(p)
    if not turned:trim(p,-1.479,1.484,False)
    weather(p,-1.49,1.49,2.825,-.18,17)
    p.line([(-1.462,2.894),(-1.45,2.96),(-1.411,3.018),(-1.3,3.065),
            (.61,3.065)],176,1.7)
    for s in [-1,1]:
        window(p,(-1.25 if s==-1 else .6),1,.65,.9,s,.734)
        weather(p,(-1.25 if s==-1 else .6),(-.6 if s==-1 else 1.25),1.032,.31,8)
        x=s*1.15

        # Recessed marker lens. The small ring of scattered light stays
        # behind the dark bezel. No reflected beam on the surrounding body.
        for dx,dy,r,g,ink,b in [(.004,-.016,.129,77,59,2.2),(0,0,.126,115,39,2.2),
                                (0,.004,.108,68,44,1.5),(0,.005,.071,119,96,1),
                                (0,.005,.049,185,145,1)]:
            p.fill(oval(x+dx,.53+dy,r,r),g,ink,b)
        p.line(oval(x,.53,.119,.119,1.43,2.63),165,1.6)
        for y in [.17,2.32]:
            p.fill(oval(1.374*s,y,.013,.013),82,68,1)
        # vertical grab at the back corner, brackets visible at either end
        a=1.481*s
        for y in [.19,1.68]:
            p.box(a-.036,y,a+.036,y+.061,83,33,1.7,.015)
        p.box(a-.018,.212,a+.018,1.728,145,33,2.1,.016)
        p.line([(a-.006,.236),(a-.006,1.704)],243,2.2)
    doorway(p,-.45,.45,2,False)
    p.g[p.a==0]=0
    if turned:
        stop=int(p.xy(-1.323,0)[0])
        p.a[:,:stop]=0
        p.g[:,:stop]=0
        row=int(p.xy(0,2.92)[1])
        p.a[:row]=0
        p.g[:row]=0
    return p

@lru_cache(None)
def truck():
    p=flat(0,-.65,4.8,0,170,356)
    p.box(.27,-.357,4.77,-.009,49,31,2,.04)
    for x in [2,3.5]:
        for r,g in [(.305,81),(.29,156),(.26,67),(.203,102),(.103,53),(.072,157)]:
            p.fill(oval(x,-.305,r,r),g,32,1.7)
        p.line(oval(x,-.305,.278,.278,3.18,5.43),226,1.9)
        p.fill(oval(x,-.305,.047,.047),125,52,2)
    q=[(1.523,-.338),(1.559,-.213),(1.66,-.154),(2.311,-.154),(2.576,-.296),
       (2.943,-.296),(3.184,-.154),(3.876,-.154),(3.95,-.207),(4,-.34),
       (3.92,-.349),(3.834,-.27),(3.242,-.27),(3,-.409),(2.534,-.409),
       (2.266,-.27),(1.654,-.27),(1.57,-.353)]
    p.fill(q,126,35,2.1)
    p.line(q[1:9],211,1.4)
    p.box(2.56,-.318,2.949,-.255,138,26,2,.022)
    for i in range(5):
        y=-.246+i*.038
        p.box(2.643,y,2.86,y+.033,159,45,1.35,.012)
    return p



def turn_end(p,pt,x,y,z):
    """The distance along the gutter is measured in quarter arcs.
    Negative distances continue along the car, past one onto the rear."""
    radius=.18
    arc=radius*pi/2
    def point(u,h,offset=0):
        r=radius+offset
        if h>2.916:
            r=max(.066**2,radius**2-(h-2.916)**2)**.5+offset
        if u<0:return pt(x-1.32-r,y+h,z+radius-arc*u)
        if u>1:return pt(x-1.32+arc*(u-1),y+h,z+radius-r)
        return pt(x-1.32-r*cos(u*pi/2),y+h,z+radius-r*sin(u*pi/2))
    def run(h,a,b,n=14):
        pts=[a]+[j/n for j in range(n+1) if a<j/n<b]+[b]
        return [point(u,h) for u in pts]
    start,last=(radius-17.99)/arc,1+2.64/arc
    # One wash for the turn, carrying slightly into the tangent drawings.
    p.fill(run(-.194,-.036,1.024)+run(2.924,-.036,1.024)[::-1],152)
    pen=random.Random(130)
    # Broken low shadow and the narrow, irregular reserve on the turn.
    p.fill(run(-.194,-.021,1.011)+[point(u,v) for u,v in
           [(1.011,.19),(.93,.32),(.874,.303),(.73,.61),(.57,.56),(.285,.805),
            (.19,.776),(-.021,.998)]],138)
    p.fill(run(-.194,-.022,.52)+[point(u,v) for u,v in
           [(.49,.073),(.37,.156),(.405,.182),(.121,.77),(-.022,.792)]],107)
    # A last few pulls across the broken shadow under the end handle.
    for j in range(21):
        h=pen.uniform(.11,.71)
        u=.55-.53*h+pen.gauss(0,.062)
        p.hair([point(a,h-.075*a) for a in np.linspace(u-.39,u+.19,9)],
               53,pen.uniform(.09,.28))
    for mid,n in [(.09,18),(.43,19),(.76,16),(1.33,6),(1.89,10),(2.52,13),(2.75,6)]:
        for j in range(n):
            h=mid+pen.gauss(0,.049)
            lo,hi=(-pen.uniform(.05,.54),pen.uniform(.25,.77))
            if pen.random()<.35:lo,hi=pen.uniform(.54,.93),1+pen.uniform(.03,.14)
            tilt=pen.uniform(-.024,.046)
            p.hair([point(u,h+tilt*u+pen.gauss(0,.0009)) for u in np.linspace(lo,hi,9)],
                   41,pen.uniform(.1,.32))
    # Two broad flat bands in the roof shoulder.
    def barrel(a):
        return run(2.916+radius*sin(a),start,last)
    edges=[0,.32,.79,1.15,pi/2]
    for a,b,g in zip(edges,edges[1:],[148,163,163,142]):
        p.fill(barrel(a)+barrel(b)[::-1],g)
    p.hair(run(3.013,-3.2,2.3),184,.72)
    p.hair(barrel(pi/2),69)
    # Finish each pressure band at the opposite roof silhouette.
    def far_edge(a):
        return pt(x+1.32+.18*cos(a),y+2.916+.18*sin(a),z)
    for a,b,g in zip(edges,edges[1:],[148,163,163,142]):
        p.fill([barrel(a)[-1],far_edge(a),far_edge(b),barrel(b)[-1]],g)
    p.line([far_edge(a) for a in np.linspace(pi/2,0,14)],65,1.44)
    # One unbroken stroke per trim, including both tangent points. Small
    # pressure changes affect the lower edge of each narrow ribbon.
    us=[*np.linspace(start,0,309)[:-1],*np.linspace(0,1,28)[:-1],*np.linspace(1,1+2.80/arc,122)]
    for h,width,g in [(2.816,.074,143),(2.853,.019,161),(-.191,.063,115),
                      (-.166,.019,145),(-.096,.007,174),(2.808,.007,84),
                      (2.847,.008,178),(2.887,.004,76),(-.194,.008,46),(-.12,.005,176)]:
        line=[point(u,h+pen.gauss(0,.00083)) for u in us]
        line.extend(point(u,h+width+pen.gauss(0,.00065)) for u in reversed(us))
        p.fill(line,g)

    # The handle sits proud of the curved skin.
    for h in [.19,1.68]:
        p.fill([point(u,v,.016) for u,v in roundrect(.36,h,.64,h+.067,.03)],76,34,1.69)
    p.fill([point(u,v,.031) for u,v in roundrect(.436,.218,.561,1.724,.042)],129,29,2.1)
    p.line([point(.491,.293,.032),point(.491,1.681,.032)],209,1.66)


def train(page,t,platform_mask=None,count=3,face='both'):
    p=page.pencil(32)
    p.travels=True
    x,y,z=scene.at('train',t)
    ox=x-1.5
    for i in reversed(range(count)):
        z0=z+i*18.4
        def side(d):
            return lambda s,v:page.pt(ox+d,y+v,z0+s)
        def rear(d):
            return lambda a,v:page.pt(x+a,y+v,z0+d)
        if i>0:
            p.fill([side(.13)(u,v) for u,v in rect(-.54,-.17,.34,2.84)],53)
        # the dark strip behind the sill and the separate coupler shield
        if face!='rear':
            p.fill([side(.18)(u,v) for u,v in rect(.08,-.28,17.92,.05)],50,31,1.3)
            # Treads kiss the rail crowns at local y = -.305 - .305.
            # Start with the far running gear, in the shadow of the sill.
            for offset in (2.23,.77):
                for start in (12.,0.):
                    transfer(p,truck(),rect(0,-.65,4.8,0),
                             lambda u,v:side(offset)(u+start,v))
            for a,b in [(5.01,6.17),(6.62,7.06),(7.86,9.69),(10.23,11.42),(12.01,12.73)]:
                draw=side(.42)
                p.fill([draw(*q) for q in roundrect(a,-.468,b,-.139,.038)],98,35,1.55)
                if a==7.86:
                    for j in range(6):
                        v=-.436+j*.042
                        p.line([draw(a+.103,v),draw(b-.39,v)],37,1)
                p.line([draw(a+.04,-.45),draw(b-.05,-.45)],173,1)
        if face!='side':
            for s in [-1,1]:
                if face=='rear':
                    p.fill([rear(2)(*q) for q in roundrect(.73*s-.068,-.61,.73*s+.068,-.107,.055)],46,28,1.8)
                p.fill([rear(.284)(*q) for q in rect(1.176*s-.109,-.383,1.176*s+.109,-.145)],82,32,1.5)
            for u,v,a,g in [(.954,-.49,.25,58),(.75,-.438,.183,94),(1.12,-.354,.13,69)]:
                p.fill([rear(a)(*q) for q in roundrect(-u,v,u,-.09,.036)],g,33,1.6)
                p.line([rear(a)(-u+.1,v+.016),rear(a)(u-.1,v+.016)],138,1.32)
            # A narrow channel below the end door. Bolt heads catch light on the rim.
            R=rear(.18)
            grit=random.Random(56+i)
            for j in range(268):
                u=grit.uniform(-.704,.67)
                v=grit.uniform(-.416,-.251)
                p.hair([R(u,v),R(u+.047,v+.056)],grit.choice([37,185]),grit.uniform(.32,.78))
            for u in [-.655,-.568,.568,.655]:
                p.fill([R(*q) for q in oval(u,-.395,.019,.019,n=9)],142,28,1.15)
            for u in [-.31,.24]:
                p.fill([R(*q) for q in roundrect(u,-.476,u+.079,-.218,.011)],56,30,1.37)
                p.line([R(u+.02,-.465),R(u+.02,-.221)],110,1)
        # Set-back rain hood, vents and two little roof boxes
        for a,b,d,top in [(.33,17.676,.188,3.209),(2.54,3.37,.31,3.278),
                          (7.21,10.92,.256,3.35),(14.48,15.26,.31,3.278)]:
            S,R=side(d),rear(a)
            if face=='both' and a==.33:
                # A single curved lid rolls back from the corner.
                def hood(h):
                    return [S(b,h)]+[page.pt(x-1.5+d+.112*(1-cos(theta)),y+h,
                                             z0+a+.112*(1-sin(theta)))
                                      for theta in np.linspace(0,pi/2,15)]+[R(1.5-d,h)]
                p.fill(hood(2.96)+hood(top)[::-1],142)
                p.hair(hood(top),37)
                p.hair(hood(top-.021),165)
                for j in [1,5]:
                    p.hair(hood(top-.04-.013*j),45,.42)
                continue
            if face!='side':
                p.fill([R(*q) for q in roundrect(-1.5+d,2.95,1.5-d,top,.055)],111,32,1.64)
                p.line([R(d-1.409,top-.019),R(1.4-d,top-.019)],173,1.2)
            if face!='rear':
                p.fill([S(*q) for q in roundrect(a,2.976,b,top,.052)],163,44,1.7)
                p.line([S(a+.058,top-.024),S(b-.055,top-.024)],179,1.47)
                if top==3.35:
                    for u in [a+.312,b-1.02]:
                        for j in range(4):
                            v=3.151+j*.042
                            p.line([S(u,v),S(u+.69,v)],49,1.32)
        if face!='side':
            transfer(p,end(face=="both"),rect(-1.52,-.23,1.52,3.14),rear(0),[(1,1),(4,4),(7,7)][i])
        if face!='rear':
            transfer(p,flank(i,face=="both"),rect(0,-.21,18,3.1),side(0),
                     ['perspective',(22,4),(42,7)][i] if count>1 else (1,1))
        if face=='both':
            turn_end(p,page.pt,x,y,z0)
        if i>0:
            # Distant ink loses contrast to rain, most at the head of the train.
            u=int(side(0)(18,0)[0])
            v=int(side(0)(0,0)[0])
            if 0<=u<v<=p.w:
                far=p.g[:,u:v]
                fog=np.linspace(.52,.31,v-u) if i==2 else np.linspace(.30,.04,v-u)
                far[:]=byte(far*(1-fog)+131*fog*(p.a[:,u:v]/255))
    if platform_mask is not None:
        p.a=cv.multiply(p.a,255-platform_mask,scale=1/255)
    return layer(p)

def show(a,grey=255):
    return a.over(np.full_like(a.matte,grey))

def train_sheet(t):
    x,y,z=scene.at('train',t)
    straight=Page(lambda X,Y,Z:(1880-(Z-z)*102,377-(Y-y)*102),1920,480)
    back=Page(lambda X,Y,Z:(324+(X-x)*179,648-(Y-y)*179),658,810)
    oblique=Page(lambda X,Y,Z:(945+161*((X-x)*.85-(Z-z)*.48)/(1+.05*(Z-z)+.031*(X-x)),
                  405-162*(Y-1.36)/(1+.05*(Z-z)+.031*(X-x))),1262,810)
    return np.vstack([show(train(straight,t,count=1,face='side')),
                      np.hstack([show(train(back,t,count=1,face='rear')),show(train(oblique,t,count=1))])])


def paving(page):
    p=page.pencil(624)
    pt=page.pt
    def path(y,points):
        return [pt(x,y,z) for x,z in points]
    def floor(points):
        return path(0,points)
    # Rough grass beyond the track. The light dies before the tree line.
    p.fill(path(-.76,rect(7.94,41.7,70,294)),74)
    r=p.r
    for j in range(3500):
        x,z=r.uniform(8,18),r.uniform(44,95)
        a,b=pt(x,-.76,z)
        if a>page.w+40:continue
        h=r.uniform(.07,.42)
        p.hair([(a,b),pt(x+.019,h*.49-.76,z),pt(x+r.uniform(-.13,.2),h-.76,z)],
               r.choice([39,52,103,128]),r.uniform(.25,.8))
    # Stone bed and cut sleepers. Chips have one fractured white lip.
    p.fill(path(-.76,rect(4.75,41.7,8.31,348)),59)
    r=p.r
    for j in range(3600):
        x,z=r.uniform(5,10),r.uniform(43,55)
        a,b=pt(x,-.76,z)
        if a>page.w+20 or b>page.h+20:continue
        w=r.uniform(12,69)/(z-39)
        q=[(a+cos(t)*w*r.uniform(.7,1.2),b+sin(t)*w*r.uniform(.39,.8))
           for t in np.arange(0,6.28,1.19)]
        p.fill(q,r.randrange(67,150),37,.85)
        p.hair(q[3:6],187,.78)
    for z in range(44,115,2):
        p.fill(path(-.737,rect(5.45,z,7.85,z+.25)),88,31,1.7)
        for d in [.014,.09,.165,.2]:
            p.hair(path(-.732,[(5.51,z+d),(7.785,z+d)]),143,.61)
        for x in [5.92,7.38]:
            p.fill(path(-.712,rect(x-.159,z,x+.159,z+.216)),48)
            for dx in [-.11,.11]:
                u,v=pt(x+dx,-.682,z+.11)
                a=26/(z-39)
                p.fill(oval(u,v,a,a*.73,n=8),137,44,1)
                p.hair(oval(u,v-1,a,a*.47,3,6,8),223)
    for x in [7.38,5.92]:
        def run(dx,y):
            return path(y,[(x+dx,42),(x+dx,310)])
        p.fill(run(-.067,-.735)+run(.041,-.61)[::-1],54,26,1)
        p.fill(run(-.042,-.648)+run(.042,-.61)[::-1],106,33,1.1)
        p.fill(path(-.61,rect(x-.04,42,x+.04,310)),189,44,1.85)
        p.line(run(.023,-.61),250,2.4)
        p.line(run(-.04,-.628),161,1.2)
        p.line(run(-.046,-.713),107,1.45)
    # From this platform the lip hides the vertical drop and most of the wheels.
    deck=floor(rect(-2.2,41.6,5,115))
    mask=np.zeros_like(p.a)
    cv.fillPoly(mask,[np.int32(np.array(deck)*16)],255,cv.LINE_AA,4)
    p.fill(deck,92)
    # Thin, flat pools share the direction of the slab joints. Leave
    # untouched lanes of paving between them.
    for a,b,length in [(188,886,125),(340,808,108),(736,719,123),
                       (813,965,181),(617,894,77),(1228,1010,163),
                       (498,1049,149),(297,664,69),(511,597,44)]:
        for j in range(3):
            u=a+r.gauss(0,length*.19)
            v=b+r.gauss(0,8)
            span=length*r.uniform(.37,1.02)
            pts=[(u+span*cos(t)+r.gauss(0,5),
                  v+span*(.053*sin(t)-.036*cos(t))+r.gauss(0,1.75))
                 for t in np.arange(0,2*pi,.17)]
            p.fill(pts,r.choice([79,83,105,108]))
    # Save an uninterrupted mid-grey lane between the reflections and
    # short marks under the bench. Only the foreground gets long strokes.
    for x,y,n in [(58,942,54),(474,839,38),(727,1030,61),(1156,978,32)]:
        scuffs(p,r,x,y,n,113,32,35)
    p.fill(floor(rect(4.7,41.6,5,115)),149)
    for z in range(45,115,3):
        n=1.76*min(1,11/(z-39))+.21
        for x,X in [(-2.2,-.46),(-.43,1.41),(1.41,3.77),(3.77,5)]:
            p.line(floor([(x,z),((x+X)/2,z+r.uniform(-.009,.009)),(X,z)]),r.randint(39,71),n)
            if z<61:
                p.line(floor([(x,z-.027),(X,z-.017)]),153,n*.61)
    p.line(floor([(4.7,41.6),(4.7,115)]),83,1.35)
    p.fill(floor(rect(4.2,41.6,4.35,115)),178,70,1)
    p.line(floor([(4.211,41.6),(4.211,115)]),202,1.3)
    for i in range(280):
        x,z=r.uniform(4.2,4.35),r.uniform(42,54)
        p.hair(floor([(x,z),(x+.02,z+.014)]),101,r.random()*.53)
    p.fill(floor(rect(4.969,41.6,5,115)),75)
    for x,g,b in [(4.957,228,2.6),(4.971,173,1.6),(4.991,88,2.7),(5,39,2.4)]:
        p.line(floor([(x,41.6),(x,115)]),g,b)
    for j in range(190):
        z=r.uniform(42,52)
        p.hair(floor([(4.922,z),(4.969,z+.021),(4.99,z+.019)]),r.choice([68,255]),.79)
    for z in np.arange(42.0,60,1.5):
        p.line(floor([(4.7,z),(4.952,z),(4.997,z-.014)]),51,1.84)
        p.line(floor([(4.74,z-.012),(4.954,z-.013)]),216,1.23)
    p.line(floor([(-2.2,44),(-2.2,115)]),45,1.8)
    # shallow water, open contours
    for a,b,w,h in [(821,986,234,38),(221,786,174,19)]:
        for j in range(8):
            t=r.uniform(0,6)
            q=[(a+w*cos(u)+r.gauss(0,4),b+h*sin(u)+3*sin(u*13)+r.gauss(0,.6))
               for u in np.arange(t,t+r.uniform(.15,1.1),.018)]
            p.hair(q,56,.74)
            p.hair([(x,y+1.68) for x,y in q],206,.71)
    # Overlapping flat strokes in patches, with a change of direction at joints.
    for i in range(584):
        a,b=r.uniform(0,page.w),r.uniform(651,page.h)
        if not mask[int(b),int(a)]:continue
        for k in range(r.randint(2,8)):
            u=a+r.gauss(0,9)
            v=b+k*1.94
            L=r.uniform(10,53)
            p.hair([(u,v),(u+.49*L,v+r.uniform(-1,.6)),(u+L,v-r.uniform(0,3.3))],28,r.uniform(.06,.34))

    return layer(p),mask


def bench(page,nib=1):
    p=page.pencil(78,nib=nib)
    pt=page.pt
    r=p.r
    def grain(f,a,b,c,d,n):
        for i in range(n):
            u=r.uniform(a,b)
            v=r.uniform(c,d)
            X=min(u+r.uniform(.04,.74),b)
            p.hair([f(u,v),f((u+X)*.5,v+r.uniform(-.006,.006)),f(X,v+.002)],
                    r.choice([39,61,191,244]),r.uniform(.27,.93))
    def peg(f,u,v):
        for radius,g in [(.016,34),(.011,159),(.006,76)]:
            p.fill([f(*q) for q in oval(u,v,radius,radius,n=16)],g)
        p.hair([f(*q) for q in oval(u,v,.012,.012,.29,2.3,n=7)],251)
    def drop(a,b,w,h):
        p.fill([(a-w,b),(a-.33*w,b+.34*h),(a-.3*w,b+.88*h),(a,b+h),
                (a+.37*w,b+.87*h),(a+.3*w,b+.4*h),(a+w,b)],155,45,.87)
        p.hair([(a+.18*w,b+.94*h),(a+.22*w,b+.72*h)],253)
    for z in [47.18,45.15]:
        p.fill([pt(x,y,z) for x,y in rect(1.4,0,1.80,.393)],81,34,2)
        p.fill([pt(1.8,y,t) for t,y in rect(z,0,z+.07,.39)],52,26,1.75)
        p.line([pt(1.79,.01,z),pt(1.79,.347,z)],174,1.24)
        for i in range(52):
            x=r.uniform(1.42,1.79)
            p.hair([pt(x,.365,z),pt(x+r.uniform(-.011,.01),r.random()*.26,z)],r.choice([32,169]),.46)
        for x in [1.442,1.749]:
            peg(lambda x,y:pt(x,y,z),x,.314)
            peg(lambda x,y:pt(x,y,z),x,.056)
        # Bent cleat laps the back of the trestle and takes the seat from below
        p.fill([pt(1.301-.154*(y-.38),y,t) for t,y in rect(z,.35,z+.074,.846)],57,26,1.7)
        cleat=[(1.30,.38),(1.227,.845),(1.301,.845),(1.381,.376),
               (1.491,.376),(1.491,.295),(1.333,.295),(1.308,.318)]
        p.fill([pt(x,y,z) for x,y in cleat],109,35,1.92)
        peg(lambda x,y:pt(x,y,z),1.436,.331)
    for h,x in [(.55,1.37),(.74,1.34)]:
        f=lambda t,y:pt(x-.158*(y-h),y,t)
        p.fill([pt(a-.158*(y-h),y,45) for a,y in rect(x-.052,h,x,h+.11)],86,27,1.8)
        p.fill([f(*q) for q in rect(45,h,47.4,h+.11)],146,33,1.89)
        grain(f,45,47.4,h+.01,h+.105,59)
        p.fill([pt(a-.017,h+.11,t) for a,t in rect(x-.052,45,x,47.4)],211,43,1.33)
        p.line([f(45,h+.107),f(47.37,h+.107)],250,1.51)
        for z in [45.186,47.216]:
            for d in [.025,.082]:peg(f,z,h+d)
        drop(*f(45.85,h),2.7,7.4)
    for j in range(3):
        x=1.38+j*.158
        X=x+.153
        top=lambda z,a:pt(a,.45,z)
        p.fill([pt(X,y,t) for t,y in rect(45,.38,47.4,.45)],78,32,1.56)
        p.fill([pt(a,y,45) for a,y in rect(x,.38,X,.45)],122,31,1.54)
        for k in range(3):
            p.hair([pt(a,b,45) for a,b in oval(x+.08,.378,.035+.019*k,.019+.009*k,.19,2.95,14)],62,.84)
        p.fill([top(*q) for q in rect(45,x,47.4,X)],172+j*12,40,1.48)
        grain(top,45,47.4,x+.005,X-.003,45)
        p.line([top(45,x+.007),top(47.38,x+.007)],249,1.6)
        p.line([top(45,x+.014),top(45,X)],252,1.41)
        for z in [45.185,47.21]:
            peg(top,z,x+.07)
        drop(*pt(x+r.uniform(.03,.135),.38,45),3,r.uniform(4,10))
    return layer(p)

LAMP_Z=range(46,115,12)
def lamps(page,positions=LAMP_Z,nib=1):
    p=page.pencil(168,nib=nib)
    pt=page.pt
    for z in reversed(positions):
        if pt(-1.71,3.3,z)[0]<-65:continue
        def front(x,y):
            return pt(-2.05+x,y,z-.06)
        def post(a,b,h,H):
            p.fill([front(*q) for q in rect(a,h,b,H)],81,30,1.39)
            p.fill([pt(-2.05+b,y,t) for t,y in rect(z-.06,h,z+.06,H)],127,37,1.37)
            p.line([front(b-.016,h),front(b-.016,H)],218,1.32)
        post(-.059,.059,0,3.424)
        post(-.11,.11,0,.075)
        p.fill([pt(x,0,t) for x,t in rect(-2.16,z-.06,-1.94,z+.06)],65,30,1.27)
        p.line([front(-.125,.006),front(.12,.006)],28,2.14)
        # box section with the luminous underside recessed behind a folded lip
        def head(x,y):
            return pt(-2.05+x,y,z-.2)
        p.fill([head(*q) for q in rect(-.18,3.317,.2,3.55)],117,27,1.57)
        p.fill([pt(-1.85,y,t) for t,y in rect(z-.2,3.317,z+.2,3.55)],76,28,1.47)
        p.line([head(-.149,3.537),head(.194,3.537)],218,1.25)
        p.fill([pt(x,3.317,t) for x,t in rect(-2.23,z-.2,-1.85,z+.2)],211,29,1.45)
        p.fill([pt(x,3.306,t) for x,t in rect(-2.19,z-.165,-1.883,z+.164)],255,62,1.16)
        p.line([pt(-1.856,3.32,z-.198),pt(-1.857,3.32,z+.195)],29,1.28)
        p.line([head(-.17,3.318),head(.189,3.318)],252,1.51)
        if nib==1:
            p.line([head(-.122,3.306),head(.172,3.306)],255,3.41)
        for x,h in [(-.142,3.271),(.164,3.249)]:
            p.fill([head(x-.012,3.316),head(x-.002,h+.014),head(x-.005,h),
                    head(x,h-.006),head(x+.005,h),head(x+.002,h+.016),
                    head(x+.012,3.316)],232,64,.76)
    return layer(p)


def light(page,t,layers,deck):
    h,w=page.h,page.w
    y,x=np.indices((h,w),dtype='f')
    rng=np.random.default_rng(472)
    f=lambda u,v:field(rng,h,w,u,v)
    def spot(a,b,s,r):
        return np.exp(-((x-a)/s)**2-((y-b)/r)**2)
    pt=page.pt
    # Horizontal skips in all reflected images share the same broken water surface.
    ripple=f(31,2)*.59+f(7,1)*.47+f(78,4)*.4
    water=deck.astype('f')/255
    for name in ['train','lamps','bench']:
        water*=1-layers[name].matte.astype('f')/255
    ground=np.zeros_like(deck)
    glow=np.zeros_like(x)
    dark=np.zeros_like(x)
    flicker=f(52,8)*2.26
    def skips(X,Y,s,seed,power,post=False):
        # Mirror the source, then pick out separate shelves of water. Width,
        # pressure and lift belong to a group of two to six pencil pulls.
        pen=random.Random(seed)
        for group in range(94 if post else 45):
            q=pen.uniform(.04,5.6) if post else pen.uniform(-1.06,.94)
            u=X+pen.gauss(.04,.086)*s
            v=Y+s*q
            span=s*pen.uniform(.112,.39)
            weight=power*pen.uniform(.52,1.)
            if not post and abs(q)>.64:weight*=.41
            if post and group%3==0:span*=1.58
            for j in range(pen.randint(2,6)):
                x0=u-s*pen.uniform(.008,.086)
                y0=v+j*max(.71,s*.013)
                width=span*pen.uniform(.47,1.3)
                pts=[(x0-width,y0+.011*s),(x0-width*.31,y0+pen.gauss(0,.006*s)),
                     (x0+width*.39,y0),(x0+width*.73,y0-.009*s)]
                cv.polylines(ground,[np.int32(np.array(pts)*16)],False,
                             round(255*weight*pen.uniform(.73,1)),2 if j==1 else 1,cv.LINE_AA,4)
    for j,z in enumerate(LAMP_Z):
        a,b=pt(-2.01,3.31,z)
        X,Y=pt(-2.02,0,z)
        s=1720/(z-39.4)
        glow+=.54*spot(a,b,s*.219,s*.167)
        if a<0:continue
        skips(X+8,Y,s,251+j,.97,True)
        # Dark reflection of the lamp post, interrupted by ripples.
        pen=random.Random(173+j)
        for k in range(27):
            u=X+pen.gauss(0,s*.022)
            v=Y+pen.uniform(0,1.9)*s
            d=pen.uniform(.017,.105)*s
            cv.line(dark,(round(u-d),round(v)),(round(u+d),round(v)),
                    pen.uniform(.14,.39),1+int(k%3==0))
    glow*=1-.84*layers['lamps'].matte.astype('f')/255
    tx,ty,tz=scene.at('train',t)
    if layers["train"].matte.any():
        for m in range(3):
            for i,(z,power) in enumerate(zip([1.2,2.9,7.4,9.3,14.2,16],WINDOWS[m])):
                Z=tz+z+18.4*m
                X,Y=pt(tx-1.5,-1.32,Z)
                # The sill cuts the middle pair off at the platform edge.
                bounce=.87 if z<5 else .23 if z<10 else .54
                skips(X,Y,1245/(Z-39.4),601+6*m+i,power*bounce)
    # Bench shadow, foot occlusion and a broken inverted image
    a,b=pt(1.61,0,45.15)
    # Drag the shadow left from two feet. Low pressure between them,
    # a second pencil pass just where the wet boards meet the ground.
    shade=np.zeros((h,w),np.uint8)
    r=random.Random(96)
    for z in [45.15,47.18]:
        left,top=pt(1.40,0,z)
        right,bottom=pt(1.80,0,z)
        for i in range(122):
            f=r.random()
            X=left+(right-left)*f
            Y=top+(bottom-top)*f+r.uniform(-2,2)
            l=r.uniform(78,207)
            q=np.array([(X,Y),(X-l*.49,Y-14+r.gauss(0,5)),(X-l,Y-36+r.gauss(0,10))])
            cv.polylines(shade,[np.int32(q*16)],False,r.randrange(57,122),1,cv.LINE_AA,4)
        for j in range(8):
            cv.line(shade,(round(left)+r.randrange(-8,8),round(top+j*.62)),
                    (round(right)+r.randrange(-8,8),round(bottom+j*.62)),112,1,cv.LINE_AA)
    dark+=shade.astype('f')/255
    image=layers['bench'].matte
    echo=cv.remap(image,x+6*ripple,2*b-y+3*flicker,cv.INTER_LINEAR).astype('f')/255
    dark+=echo*.27*np.exp(-np.maximum(0,y-b)/159)
    # The ripple pattern belongs to the wet paving. Reflections cannot
    # brighten the pale kerb or light up the track.
    ground=cv.remap(ground,x+3.4*ripple,y+.26*flicker,cv.INTER_LINEAR)
    exposed=water*(layers["platform"].marks<143)
    signed=glow+exposed*(ground.astype("f")/255)-water*dark
    grey=np.where(signed>0,np.where(glow>.001,255,201),20)
    return Layer(byte(grey),byte(abs(signed)*255))

def rain(page,t,layers,deck,near):
    h,w=page.h,page.w
    p=page.pencil(345 if near else 11)
    r=p.r
    # Each streak has its own fixed length and fall speed. Drift down and left.
    m=np.zeros_like(p.a)
    for j in range(2350 if near else 16500):
        L=r.uniform(13,54) if near else r.uniform(4,24)
        L*=r.uniform(.45,1.17)
        dy=(t-9.3)*L*28
        slope=r.gauss(.276,.043)
        x=(r.uniform(-80,w+80)-slope*dy)%(w+160)-80
        y=(r.uniform(-70,h+70)+dy)%(h+140)-70
        v=r.uniform(24,127) if near else r.uniform(28,101)
        v*=1-.42*max(0,min(1,(y-431)/138))
        # A quieter interval along the run. Keep a few close drops.
        if near and j%5:
            margin=min(x-680,1280-x,y-270,1055-y)
            v*=1-(.68 if j%3 else .46)*max(0,min(1,margin/118))
        pts=[(round((x-slope*L*u)*16),round((y+L*u)*16)) for u in [0,.22,.74,1]]
        for i,k in enumerate([.54,1,.42]):
            cv.line(m,pts[i],pts[i+1],round(v*k),1,cv.LINE_AA,4)
    p.g[:]=255
    p.a=m
    if not near:
        p.a[layers['station'].matte>128]=byte(p.a[layers['station'].matte>128]*.64)
        for name in ['train','bench','lamps']:
            p.a=cv.multiply(p.a,255-layers[name].matte,scale=1/255)
        p.a=cv.multiply(p.a,255-deck,scale=1/255)
        return layer(p)
    # Open ellipses and the speck of white where a drop hits
    water=deck.copy()
    for name in ['train','bench','lamps']:
        water=cv.multiply(water,255-layers[name].matte,scale=1/255)
    alpha=np.zeros_like(m)
    for j in range(1670):
        r=random.Random(36282+j)
        x=r.randrange(w)
        y=r.randrange(512,h)
        scale=(y-469)/600
        phase=(r.random()+(t-9.3)*r.uniform(1.6,4))%1
        if not water[y,x]:continue
        size=scale*r.uniform(3,16)
        if j%17==0:
            size*=2.46
            for k in [1,.65]:
                l=size*(phase+.33)*k
                a=r.uniform(-pi,pi)
                q=oval(x,y,l,l*scale*.207,a,a+r.uniform(3.4,6.1),26)
                cv.polylines(alpha,[np.int32(np.array(q)*16)],False,int(172*(1-phase**2)),1,cv.LINE_AA,4)
        if phase<.37:
            for i in range(3):
                u=r.uniform(-1,1)
                a,b=int(x+size*.32*u),int(y-r.random()*size*.34)
                cv.line(alpha,(a,b),(a+round(size*.19*u),b-round(size*r.uniform(.05,.31))),
                        r.randint(82,192),1,cv.LINE_AA)
        cv.line(alpha,(x,y),(x+int(size),y-1),r.randrange(32,126),1,cv.LINE_AA)
    p.a=np.maximum(m,cv.multiply(alpha,water,scale=1/255))
    result=layer(p)
    result.streaks=m
    return result

def draw_layers(cam,t):
    """Back-to-front mapping of layer names to grey raster marks and coverage.
    cam can supply eye, right, up, forward, k by key or attribute. Shot 05 only.
    """
    page=Page(cam)
    layers=OrderedDict(sky=sky(page),station=station(page))
    layers['platform'],deck=paving(page)
    layers['train']=train(page,t,deck)
    layers['lamps']=lamps(page)
    layers['bench']=bench(page)
    layers['light']=light(page,t,layers,deck)
    for name in ['rain-back','rain-front']:
        layers[name]=rain(page,t,layers,deck,name=='rain-front')
    front=layers.pop('rain-front')
    hero=person(t,cam)
    layers['eli-light']=eli_light(page,t,hero)
    # Put impacts in the back rain, so the same exported layers work either way.
    impact=np.maximum(0,front.matte.astype('f')-front.streaks)
    opacity=byte(impact*255/np.maximum(1,255-front.streaks)+.5)
    back=layers['rain-back']
    back.matte=np.maximum(back.matte,opacity)
    layers['rain-front']=Layer(front.marks,front.streaks)
    layers.hero=hero
    return layers

def compose(layers,person=None):
    im=np.full((H,W),255,np.uint8)
    for name,cel in layers.items():
        if name=='eli-light':
            if person is None:continue
            im=person.over(im)
        im=cel.over(im)
    return im

def small(im,width):
    return cv.resize(im,(width,round(im.shape[0]*width/im.shape[1])),interpolation=cv.INTER_AREA)

def proof():
    t=9.3
    layers=draw_layers(camera(t),t)
    (ROOT/'layers').mkdir(exist_ok=True)
    for name,cel in layers.items():
        save('layers/'+name+'.png',cel.png())
    im=compose(layers)
    save('still.png',im)
    hero=layers.hero
    with_hero=compose(layers,hero)
    save('still-with-eli.png',with_hero)
    save('mini.png',np.vstack([small(im,480),small(with_hero,480)]))
    details=np.vstack([im[562:937,345:825],im[256:631,90:570],im[880:,1440:]])
    save('crops.png',np.hstack([cv.resize(with_hero[442:917,850:1150],(600,950)),im[41:991,1440:],details]))
    save('tone.png',np.hstack([im[y:y+400,x:x+400] for x,y in [
        (1070,493),(1520,158),(1302,62),(108,216),(274,680)]]))
    return layers


def person(t,cam=None):
    """Project joints and replay the character exposure, matching shot 05 person()."""
    from characters import draw_parts,hem_lifts,raster
    from space import norm,V
    a=scene.actors['eli']
    j=a.body(t)
    v=View(*scene.camera(scene.shot(t),t),W,H)
    if cam is not None:
        v.eye,v.r,v.u,v.f,v.k=Page(cam).axes
    hip=j['hip']
    back=norm(v.eye-hip)
    right=norm(np.cross(back,V(0,1,0)))
    down=np.cross(back,right)
    x,y,z=v.pt(hip)
    ppm=v.k/z
    Q={k:q for k,q in j.items() if isinstance(q,np.ndarray)}
    joints=['hip','neck','head']+[name+s for name in
            ('sh','el','hand','hip','knee','ank','toe','heel') for s in 'LR']
    for name in joints:
        u,b,_=v.pt(j[name])
        Q[name]=right*(u-x)/ppm+down*(b-y)/ppm+back*np.dot(j[name]-hip,back)
    def ease(start,stop):
        f=np.clip((t-start)/(stop-start),0,1)
        return float(f*f*(3-2*f))
    hands={'L':.15+.75*ease(9.6,10.6),'R':.15+.85*ease(9.5,9.95)}
    near=[a.body(max(a.t0,t+k/24)) for k in range(-7,8)]
    start=max(a.t0,t-1.5)
    speed=lambda t:min(1,a.speed(t)/4.4)*.75
    lift,velocity=speed(start),0.
    for q in np.arange(start,t,1/96):
        velocity+=((speed(q)-lift)*95-velocity*9)/96
        lift+=velocity/96
    parts=draw_parts(Q,back,'eli',hands=hands,cloth=float(np.clip(lift,0,1)),
                     lifts=hem_lifts(near,24)[7])
    w,h=int(ppm*2.4),int(ppm*2.6)
    ox,oy=int(x)-w//2,int(y)-int(ppm*1.25)
    origin=np.array([x-ox,y-oy])
    big=max(1,round(420/ppm))
    im=raster(parts,w*big,h*big,origin*big,ppm*big)
    mask=np.zeros((3*h,3*w),np.uint8)
    def cover(q):
        m=np.zeros_like(mask)
        cv.fillPoly(m,[np.rint((np.asarray(q)*ppm+origin)*3).astype('int32')],255)
        return m
    labels=np.zeros_like(mask)
    names=['']
    for group in parts:
        names.append(group.name)
        for stroke in group.marks:
            if stroke.fill is None:continue
            path=cover(stroke.xy)
            if stroke.clip is not None:path&=cover(stroke.clip)
            mask|=path
            labels[path>0]=len(names)-1
    cel=Layer(np.full((H,W),255,np.uint8),np.zeros((H,W),np.uint8))
    for dest,source in [(cel.marks,im),(cel.matte,mask)]:
        x0,y0,x1,y1=max(0,ox),max(0,oy),min(W,ox+w),min(H,oy+h)
        dest[y0:y1,x0:x1]=cv.resize(np.asarray(source),(w,h),interpolation=cv.INTER_AREA)[
                            y0-oy:y1-oy,x0-ox:x1-ox]
    cel.fine=labels
    cel.parts=labels[1::3,1::3]
    cel.names=names
    cel.box=(ox,oy,w,h)
    cel.joints={n:np.array(v.pt(j[n])[:2])-(ox,oy) for n in joints}
    cel.ppm=ppm
    return cel



def eli_light(page,t,hero):
    """One overlay between the unchanged character exposure and foreground rain.
    Sketch in joint-relative metres. Visible cloth pieces act as friskets.
    """
    from characters import curve
    originX,originY,w,h=hero.box
    # Work on the same three samples per axis as the exposure matte.
    # Crop the working area, retaining room for airborne droplets.
    aa=3
    left,top,cw,ch=cv.boundingRect(hero.parts)
    pad=int(hero.ppm*.18)
    left,top,right_edge,base=max(0,left-pad),max(0,top-pad),min(w,left+cw+pad),min(h,top+ch+pad)
    cw,ch=right_edge-left,base-top
    originX+=left
    originY+=top
    lab=hero.fine[top*aa:base*aa,left*aa:right_edge*aa]
    h,w=lab.shape
    s=hero.ppm*aa
    J={name:(a-(left,top))*aa for name,a in hero.joints.items()}
    r=random.Random(778)
    y,x=np.indices((h,w),dtype='f')
    def piece(*names):
        return np.array([name.startswith(names) for name in hero.names])[lab]
    body=piece('coat')
    cloth=piece('coat','collar','sleeve','cuff')
    leg=piece('trousers')
    shoes=piece('shoes','tread')
    bag=piece('bag','strap')
    actor=lab!=0
    shoulder=(J['shL']+J['shR'])/2
    axis=J['hip']-shoulder
    down=axis/np.linalg.norm(axis)
    right=np.array([down[1],-down[0]])
    u=((x-shoulder[0])*right[0]+(y-shoulder[1])*right[1])/s
    v=((x-shoulder[0])*down[0]+(y-shoulder[1])*down[1])/s
    def trace(pts,pos=shoulder,dx=right,dy=down):
        return pos+s*np.array(pts)@np.array([dx,dy])
    def block(points):
        mask=np.zeros_like(lab)
        cv.fillPoly(mask,[np.int32(curve(points,True,.54)*16)],255,cv.LINE_AA,4)
        return mask.astype('f')/255
    # A single broad fold, curling into the vent, and the return below the collar.
    fold=block(trace([(-.26,-.06),(-.15,-.04),(-.088,.04),(.033,.17),
        (.06,.27),(.018,.43),(.084,.77),(.01,.61),(.046,.93),(-.27,1.05)]))
    collar=block(trace([(-.16,-.08),(.144,-.073),(.112,-.035),
                        (.045,-.004),(-.074,.015),(-.168,.059)]))
    density=np.zeros_like(v)
    density[actor]=.081
    density[cloth]=.033
    # The collar interrupts the broad shape instead of doubling its density.
    fold=cv.GaussianBlur(fold,(0,0),s*.006)
    density+=body*(.089*fold+.139*collar-.069*collar*fold+.016)
    fingers=piece("hand","skin tone.hand","rest.","grip.")
    density[fingers]=.22
    density[bag]=.25
    density[shoes]=.35
    density[leg]=.222
    for side in 'LR':
        sh,el=J['sh'+side],J['el'+side]
        d=el-sh
        d=d/max(1,np.linalg.norm(d))
        cross=np.array([-d[1],d[0]])*(1 if side=='R' else -1)
        sleeve=piece('sleeve.'+side,'cuff.'+side)
        underside=block(trace([(-.02,-.046),(.067,.05),(.15,.21),
                       (.057,.34),(-.028,.297),(.002,.19),(-.036,.111)],sh,cross,d))
        density+=sleeve*(.017+underside*.116)
        density+=body*block(trace([(-.025,.06),(.044,.113),(.138,.16),(.12,.36),
                                    (.003,.22)],sh,cross,d))*.083
        # Rain hits the shoulder cap first.
        d2=((x-sh[0])/(s*.164))**2+((y-sh[1])/(s*.062))**2
        density+=cloth*np.exp(-d2)*.125
    # Damp uneven band follows the actual hem. Reserve a V at the moving vent.
    hem=np.max(np.where(body,y,0),axis=0)
    to_edge=(hem-y)/s
    density+=body*(v>.59)*np.clip(1-to_edge*15+.12*np.sin(u*132),0,1)*.191
    density+=body*block(trace([(-.02,.66),(.043,.757),(.099,.962),(.036,.991)]))*.16
    pose=scene.actors['eli'].body(t)
    for side,sign in [('R',1),('L',-1)]:
        depth=sign*(pose['ankR'][2]-pose['ankL'][2])
        density+=piece('trousers.'+side,'tread.'+side,'shoes.'+side)*.188*np.clip(.5+depth*2,0,1)
    # Keep a single readable half-tone over the foreshortened ankle.
    # Reduce the upper shoe shadow where it passes under the cuff.
    ankle=J["ankR"]
    link=piece("shoes.R") & (np.abs(y-ankle[1])<.075*s)
    density[link]=np.minimum(density[link],.376)
    density+=leg*np.exp(-np.square((v-.895)/.082))*.18
    # Directional pencil lifts in the shadow only. The rest of the coat can breathe.
    pencil=Pencil(w,h,821,base=255)
    for a,b,dx,dy,n in [(-.171,.155,.07,-.104,19),(-.13,.43,.058,-.158,12),
                          (-.147,.843,.032,-.119,17),(.078,.874,.041,-.071,7)]:
        for i in range(n):
            X=a+i*.007
            Y=b+r.uniform(-.021,.021)
            pencil.hair(trace([(X,Y),(X+dx*.4,Y+dy*.45),(X+dx,Y+dy*r.uniform(.66,1.14))]),
                        34,r.uniform(.24,.74),screen=True)
    density+=(255-pencil.g).astype('f')/255*body*.51
    # Lay the dark side of the contour back over the silhouette, lifting toward
    # the window and dropping extra weight below the sleeve, satchel and shoes.
    def blur(m,sigma):
        return cv.GaussianBlur(m.astype('f'),(0,0),sigma)
    def normals(mask):
        b=blur(mask,max(1.18*aa,.009*s))
        dy,dx=np.gradient(b)
        return -dx*aa,-dy*aa,b
    nx,ny,_=normals(actor)
    dist=cv.distanceTransform(actor.astype('uint8'),cv.DIST_L2,5)
    external=cv.distanceTransform((~actor).astype('uint8'),cv.DIST_L2,5)
    dist=(dist+(dist>0))/aa
    external=(external+(external>0))/aa
    lit=np.clip(5*(nx-.56*ny),0,1)
    wobble=.19*np.sin(v*45)+.13*np.sin(u*93+v*138)+.07*np.cos(u*411)
    pressure=(.56+1.44*np.maximum(ny*5,0)+.37*shoes+wobble)*hero.ppm/237
    contour=np.clip(pressure+.73-(external+dist)*.83,0,1)*(1-lit*.94)
    density=np.maximum(density,.87*contour)
    # The reaching fingers travel across lit glass. Keep their dark tips.
    finger_edge=blur(fingers,1.12*aa)*np.clip(2.66-dist-external,0,1)
    density=np.maximum(density,1.03*finger_edge)
    for mat in [bag,piece('collar'),shoes,piece('sleeve.R'),body]:
        _,dy,base=normals(mat)
        density=np.maximum(density,np.clip(3.7*dy,0,.76)*actor*(base>.31))
    # The right side takes a thin, intermittent white rim.
    rim=np.clip(lit*1.22,0,1)*np.clip(1.16-np.abs(dist-external)/(.018*hero.ppm),0,1)
    rim*=np.clip(.69+.18*np.sin(33*v-9*u)+wobble,.2,1)
    rim*=np.where(leg|shoes,.42,1.)
    rim*=np.clip(1-1.92*blur(fingers,1.21*aa),.09,1.)
    rim*=np.where(actor,1.,.24)
    rim*=np.where((v<-.146)&(u<0),.38,1.)
    # Let a few thin lines vanish into genuine paper white on the train side.
    rim+=np.clip((nx-0.092)*10,0,1)*cloth*np.clip(1.5-dist*.6,0,1)*(1-rim)
    ink=byte((31*density*(1-rim)+255*rim)/np.maximum(.0001,density*(1-rim)+rim))
    alpha=byte((density*(1-rim)+rim)*255)
    # A few water beads release along the edge of the fabric and the lifted heel.
    drops=np.zeros_like(lab)
    def glint(a,b,length):
        cv.line(drops,(int(a),int(b)),(int(a-.24*length),int(b+length)),226,aa-1,cv.LINE_AA)
    for side,cap in [('L',[(-.059,.62,.012)]),
                     ('R',[(-.046,.16,.013),(.024,.48,.008)])]:
        for offset,lift,length in cap:
            a=int(J['sh'+side][0]+offset*s)
            top=np.flatnonzero(cloth[:,a])
            if not top.size:continue
            q=(lift+(t-9.3)*4.7)%1
            glint(a,top[0]-q*s*.044,s*length)
    for index,side in enumerate('LR'):
        r=random.Random(614+index)
        if pose['planted'+side]:continue
        if side=='R':continue  # leave a clean gap under the trailing shoe in overlap
        pos=J['heel'+side]
        for k in range(5):
            a,b=pos+[s*r.uniform(-.073,.04),s*r.uniform(0,.107)]
            if 0<=int(b)<h and 0<=int(a)<w and not actor[int(b),int(a)]:
                glint(a,b,s*r.uniform(.006,.024))
        # Runoff gathers on the underside of the airborne heel.
        sole=piece('tread.'+side,'shoes.'+side)
        sy,sx=np.nonzero(sole)
        if sy.size:
            for k in range(2):
                a=int(sx.min()+(sx.max()-sx.min())*(.23+.55*k))
                heights=np.flatnonzero(sole[:,a])
                phase=(t*3.25+k*.43)%1
                if heights.size:
                    glint(a-.008*s,heights[-1]+s*(.009+phase**2*.066),s*.011)
    r=random.Random(478)
    for k in range(9):
        a=int(J['hip'][0]+s*r.uniform(-.18,.144))
        if hem[a]>J['hip'][1]+.24*s:
            q=(r.random()+3*t)%1
            glint(a-aa*3*q,hem[a]+q*q*.083*s,s*r.uniform(.006,.023))
    drops[actor]=byte(drops[actor]*.59)
    ink[drops>alpha]=255
    alpha=np.maximum(alpha,drops)
    # Average premultiplied coverage so dark hems and lost rims stay clean.
    pre=cv.resize(ink.astype('f')*alpha,(cw,ch),interpolation=cv.INTER_AREA)
    alpha=cv.resize(alpha,(cw,ch),interpolation=cv.INTER_AREA)
    ink=byte(pre/np.maximum(1,alpha)+.5)
    h,w=ch,cw
    X,Y=originX,originY
    area=np.s_[Y:min(Y+h,H),X:min(X+w,W)]
    mark=np.zeros((H,W),np.uint8)
    matte=np.zeros_like(mark)
    local=np.s_[:min(h,H-Y),:min(w,W-X)]
    mark[area]=ink[local]
    matte[area]=alpha[local]
    overlay=Layer(mark,matte)
    ground=reflection(page,t,hero,overlay)
    # Porter-Duff over on the two sparse mattes
    a=matte.astype('f')/255
    b=ground.matte.astype('f')/255*(1-a)*(1-hero.matte.astype('f')/255)
    return Layer(byte((a*mark+b*ground.marks)/np.maximum(.001,a+b)+.5),byte(255*(a+b)+.5))


def reflection(page,t,hero,light):
    """Reflect each leg about its own patch of paving, the torso about the hip."""
    j=scene.actors['eli'].body(t)
    s=hero.ppm
    def floor(name):
        x,_,z=j[name]
        return page.pt(x,0,z)
    X,Y,w,h=hero.box
    y,x=np.indices((H-Y,w),dtype='f')
    y+=Y
    x+=X
    r=np.random.default_rng(948)
    f=lambda u,v:field(r,H,W,u,v)[Y:,X:X+w]
    broken=f(18,2)*.6+f(38,1)*.43
    dx=f(36,4)*4+broken*6
    dy=f(42,2)*2
    tone=light.over(hero.marks)
    echo=np.zeros_like(x)
    intensity=np.zeros_like(x)
    for side in ['','L','R']:
        leg=lambda n:n.startswith(('shoes','trousers','tread'))
        mat=np.array([leg(n) and n.endswith(side) if side else bool(n) and not leg(n)
                      for n in hero.names])[hero.parts].astype('f')
        a,b=floor('sole'+side if side else 'hip')
        rev=(b-(y-b)*1.12+dy).astype("f")
        src=cv.remap(mat,x-X+dx,rev-Y,cv.INTER_LINEAR)
        look=cv.remap(tone,x+dx,rev,cv.INTER_LINEAR)
        echo+=src*look
        intensity+=src
    _,B=floor('hip')
    glimmer=cv.GaussianBlur(intensity,(0,0),2,1)
    echo=cv.GaussianBlur(echo,(0,0),2,1)/np.maximum(.03,glimmer)
    glimmer*=np.clip(.49+.196*broken,.04,.75)*np.exp(-((y-B)/(.994*s))**2)
    cast=np.zeros_like(x)
    for side in 'LR':
        a,b=floor('sole'+side)
        cast+=.174*np.exp(-((x-a+.18*s)/(.294*s))**2-((y-b+.02*s)/(.072*s))**2)
        if j['planted'+side]:
            # The projected toe may sit higher than the rear heel in this view.
            # Bring the short occlusion stroke to the visible edge of this sole.
            shoe=np.array([n in ('tread.'+side,'shoes.'+side) for n in hero.names])[hero.parts]
            ys,xs=np.nonzero(shoe)
            if ys.size:
                lo=ys.max()
                centre=X+xs[ys>lo-3].mean()
                cast+=.57*np.exp(-((x-centre)/(.09*s))**2-((y-(lo+Y)) / (.017*s))**2)
    cast*=np.clip(.91+.23*broken,.6,1.1)
    g=np.zeros((H,W),np.uint8)
    alpha=np.zeros_like(g)
    g[Y:,X:X+w]=byte((echo*glimmer+cast*34)/np.maximum(.001,glimmer+cast))
    alpha[Y:,X:X+w]=byte(255*(glimmer+cast))
    return Layer(g,alpha)


def station_sheet(layers,t):
    page=Page(camera(t))
    empty=layers.copy()
    void=np.zeros((H,W),np.uint8)
    empty['train']=Layer(void,void)
    deck=np.zeros_like(void)
    q=np.array([page.pt(x,0,z) for x,z in rect(-2.2,41.6,5,115)])
    cv.fillPoly(deck,[np.int32(q*16)],255,cv.LINE_AA,4)
    empty['light']=light(page,t,empty,deck)
    for n in ['rain-front','rain-back']:
        empty[n]=rain(page,t,empty,deck,n=='rain-front')
    full=compose(empty)
    sheet=np.full((1168,1880),255,np.uint8)
    sheet[24:744,24:1304]=small(full,1280)
    # Elevation and sill study use the same bay drawing without foreshortening.
    side=Page(lambda x,y,z:(105+(z-46)*80,360-y*80),1832,382)
    face=show(station(side))
    sheet[762:1144,24:1856]=face
    inset=Page(lambda x,y,z:(98+(z-46)*208,732-y*208),532,720)
    sheet[24:744,1324:1856]=show(station(inset))
    return sheet

def props_sheet(layers):
    sheet=np.full((1160,1840),255,np.uint8)
    def insert(x,y,im):
        h,w=im.shape
        sheet[y:y+h,x:x+w]=im
    def view(s,dx,dz,cx,cy,w,h):
        return Page(lambda x,y,z:(cx+s*(dx*(x-1.62)+dz*(z-46.2)),
                       cy+s*(.33*(dz*(x-1.62)-dx*(z-46.2))-.944*y)),w,h)
    insert(20,15,show(bench(view(417,.468,.884,542,471,1080,610),1.48)))
    insert(21,645,show(bench(Page(lambda x,y,z:(180+410*(x-1.62),422-410*y),380,495),1.5)))
    insert(418,645,show(bench(view(249,0.,1.,326,362,670,495),1.19)))
    def lampview(s,a,b,w,h):
        return Page(lambda x,y,z:(a+s*(.895*(x+2.05)+.446*(z-58)),
                    b+s*(3.3-y+.335*(-.446*(x+2.05)+.895*(z-58)))),w,h)
    insert(1108,15,show(lamps(lampview(281,126,136,257,1120),[58],1.74)))
    insert(1394,29,show(lamps(lampview(723,210,303,405,565),[58],1.97)))
    # Curb and rail at actual size in the drawing, with the carriage lifted out.
    insert(1394,635,show(layers['platform'])[679:1080,1490:1895])
    return sheet

def adjacent():
    """Unscaled comparison through the light layer. No rain or figure."""
    times=(9.250,9.292,9.333,9.375)
    crops=[("Train side",1128,392),("Platform",12,775),("Wall",12,304)]
    w,h=312,264
    grid=np.full((3*(h+40)+45,4*(w+14)+10),255,np.uint8)
    def label(x,y,text,size=.58):
        cv.putText(grid,text,(x,y),cv.FONT_HERSHEY_SIMPLEX,size,49,1,cv.LINE_AA)
    label(12,25,"SHOT 05    /    1:1    /    Rain off")
    previous={}
    for col,t in enumerate(times):
        layers=draw_layers(camera(t),t)
        still=compose(OrderedDict((k,v) for k,v in layers.items() if not k.startswith('rain-')))
        x=12+col*(w+14)
        label(x,56,f"{t:.3f} s")
        for row,(name,left,top) in enumerate(crops):
            y=83+row*(h+40)
            if col==0:label(12,y-7,name,.48)
            patch=still[top:top+h,left:left+w]
            grid[y:y+h,x:x+w]=patch
            # Keep moving specular light out of the paving measurement.
            sample=patch[48:,:218] if name=='Platform' else patch
            if col:
                delta=cv.absdiff(previous[name],sample)
                print(f"{times[col-1]:.3f} -> {t:.3f}  {name}: MAE {delta.mean():.6f}, max {delta.max()}")
                if row and delta.any():raise AssertionError(name+' changed')
            previous[name]=sample.copy()
    save('adjacent.png',grid)

def main():
    values()
    layers=proof()
    save('sheet-station.png',station_sheet(layers,9.3))
    save('sheet-train.png',train_sheet(9.3))
    save('sheet-props.png',props_sheet(layers))
    moments=[]
    for t in [9.,9.3,9.5,10.5,11.5]:
        L=layers if t==9.3 else draw_layers(camera(t),t)
        frame=compose(L,L.hero)
        moments.append(small(frame,960))
    save('motion.png',np.vstack(moments))
    adjacent()

if __name__=='__main__':
    main()


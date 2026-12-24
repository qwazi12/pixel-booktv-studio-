"""Pencil model sheets. draw_parts(joints, camera, character) returns projected
metre coordinates (+x right, +y down). Camera points from subject to viewer.
Run with python3 -B characters.py to write the four sheets.
"""
from dataclasses import dataclass, field
from pathlib import Path
from math import sin, cos, radians, degrees, atan2, pi
import re
import sys
import numpy as np
import cv2
from PIL import Image
from shapely.geometry import Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
V = lambda *v: np.array(v, float)
UP = V(0,1,0)
def unit(v):
    return v / max(1e-9, np.linalg.norm(v))
def clamp(x):
    return max(0., min(1., x))
def mix(a,b,t):
    return a+(b-a)*t
def ease(x,lo=0,hi=1):
    t=clamp((x-lo)/(hi-lo))
    return t*t*(3-2*t)

def resample(q,n):
    q=path(q)
    arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    return np.column_stack([np.interp(np.linspace(0,arc[-1],n),arc,v) for v in q.T])

def rot(v):
    return V(-v[1],v[0])
def angle(x):
    return V(sin(radians(x)),0,cos(radians(x)))

@dataclass
class Mark:
    xy: np.ndarray
    weight: float
    grey: int
    fill: int = None
    hatch: float = 0
    clip: np.ndarray = None
    opacity: float = 1.

@dataclass
class Part:
    name: str
    joint: str
    order: int
    marks: list = field(default_factory=list)

def curve(points, closed=False, tension=.9):
    """Cubic Hermite arcs through landmarks."""
    p=np.array(points,float)
    if closed: p=np.vstack((p,p[0]))
    d=(np.roll(p,-1,0)-np.roll(p,1,0))*tension/2
    if closed: d[0]=d[-1]=(p[1]-p[-2])*tension/2
    else: d[0],d[-1]=p[1]-p[0],p[-1]-p[-2]
    t=np.arange(9)[None,:,None]/9
    a,b=p[:-1,None],p[1:,None]
    q=a+(b-a)*(3-2*t)*t*t+t*(1-t)*((1-t)*d[:-1,None]-t*d[1:,None])
    return np.vstack((q.reshape(-1,2),p[-1]))

def path(s):
    if not isinstance(s,str): return np.asarray(s,float)
    tokens=iter(re.findall(r'[MLQCZ]|-?\d*\.?\d+',s))
    point=lambda: V(float(next(tokens)),float(next(tokens)))
    out=[]
    t=np.arange(1,17)[:,None]/16
    for k in tokens:
        if k in ('M','L'): out.append(point())
        elif k=='Z': out.append(out[0])
        elif k=='Q':
            a,b,c=out[-1],point(),point()
            out.extend(a*(1-t)**2+2*b*t*(1-t)+c*t*t)
        elif k=='C':
            a,b,c,d=out[-1],point(),point(),point()
            out.extend(a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3)
        else: raise ValueError((k,s))
    return np.array(out)
def ellipse(x,y,w,h):
    t=np.linspace(0,2*pi,39)
    return np.column_stack((x+w*np.cos(t),y+h*np.sin(t)))

class Pen:
    def __init__(self,parts,origin,scale,x=V(1,0),y=V(0,1),warp=None):
        self.parts,self.origin,self.scale,self.axes,self.warp=parts,origin,scale,np.array([x,y]),warp
        self.clip=None
    def part(self,name,joint='head'):
        self.current=Part(name,joint,len(self.parts))
        self.parts.append(self.current)
    def map(self,p):
        return self.origin + ((self.warp(p) if self.warp else p) @ self.axes)*self.scale
    def __call__(self,s,w=1,g=74,fill=None,h=0):
        p=self.map(path(s))
        self.current.marks.append(Mark(p,w*self.scale,g,fill,h,self.clip))
        return p
    def fade(self,amount):
        for mark in self.current.marks: mark.opacity*=amount
    def oval(self,x,y,a,b,*args):
        return self(ellipse(x,y,a,b),*args)
    def lines(self,seq,w=.8,g=115):
        for s in seq: self(s,w,g)

def raster(parts,width,height,origin,ppm,aa=3):
    """Coverage in one channel. Vary pencil pressure along the distance drawn.
    Light secondary passes and diagonal shading are confined to the marks."""
    canvas=np.full((height*aa,width*aa),255,np.uint8)
    scale=ppm*aa
    project=lambda p: p*scale+np.array(origin)*aa
    for part in parts:
        rng=np.random.default_rng(sum((i+1)*ord(c) for i,c in enumerate(part.name)))
        for mark in part.marks:
            p=project(mark.xy)
            w=mark.weight*scale*.93
            x,y=np.maximum(0,np.floor(p.min(0)-w-4).astype(int))
            X,Y=np.minimum([width*aa,height*aa],np.ceil(p.max(0)+w+5).astype(int))
            if x>=X or y>=Y: continue
            dest=canvas[y:Y,x:X]
            patch=dest.copy() if mark.clip is not None or mark.opacity<1 else dest
            p=p-[x,y]
            contour=np.rint(p).astype('int32')
            if mark.fill is not None:
                cv2.fillPoly(patch,[contour],int(mark.fill),cv2.LINE_AA)
            if mark.hatch:
                mask=np.zeros_like(patch)
                cv2.fillPoly(mask,[contour],255)
                layer=patch.copy()
                # Use short, overlapping pencil lifts. Vary only the hatch,
                # keeping the untouched page at full white.
                step=max(4,scale*.0033)
                slope=rng.uniform(.68,.89)
                for a in np.arange(0,X-x+(Y-y)*slope,step):
                    delta=rng.uniform(-.5,.5)*step
                    trail=rng.uniform(-2.4,2.4)*step
                    shade=int(rng.uniform(91,174))
                    pts=[]
                    for t in np.linspace(0,1,6):
                        y0=(Y-y)*t
                        x0=a+delta-slope*y0+trail*t+rng.normal(0,step*.1)
                        pts.append((round(x0),round(y0)))
                    cv2.polylines(layer,[np.array(pts,'int32')],False,shade,
                                  max(1,int(step*rng.uniform(.075,.172))),cv2.LINE_AA)
                cv2.copyTo(cv2.addWeighted(layer,mark.hatch,patch,1-mark.hatch,0),mask,patch)
            if w:
                length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
                if length[-1]<.01: continue
                n=max(4,min(700,int(length[-1]/(aa*1.7))))
                t=np.linspace(0,1,n)
                q=np.column_stack([np.interp(t*length[-1],length,v) for v in p.T])
                closed=np.linalg.norm(p[0]-p[-1])<.02
                d=np.gradient(q,axis=0)
                normals=np.column_stack((-d[:,1],d[:,0]))/np.maximum(.01,np.linalg.norm(d,axis=1))[:,None]
                noise=rng.normal(0,.083,n)
                q+=normals*(noise*min(w,aa*2))[:,None]
                pressure=.9+.11*np.sin(t*10+rng.uniform(0,6))+.65*noise
                if not closed: pressure*=.19+.81*np.minimum(1,np.minimum(t,1-t)*6)**.6
                if w>aa*1.38 and mark.grey<110:
                    ghost=q+normals*(w*(.64+.33*np.sin(10*t))+aa*noise)[:,None]
                    cv2.polylines(patch,[np.rint(ghost).astype('int32')],closed,171,max(1,int(w*.28)),cv2.LINE_AA)
                edge=normals*(pressure*max(.35,w-.55)*.5)[:,None]
                poly=np.vstack((q+edge,(q-edge)[::-1]))
                value=int(mark.grey+(255-mark.grey)*max(0,1-w)*.7)
                cv2.fillPoly(patch,[np.rint(poly*16).astype('int32')],value,cv2.LINE_AA,4)
            if mark.opacity<1:
                cv2.addWeighted(patch,mark.opacity,dest,1-mark.opacity,0,patch)
                if mark.clip is None: dest[:]=patch
            if mark.clip is not None:
                mask=np.zeros_like(dest)
                cv2.fillPoly(mask,[np.rint(project(mark.clip)-[x,y]).astype('int32')],255)
                cv2.copyTo(patch,mask,dest)
    return cv2.resize(canvas,(width,height),interpolation=cv2.INTER_AREA)

def key(a,*poses):
    k=min(int(a/45),len(poses)-2)
    return mix(np.asarray(poses[k],float),np.asarray(poses[k+1],float),clamp(a/45-k))

def skin_tone(p, name, joint, outline, woman, light=251):
    """Lay the local tone directly below the ink of this body part.
    Split by depth so the coat can cover the far wrist and throat separately.
    """
    if not woman:
        p.part('skin tone.'+name,joint)
        p(outline,0,0,211,.04 if name=='head' else .085)
    p.part(name,joint)
    if woman: p(outline,0,0,light,.1)

def eye(p,x,y,side,wide,woman,turn,up):
    """Local positive x runs toward the temple. The near eye opens into a wedge."""
    if wide<.045: return
    e=Pen(p.parts,p.map(V(x,y)),p.scale,p.axes[0]*side*wide,p.axes[1])
    e.current=p.current
    e.clip=p.clip
    h=.95-.15*abs(up)-.045*woman-.09*max(0,-up)+side*(.043 if woman else -.038)
    def lid(pts):
        a=np.array(pts,float)
        a[:,1]*=h
        a[:,1]+=a[:,0]*(.035*side-.08*up*side-.08*woman)
        return curve(a)
    top=lid([(-14,2),(-9,-1.7),(-2,-4.2 if woman else -5),(5,-4),(11,-1.4),(15,-1.2 if woman else 1)])
    if woman:
        top=lid([(-14,1),(-9,-1.6),(-2,-4.3),(5,-4),(11,-.6),(15,0)])
    top[:,1]+=max(0,-up)*1.05
    if not woman:
        top[:,1]+=(1.46+.16*side)*np.sin(np.linspace(0,pi,len(top)))**.8
        e('M-11 6 Q-1 14 10 6 Q-3 11 -11 6',0,0,194,.32)
    bottom=lid([(15,-1 if woman else 1),(7,3),(1,4.9),(-6,4),(-14,2)])
    if turn:
        top=mix(top,lid([(-10,-3),(-9,-4),(-5,-4),(2,-2),(9,0),(14,1)]),turn)
        bottom=mix(bottom,lid([(14,1),(6,2),(-1,4),(-7,6),(-10,-3)]),turn)
    outline=np.vstack((top,bottom))
    if not woman:
        e(np.vstack((top,top[::-1]-[0,4])),0,0,191,.29)
    e.clip=e(outline,0,0,242 if not woman else 254)
    ix=side*(.85+turn*4)-.5
    gaze=2.3*max(0,-up)-.6*max(0,up)+.28-.68*woman
    e.oval(ix,-1+gaze,5.45-turn*2,6.25,1,58,91)
    e.oval(ix-.2,-1+gaze,3.1-turn,4.3,0,0,45)
    e.oval(ix+2,-2+gaze,1.1,1.2,0,0,253)
    e.clip=p.clip
    e(top,2.25 if woman else 2.12,47)
    e(bottom[7:-11],.65,151)
    e(curve([(-15,1),(-10,-5),(-2,-8.5),(7,-7),(15,-2)]),.95,131 if woman else 103)
    if woman:
        e('M-10 5 Q-2 10 10 5',.7,158)
        e('M9 -2 Q16 0 19 -4',1.26,94)
        e('M11 2 Q18 3 22 6',.62,158)
    else:
        e('M-8 6 Q2 12 12 5',.82,126)

def brow(p,x,y,side,wide,woman,turn):
    if wide<.07: return
    e=Pen(p.parts,p.map(V(x,y)),p.scale,p.axes[0]*side*wide,p.axes[1])
    e.current=p.current
    e.clip=p.clip
    if woman:
        e('M-14 1 Q-8 -5 2 -6 Q12 -7 19 2 Q8 -4 -2 -1 Q-10 1 -14 1',.52,123,151,.2)
        for i in range(3):
            e(curve([(-13+i,1-i),(-4,-1-i),(5,-2-i*1.3),(16+i,1.1)]),.7,107+i*10)
    else:
        rise=1.1*side
        guide=curve([(-16,-1.2),(-11,-2.3),(-2,-2.7+rise),(8,-3.5),(14,-2.6),(21,3.8)])
        t=np.linspace(0,1,len(guide))
        thick=3.35*(1-t**3)*(.47+.53*np.sin(np.pi*t)**.36)
        edge=np.column_stack([np.zeros_like(t),thick])
        e(np.vstack((guide+edge,(guide-edge)[::-1])),0,0,105,.2)
        # Rise at the root, comb outward over the ridge, taper at the tail.
        for i in range(20):
            j=2*i
            root=guide[j]+V(-.7,thick[j]*(.83+.16*sin(i*2)))
            end=guide[min(j+6+i//6,len(guide)-1)]-V(0,thick[j]*.78)
            e(curve([root,mix(root,end,.50)+V(-1,-.9),end]),.84+.57*(1-t[j]),63+i%3*9)
        for i in range(4):
            e(guide[3+i:44-i]+edge[3+i:44-i]*(.49*i-.85),.85,60+i*6)

def graphite(p,points,value,strength):
    """Interrupted edge on a single pencil mass, kept within the skin."""
    q=curve(points,True,.78)
    centre=q.mean(axis=0)
    for scale,alpha in [(1.14,.27),(.95,.43),(.75,.34)]:
        p(mix(centre,q,scale),0,0,value,.12)
        p.current.marks[-1].opacity=alpha*strength*.78

def face(p,a,woman,up):
    if a>109: return
    # x of near and far sockets, scale, axis of nose, mouth
    near,far,nw,fw,n,m=key(a,[-26,26,1,.97,0,0],[6,46,.98,.65,34,31],
        [58,82,.78,0,78,71],[80,87,0,0,84,82])
    if a>45:
        fw=.66*clamp((74-a)/29)**.78
        far-=1.65*sin(pi*clamp((a-45)/30))
        near+=4.4*sin(pi*clamp((a-45)/45))
    if a>90:
        # Let the silhouette displace the features without reducing a whole
        # eye or mouth to a tiny drawing on the visible cheek.
        near+=clamp((a-90)/18)*3.6
        nw*=clamp((112-a)/22)**.42
    turn=clamp((a-48)/42)
    y=100+woman*2-up*(32 if up>0 else 22)
    if a>100:
        edge=74-clamp((a-100)/10)*.8
        p.part('eyes')
        p(curve([(edge-6,y-2),(edge-2,y-1),(edge,y-.3)]),1.33,74)
        p.part('brows')
        p(curve([(edge-5,y-13),(edge-2,y-14),(edge,y-14)]),2.5 if not woman else 1.6,99)
        return
    if not woman:
        p.part('face planes')
        for side,x,span in [(-1,near,nw),(1,far,fw)]:
            plane=Pen(p.parts,p.map(V(x,y)),p.scale,p.axes[0]*side*span,p.axes[1])
            plane.clip=p.clip
            plane.current=p.current
            graphite(plane,[(-19,3),(-17,-13),(-5,-16),(15,-11),(19,-4),(6,-7),(-8,-4)],171,clamp(span*1.65))
            graphite(plane,[(-8,10),(3,6),(20,3),(27,10),(15,11),(2,14)],178,.68*span)
            graphite(plane,[(8,18),(23,11),(28,21),(19,35),(11,39),(13,29)],187,.73*span)
            graphite(plane,[(-8,14),(4,12),(14,14),(5,17)],236,.77*span)
        graphite(p,[(n-9,y+17),(n-4,y+9),(n-2,y+24),(n-8,y+26)],238,.81)
        graphite(p,[(near-4,y-36),(near+10,y-41),(near+25,y-35),(near+14,y-32)],225,.45)
    p.part('eyes')
    for side,x,s in [(-1,near,nw),(1,far,fw)]:
        start=len(p.current.marks)
        eye(p,x,y+(.65 if side<0 else -1.05),side,s,woman,turn if side<0 else 0,up)
        if side==1:
            for mark in p.current.marks[start:]: mark.opacity=ease(a,74,60)
    p.part('brows')
    for side,x,s in [(-1,near,nw),(1,far,fw)]:
        start=len(p.current.marks)
        brow(p,x-(1.35*ease(a,35,45) if side==1 else 0),y-14+(side*.56 if not woman else -5+side*.82)+up*2,side,s,woman,turn)
        if side==1:
            for mark in p.current.marks[start:]: mark.opacity=ease(a,74,60)
    p.part('nose')
    ny=133-up*(43 if up>0 else 22)-(3 if woman else 0)
    # A soft break between tip and wing, followed by the shadow underneath.
    width=(1.00 if woman else 1.16)*(1-.4*turn)
    if a<69:
        mid=n+turn*2
        no=Pen(p.parts,p.map(V(mid,ny)),p.scale,p.axes[0]*width,p.axes[1])
        no.current=p.current
        no.clip=p.clip
        bridge=clamp(a/49)
        no('M-15 -1 Q-7 3 0 3 L12 0 Q5 9 -1 8 Q-10 7 -15 -1',0,0,237 if woman else 186,.4)
        no('M-12 -10 Q-17 -6 -14 0 Q-12 3 -8 1',1.12,89)
        if a<58: no('M12 -9 Q17 -4 13 1 L10 1',1,98)
        no(curve([(-11,.2),(-7,.3),(-1,3.8),(4,2.5),(8,.3),(12,1)]),1.26,83)
        if a<69:
            tip=V(bridge*10,-4-4*up)
            line=curve([(-1,-29+up*8),(2,-20),tip+(0,-4),tip+(0,0),tip+(-2,3)])
            length=ease(a,0,21)*ease(a,66,48)
            no(mix(V(1,1),line,length),1.12*bridge*length,100)
        for sign in [-1,1]:
            if sign==1 and a>54: continue
            no(curve([(5*sign,2),(8*sign,-.6-1.6*up),(12*sign,.85),(9*sign,.8+up),(6*sign,2)],True),.49,75,85)
    else:
        p(curve([(n-10,ny-6),(n-14,ny-1),(n-11,ny+2),(n-6,ny+1),(n-2,ny+2)]),1.17,81)
        p(curve([(n-10,ny+1),(n-7,ny-.4),(n-3,ny+1.5)]),1.4,70)
    p.part('mouth')
    my=155-(39 if up>0 else 15)*up-3*woman
    if a>90:
        m=71+clamp((a-90)/10)*9
    lip=Pen(p.parts,p.map(V(m,my)),p.scale,p.axes[0],p.axes[1])
    lip.current=p.current
    lip.clip=p.clip
    if woman:
        lip.axes[0]+=p.axes[1]*(-.036+.02*turn)
    L=23+woman*4-9*turn
    R=(23+woman*4)*(1-.34*clamp(a/45))*(1-turn)+turn*6
    lift=3.15*woman
    seam=curve([(-L,-lift-.15),(-.6*L,.25),(-4,-.58),(1,-.05),(.55*R,-.56),(R,-lift-1.33)])
    upper=curve([(R,-lift-1.2),(R*.48,-3.7),(4,-5.9),(0,-4.9),(-6,-5.8),(-L,-lift-.15)])
    lower=curve([(R,-lift-1),(.55*R,4.9),(3,7.4),(-7,7.1),(-L*.74,3.9),(-L,-lift-.15)])
    lip(np.vstack((seam,lower)),.44,154,237 if woman else 199,.11)
    lip(np.vstack((seam,upper)),.54,134,222 if woman else 170,.21)
    lip(seam,1.68,65 if woman else 48)
    lip(curve([(-11,10),(-3,11),(5-4*turn,10.7),(9-7*turn,9.3),(-2,14)],True),0,0,233 if woman else 184,.47)
    lip(curve([(-10,10),(-3,10.6),(5-4*turn,10.2),(9-7*turn,9.5)]),.9,126)
    if woman:
        lip('M-17 -14 Q-33 -7 -28 5',.83,146)
        lip('M-28 -2 Q-32 0 -30 5',.6,181)
        width=ease(a,61,30)
        lip(mix(V(R,-2),path('M18 -15 Q31 -6 27 3'),width),.88*width,147)

def ears(p,a,woman,up):
    if a>156 and not woman: return
    x,y,s=key(a,[-55,120,.94],[-37,119,1.04],[-2,117,1.07],[35,117,.78],[62,118,.6])
    for side in (-1,1):
        if side>0 and 23<a<160: continue
        xx=x if side<0 else 55+clamp(a/22)*6
        squeeze=1 if side<0 or a>150 else clamp(1-a/26)
        if a>123: squeeze*=clamp((157-a)/34)
        ear_size=.8 if woman else 1
        e=Pen(p.parts,p.map(V(xx,y+4*woman-up*(4 if up<0 else 9))),p.scale,p.axes[0]*-side*s*squeeze*ear_size,p.axes[1]*ear_size)
        contour='M4 -6 C-4 -25 -18 -22 -17 -6 C-16 6 -7 20 0 19 Q6 19 6 14'
        skin_tone(e,'ears' if side<0 else 'ears.far','head',contour,woman)
        e(contour,1.68,66)
        e('M-12 0 C-14 -13 -9 -17 -3 -9 Q4 -1 -1 7 Q-9 3 -12 0',.62,124,218 if woman else 179,.53)
        e.lines(['M-13 0 Q-13 -20 -4 -10 Q-1 -7 0 -4','M-3 -8 Q-9 -3 -3 3 L0 6'],1.02,100)

def anchor_crown(outline):
    """Hold the top at model height. Fade out the correction at the temples."""
    high=outline[:,1].min()
    outline[:,1]-=high*np.clip((70-outline[:,1])/(70-high),0,1)

def curls(p,a,up):
    # Hairline from the far temple, over the brow to the near ear and nape.
    edge=key(a,
        [(63,111),(58,89),(53,57),(38,42),(20,37),(0,39),(-18,36),(-39,42),(-54,62),(-58,94),(-62,108),(-69,88)],
        [(63,78),(58,62),(50,44),(38,35),(22,36),(5,43),(-10,61),(-22,79),(-25,106),(-44,102),(-43,137),(-68,117)],
        [(65,55),(54,42),(40,39),(32,53),(34,66),(26,76),(18,87),(19,110),(-4,100),(-7,136),(-25,162),(-63,140)],
        [(70,54),(66,66),(57,73),(54,94),(52,108),(40,99),(36,127),(26,150),(13,161),(-15,167),(-52,160),(-75,140)],
        [(72,113),(65,131),(55,155),(43,164),(28,166),(12,164),(-6,167),(-27,165),(-47,162),(-59,150),(-65,131),(-70,108)])
    cap=key(a,[(-72,66),(-65,43),(-52,25),(-31,13),(-9,6),(14,7),(39,15),(59,32),(70,55),(73,83)],
        [(-79,89),(-74,58),(-61,34),(-40,16),(-16,7),(8,6),(33,12),(50,25),(62,42),(65,61)],
        [(-83,109),(-84,79),(-73,48),(-56,27),(-31,13),(-6,6),(21,9),(44,17),(57,29),(64,42)],
        [(-87,110),(-85,73),(-75,47),(-56,24),(-32,12),(-4,6),(18,10),(40,18),(59,29),(68,41)],
        [(-75,76),(-67,46),(-53,26),(-30,12),(-8,7),(20,8),(43,18),(62,35),(72,59),(75,87)])
    edge[1:9,1]-=up*(13 if up>0 else 18)
    edge[:10,1]=np.maximum(15,edge[:10,1])
    travel=clamp((a-42)/35)*clamp((131-a)/30)
    edge[:2,0]-=8*travel
    cap[-2:,0]-=7*travel
    guide=curve(np.vstack((edge,cap)),True)
    tangent=np.gradient(guide,axis=0)
    norm=np.column_stack([tangent[:,1],-tangent[:,0]])/np.maximum(.1,np.linalg.norm(tangent,axis=1))[:,None]
    t=np.linspace(0,2*pi,len(guide))
    texture=1.7*np.cos(27*t+1.1*np.sin(9*t))+1.23*np.sin(39*t+.8*np.sin(4*t))+.65*np.cos(71*t)
    outline=guide+norm*(1.8+texture*np.where(t<3.25,.53,1))[:,None]
    anchor_crown(outline)
    p.clip=p(outline,1.3,66,85,.14)
    boundary=outline.astype('float32')
    # Related clumps share a light or dark plane. Break an occasional
    # curl out of that plane and leave most of its arc unmarked.
    rng=np.random.default_rng(431)
    for i in range(166):
        # Stratify roots around the cap to avoid a bare wedge on top.
        h=1+168*((i*.618033989+rng.uniform(-.027,.027))%1)
        rx=79*np.sqrt(max(.13,1-((h-83)/93)**2))
        longitude=2*pi*(i*.414213562+rng.uniform(-.033,.033))+radians(a)
        centre=V(rx*sin(longitude)-5*sin(radians(a)),h)
        seed=rng.integers(1,2**30)
        if cos(longitude)<-.14 or cv2.pointPolygonTest(boundary,tuple(centre),True)<-24: continue
        g=np.random.default_rng(seed)
        tilt=g.uniform(-1.3,.05)
        axes=np.array([[cos(tilt),sin(tilt)],[-sin(tilt),cos(tilt)]])
        size=g.uniform(.73,1.21)
        tone=sin(longitude*4+h*.06)+.7*cos(h*.17)-.006*(h-60)
        mass=curve([(-21,0),(-13,-9),(-2,-11),(11,-8),(19,-2),(13,6),(4,8),(-11,7)],True)
        p(centre+(mass*size)@axes,0,0,int(86+tone*13),.11)
        p.current.marks[-1].opacity=.43
        for j in range(g.integers(3,6)):
            c=centre+V(g.uniform(-13,13),g.uniform(-7,7))@axes
            r=g.uniform(4.8,10.4)*size
            start=g.uniform(-3.6,.4)
            arc=g.uniform(1.18,3.8)
            for k in range(g.integers(1,4)):
                t=np.linspace(0,1,18)
                theta=start+g.uniform(-.4,.4)+t*(arc+.25*k)
                rad=r*(1-k*.12+.09*np.sin(3*theta)+g.uniform(-.17,.12))
                q=np.column_stack([rad*np.cos(theta),.77*rad*np.sin(theta)])
                q+=g.normal(0,.16,q.shape)
                shade=61 if j%3==0 else int(100+tone*8+g.uniform(-7,15))
                p(c+q@axes,g.uniform(.67,1.36),shade)
    for i in range(36):
        centre=V(rng.uniform(-77,77),rng.uniform(0,155))
        if cv2.pointPolygonTest(boundary,tuple(centre),True)<-5: continue
        turn=rng.uniform(-.64,.65)
        bend=V(rng.uniform(0,6),rng.uniform(-4,4))
        for j in range(3):
            q=curve([(-13,7),(-5,-1),V(2,-4)+bend,(10,-5)])@np.array([[cos(turn),sin(turn)],[-sin(turn),cos(turn)]])+centre+V(0,2*j)
            p(q,rng.uniform(.6,1.23),int(rng.integers(95,120)))
    p.clip=None
    for i in range(0,len(guide)-8,6):
        tuft=outline[i:i+8]+norm[i:i+8]*rng.uniform(.46,1.54)
        tuft[:,1]=np.maximum(0,tuft[:,1])
        p(tuft,.73,99)

def waves(p,a,up):
    # A swept forelock and two softer rolls above the ears. The rear silhouette
    # shares the same ring of landmarks as the front.
    fringe=key(a,
       [(59,149),(65,131),(58,111),(52,88),(45,68),(26,45),(13,43),(-7,54),(-28,73),(-48,79),(-61,97),(-65,122),(-56,150),(-46,171)],
       [(62,86),(55,66),(47,46),(38,39),(25,50),(12,63),(-8,69),(-16,83),(-34,98),(-42,118),(-40,137),(-26,151),(-30,165),(-46,178)],
       [(67,54),(58,46),(53,42),(50,58),(40,68),(26,71),(19,84),(5,101),(-7,107),(-8,131),(4,141),(-5,153),(-20,166),(-44,180)],
       [(70,63),(63,77),(66,95),(58,106),(46,116),(40,133),(44,143),(38,158),(31,166),(20,174),(5,176),(-9,181),(-29,178),(-53,171)],
       [(96,116),(91,131),(83,141),(75,146),(68,160),(56,163),(46,173),(29,177),(16,176),(0,181),(-16,178),(-32,179),(-48,174),(-62,165)])
    outer=key(a,
       [(-76,155),(-89,140),(-101,119),(-96,94),(-86,80),(-84,58),(-69,37),(-47,23),(-24,10),(0,3),(22,9),(33,18),(54,24),(76,46),(81,68),(94,90),(98,116),(84,141),(72,159),(46,173)],
       [(-74,165),(-94,148),(-105,127),(-102,102),(-91,87),(-89,61),(-75,40),(-51,24),(-26,12),(-2,5),(22,4),(39,10),(51,23),(63,28),(70,40),(75,55),(72,66),(69,72),(66,78),(63,81)],
       [(-77,164),(-100,147),(-110,125),(-104,106),(-98,85),(-93,62),(-77,41),(-54,24),(-26,12),(-1,6),(23,5),(42,6),(57,10),(66,18),(70,28),(69,36),(66,42),(65,46),(66,48),(67,50)],
       [(-84,160),(-98,141),(-112,126),(-112,103),(-103,82),(-94,56),(-75,34),(-51,19),(-29,10),(0,5),(23,9),(35,15),(48,14),(63,20),(73,32),(74,43),(73,49),(72,53),(71,58),(70,60)],
       [(-76,159),(-85,143),(-101,132),(-104,110),(-95,86),(-90,64),(-76,52),(-66,32),(-36,16),(-12,7),(12,6),(35,14),(55,27),(68,47),(84,56),(89,71),(93,85),(104,94),(106,105),(102,112)])
    # Keep the far temple against the cheek through the first quarter turn.
    if a<45:
        fringe[:4,0]-=np.array([5,6,4,0])*sin(pi*a/45)
    fringe[3:10,1]-=up*(26 if up>0 else 16)
    fringe[:11,1]=np.maximum(14,fringe[:11,1])
    around=clamp((a-44)/37)*clamp((129-a)/34)
    outer[-6:]=mix(outer[-6:],np.array([[65,26],[64,30],[62,34],[60,38],[57,41],[56,43]]),around)
    fringe[:2]=mix(fringe[:2],np.array([[54,45],[53,46]]),around)
    outline=curve(np.vstack((fringe,outer)),True)
    t=np.linspace(0,2*pi,len(outline))
    # Open out the rolls above the ears and tuck the loose ends at the nape.
    rear=ease(a,92,137)
    amplitude=np.clip((outline[:,1]-35)/82,0,1)*(.76-.52*rear)
    outline+=np.column_stack((2.6*np.sin(13*t)+1.2*np.cos(23*t),
                              2.7*np.cos(17*t)+.8*np.sin(27*t)))*amplitude[:,None]
    anchor_crown(outline)
    p.clip=p(outline,1.32,107,239,.19)
    rng=np.random.default_rng(990)
    def wave(points,width,weight=1,soft=False):
        # Drift across a curved centreline, letting groups of strands
        # converge, split and taper on the return bend.
        centre=curve(points,tension=1.13)
        tangent=np.gradient(centre,axis=0)
        perp=np.column_stack((-tangent[:,1],tangent[:,0]))/np.maximum(.1,np.linalg.norm(tangent,axis=1))[:,None]
        u=np.linspace(0,1,len(centre))
        z=np.sin(pi*u)**.7
        spread=(.07+.93*z)*width*(1+.18*np.cos(u*7))
        # Reduce the spread where a lock folds back on itself.
        radius=np.linalg.norm(np.gradient(tangent,axis=0),axis=1)
        spread=np.minimum(spread,3+np.linalg.norm(tangent,axis=1)**2/np.maximum(.01,radius)*.81)
        spread=np.convolve(spread,[.12,.2,.36,.2,.12],mode='same')
        strand=perp*spread[:,None]
        p(np.vstack((centre+strand*.88,(centre-strand*.88)[::-1])),0,0,243,.09)
        if soft: p.current.marks[-1].opacity=.74
        for i in range(21):
            v=(i+rng.uniform(-.4,.4))/10-1
            k=rng.uniform(-1,1)
            distance=spread*(v+k*.11*np.sin(7*u))+k*1.31+.63*np.cos(9*u+4*k)
            q=centre+perp*distance[:,None]
            lo=int(rng.uniform(0,.27)*len(u))
            hi=int(rng.uniform(.68,1)*len(u))
            strength=abs(v)**1.5 if not soft else .15+.48*abs(v-.23)
            shade=219-88*strength+rng.uniform(-27,19)
            p(q[lo:hi],weight*(.48+strength*.54),int(shade))
        if soft: return
        for i in range(2):
            r=centre+perp*(spread*(.8+.05*i)+i*.6)[:,None]
            p(r[-len(u)//2:],.67,139+i*12)

    # Fade the temple studies into a group of broad, downward sweeps.
    first=len(p.current.marks)
    for start,end,growth in [(14,18,.9),(18,24,.8),(23,29,.88),(27,33,.88)]:
        wave(outer[start-14:end-14],10,growth)
    # The guides follow the turn. Ends of adjacent rolls share a root,
    # then curl in different directions. No hard switch at the back.
    def flow(front,profile,rear,width,weight=1):
        coords=key(a/2,front,profile,rear)
        coords[:,1]-=up*18*np.clip(1-np.abs(coords[:,1]-51)/60,0,1)
        wave(coords,width,weight)
    flow([(30,40),(10,15),(-16,25),(-43,60),(-72,60),(-84,47)],
         [(62,40),(45,14),(14,15),(-28,46),(-61,62),(-84,56)],
         [(45,110),(46,68),(19,27),(-8,12),(-43,24),(-64,51)],20)
    flow([(29,43),(10,30),(-14,51),(-39,71),(-67,72),(-83,62)],
         [(60,46),(34,33),(8,50),(-13,64),(-49,63),(-73,79)],
         [(31,126),(18,93),(-8,65),(-23,26),(-52,39),(-62,77)],13)
    flow([(-39,69),(-53,86),(-77,92),(-96,110),(-88,134)],
         [(15,58),(-19,78),(-56,74),(-90,91),(-97,119)],
         [(-29,27),(-51,56),(-52,84),(-77,98),(-98,115)],13)
    flow([(-52,92),(-63,102),(-83,115),(-79,140),(-60,147)],
         [(25,69),(-6,91),(-42,91),(-78,110),(-83,140)],
         [(-32,52),(-18,96),(-49,111),(-86,118),(-87,141)],14)
    flow([(-52,107),(-74,130),(-66,151),(-43,157),(-38,146)],
         [(5,92),(-34,112),(-50,138),(-33,152),(-16,142)],
         [(-20,66),(-11,113),(-38,133),(-46,148),(-32,164)],15)
    flow([(-95,117),(-86,137),(-70,159),(-45,168),(-31,148)],
         [(-102,107),(-85,144),(-63,159),(-30,166),(-10,146)],
         [(-98,107),(-80,133),(-60,132),(-31,143),(-10,179)],11)
    flow([(18,41),(38,28),(62,49),(76,73),(91,80)],
         [(54,42),(46,23),(26,22),(0,47),(-22,61)],
         [(5,5),(37,25),(56,55),(46,84),(27,104)],11)
    flow([(26,42),(47,58),(57,80),(85,97),(92,123)],
         [(58,48),(38,55),(18,76),(-5,87),(-12,106)],
         [(37,22),(69,54),(64,91),(31,112),(21,138)],11)
    flow([(52,81),(65,99),(81,118),(76,143),(51,155)],
         [(4,113),(-12,137),(-24,149),(-13,164),(3,148)],
         [(86,60),(82,98),(59,120),(23,132),(1,173)],14)
    flow([(56,105),(75,137),(61,158),(44,163),(39,154)],
         [(-72,139),(-53,168),(-33,175),(-14,165),(-4,148)],
         [(100,96),(77,132),(47,139),(28,157),(3,177)],11)
    flow([(-40,118),(-66,125),(-73,149),(-51,167),(-33,154)],
         [(-20,95),(-56,120),(-65,149),(-45,158),(-32,149)],
         [(-73,124),(-52,153),(-21,161),(-6,178),(15,170)],11)
    flow([(-78,74),(-65,40),(-34,27),(-12,10),(12,9)],
         [(-97,115),(-83,61),(-55,37),(-14,20),(12,7)],
         [(-94,125),(-80,72),(-61,57),(-42,31),(-11,12)],12,.88)
    # A high swept forelock crosses the temple above a smaller return curl.
    if a<137:
        x=clamp(a/90)
        wave(mix(np.array([[23,39],[16,21],[1,20],[-14,34],[-32,60],[-57,68],[-79,57]]),
                 np.array([[58,43],[49,21],[32,18],[13,31],[-16,53],[-42,54],[-68,57]]),x)
                 +V(0,-up*15),13,1.03)
        wave(mix(np.array([[-49,75],[-62,91],[-86,99],[-96,123],[-77,141]]),
                 np.array([[6,73],[-24,86],[-62,87],[-87,104],[-91,134]]),x),10,.92)
    # The back rolls into view from the left. Limit the transition
    # to a narrow band so two directions never cover the entire crown.
    def coverage(mark):
        x=(mark.xy.mean(axis=0)-p.origin)@p.axes[0]/p.scale
        return ease(302*rear-x,117,185)
    for mark in p.current.marks[first:]: mark.opacity=1-coverage(mark)
    if rear:
        start=len(p.current.marks)
        # Tuck the lower ends first, then sweep shorter layers over them.
        # Stagger the turns and vary the radius and length of each lock.
        p(curve([(-105,96),(-52,115),(24,134),(91,96),(81,179),(-71,184)],True),0,0,217,.24)
        shift=V(-19*ease(a,177,104),0)
        locks=[
          ([(-91,88),(-88,123),(-62,145),(-38,155),(-23,178)],16),
          ([(93,84),(88,117),(68,139),(43,146),(31,171)],17),
          ([(-57,100),(-42,128),(-16,144),(-6,158),(-10,181)],19),
          ([(67,110),(48,133),(22,142),(11,162),(17,183)],16),
          ([(-95,69),(-98,101),(-82,121),(-55,130),(-43,150)],16),
          ([(77,55),(86,82),(93,102),(82,127),(62,134)],13),
          ([(-48,55),(-62,92),(-47,113),(-17,126),(-3,153)],22),
          ([(42,63),(53,89),(50,111),(24,134),(13,159)],21),
          ([(-33,13),(-58,36),(-69,65),(-83,86),(-84,107)],17),
          ([(31,8),(59,34),(64,65),(79,83),(82,106)],18),
          ([(8,1),(-25,20),(-39,48),(-41,79),(-22,109)],24),
          ([(1,0),(30,19),(41,46),(37,79),(17,107)],22),
          ([(8,8),(-7,40),(-6,69),(7,91),(4,126)],20)]
        for i,(lock,width) in enumerate(locks):
            q=np.array(lock,float)+shift
            q[:,0]+=np.array([0,3,8,4,-6])*sin(i*2.3)
            q[:,1]+=np.array([0,3,-4,3,-1])*cos(i*1.55)
            wave(q,width,.81,soft=True)
        # Short fibres bridge overlaps and obscure the joins of the rolls.
        for x,y,dx,dy in [(-82,87,18,47),(-54,116,35,34),(-37,135,24,32),
                          (63,106,-34,25),(82,120,-27,28),(24,130,-13,41),
                          (-22,52,19,57),(29,83,-16,37),(-28,96,33,51)]:
            for i in range(12):
                offset=shift+V(x+rng.uniform(-9,9),y+rng.uniform(-9,9))
                p(curve([(0,0),(dx*.25,dy*.45),(dx,dy)])+offset,.82,int(rng.uniform(149,231)))
        for i in range(23):
            x=rng.uniform(-58,52)
            y=178-abs(x)*.2+rng.uniform(-6,6)
            p(curve([(x*1.32,y-22),(x*.98,y-10),(x*.84,y)])+shift,.78,int(rng.uniform(136,202)))
        for mark in p.current.marks[start:]: mark.opacity*=coverage(mark)
    p.clip=None
    for i in range(0,len(outline)-14,9):
        segment=outline[i:i+14]
        if segment[0,1]<42: continue
        normal=unit(rot(segment[-1]-segment[0]))
        loose=segment+np.sin(np.linspace(0,pi,14))[:,None]*normal*rng.uniform(-3.8,4.2)
        p(loose,.66*(1-rear),int(rng.uniform(112,165)))

def portrait(parts,origin,scale,a,woman,up,right,down):
    # Near jaw, chin pad, lower lip, upper lip, nose, bridge, brow, cranium.
    profile=key(a,
        [(-59,78),(-58,121),(-51,154),(-37,173),(-17,192),(-4,197),(12,196),(28,185),
         (36,174),(44,163),(49,155),(52,147),(54,139),(56,131),(57,122),(58,109),(58,95),(56,68),(42,39),(0,22),(-45,42)],
        [(-49,85),(-41,122),(-32,151),(-18,169),(12,190),(29,195),(42,193),(49,185),
         (52,171),(55,163),(56,156),(59,149),(61,139),(64,130),(63,119),(60,108),(62,94),(56,66),(40,36),(-7,23),(-45,47)],
        [(-24,80),(-2,128),(10,146),(23,159),(53,174),(66,179),(75,177),(76,171),
         (74,165),(78,161),(76,155),(79,151),(76,138),(86,135),(88,129),(73,109),(73,91),(63,67),(41,34),(-1,25),(-46,52)],
        [(0,77),(30,128),(37,148),(44,159),(56,171),(65,175),(71,174),(72,169),
         (71,164),(74,159),(73,153),(76,149),(74,137),(80,134),(81,129),(74,108),(75,91),(67,68),(47,36),(0,21),(-46,50)],
        [(-50,68),(-51,115),(-48,130),(-41,136),(-18,145),(-5,148),(13,149),(26,147),
         (38,143),(44,139),(51,132),(55,127),(57,118),(59,107),(58,100),(56,93),(55,82),(53,68),(38,44),(0,22),(-41,42)])
    if woman:
        profile[1:5,0]-=[5,7,7,5]
        profile[6:13,0]+=np.array([4,6,6,7,6,5,5])*(1-clamp(a/90))
        profile[3:9,1]-=[0,2,4,4,2,1]
        profile[13:15,1]-=3
    # Keep the angle of the mandible below the ear. The pad has width
    # even when the far corner of the jaw turns away.
    if woman:
        profile[1:9,0]+=V(-2,-3,-2,-1,0,3,3,2)*(1-clamp(a/90))
        profile[2:9,1]-=V(1,3,3,1,0,0,1)*(1-clamp(a/90))
        profile[3:8,1]+=V(3,4,4,3,1)*sin(radians(a))
        profile[2:8,0]+=V(-2,-3,-2,1,2,1)*sin(radians(a))
        profile[2:8,1]+=V(4,3,2,2,1,0)*sin(radians(a))
    else:
        profile[1:10,0]+=V(2,1,-3,-3,-5,1,4,4,1)*(1-clamp(a/80))
        profile[2:10,1]+=V(4,1,-3,2,1,-3,0,2)*(1-clamp(a/80))
        profile[3:8,1]+=V(-1,3,6,4,0)*sin(radians(a))
        profile[3:8,0]+=V(-1,-1,0,2,1)*sin(radians(a))
    profile[1:18,1]-=up*np.array([3,10,21,33,36,36,35,32,33,34,36,38,43,43,36,34,29])
    if up<0:
        profile[1:18,1]+=up*np.array([5,7,9,18,22,22,20,18,20,20,20,20,20,20,16,16,14])
    if up>0:
        profile[2:9,1]-=up*V(3,6,9,11,10,6,3)
    if up>0:
        profile[0,1]-=up*29
        profile[17:,1]-=up*8
        profile[18:,1]+=up*20
        profile[1:9,1]+=up*V(-4,4,4,0,0,1,5,3)
    p=Pen(parts,origin,scale,right,down)
    if up>0 and a<48:
        lift=up*clamp(1-a/48)
        jaw=np.array([[-57,112],[-50,148],[-38,161],[-18,170],[-1,173],[18,170],[38,159],[50,145]])
        if woman: jaw[:,0]=jaw[:,0]*1.06
        profile[1:9]=mix(profile[1:9],jaw,lift)
        profile[9:13,0]=mix(profile[9:13,0],np.array([51,53,55,56])*(1.05 if woman else 1),lift)
        profile[9:17,1]=mix(profile[9:17,1],V(132,126,120,113,106,99,86,72),lift)
        profile[17:]=mix(profile[17:],np.array([[55,44],[35,19],[0,11],[-46,21]]),lift)
    skin=curve(profile,True,.76)
    skin_tone(p,'head','head',skin,woman,254)
    if not woman:
        p.clip=p.map(skin)
        graphite(p,[*profile[1:7],profile[5]+V(-3,-7),profile[3]+V(12,-5),profile[1]+V(9,-13)],178,.57*ease(a,134,99))
        p.clip=None
    p(skin[:9*18+1],2.05,53)
    p(curve(profile[2:8]),1.46,58)
    if not woman and a<143:
        # Lay a tapered patch below the jaw, clipped to the actual neck.
        throat=next(q for q in reversed(parts) if q.name=='skin tone.neck')
        jaw=curve(profile[2:8])
        u=np.linspace(0,1,len(jaw))
        strength=clamp((142-a)/22)
        for extent,grey in [(17,198),(10,187),(5,174)]:
            below=jaw+np.column_stack((-u*8,extent*np.sin(u*pi)**.74))*strength
            throat.marks.append(Mark(p.map(np.vstack((jaw,below[::-1]))),0,0,grey,.32,throat.marks[0].xy))
    if up>0 and a<65:
        amount=up*ease(a,65,29)
        start=len(p.current.marks)
        p.clip=p.map(skin)
        plane=curve([(-51,157),(-28,154),(-5,148),(14,149),(32,155),(51,158)])
        p(np.vstack([plane,curve(profile[2:9])[::-1]]),0,0,226 if woman else 175,.42)
        p(plane[8:-12],.93,139)
        p(curve([(-12,142),(-5,143),(7,142)]),.86,147)
        for mark in p.current.marks[start:]: mark.opacity=amount
        p.clip=None
    if a<110:
        p.clip=p.map(skin)
        face(p,a,woman,up)
        p.clip=None
    p.part('hair')
    if woman: waves(p,a,up)
    else: curls(p,a,up)
    if a<129 or not woman: ears(p,a,woman,up)

def outer_edge(q):
    """At a folded knee or elbow, discard the interior loop of the seam."""
    polygon=Polygon(q)
    if polygon.is_valid: return q
    clean=polygon.buffer(0)
    if clean.geom_type!='Polygon': clean=max(clean.geoms,key=lambda g:g.area)
    return np.array(clean.exterior.coords)

def trouser(parts,J,P,side,woman,far):
    j='hip'+side
    a,b,c=[P(J[k+side])*1000 for k in ('hip','knee','ank')]
    d,e=unit(b-a),unit(c-b)
    n,m=rot(d),rot(e)
    bend=np.dot(n,m)
    k=unit(n+m)
    cuff=c-e*(62 if woman else 16)
    w=66 if woman else 79
    def edge(s):
        if bend<.77:
            inner=(e@n)*s>0
            r=w*.83*s
            apex=b+k*r*(1 if not inner else min(2.4,1/max(.15,n@k)))
            bent=[a-d*47+n*s*w,a+.36*(b-a)+n*s*w]+(
                [apex] if inner else [b-d*48+n*r,b+n*r,apex,b+m*r,b+e*48+m*r])+[
                mix(b,cuff,.71)+m*r,cuff-e*30+m*r*.92,cuff+m*r*.84]
        straight=[a-d*47+n*(s*w),a+(b-a)*.45+n*(s*w*.99), b-d*66+n*(s*w*.78),
                b-d*13+k*(s*w*.83),b+k*(s*w*.79),b+e*24+m*(s*w*.84),
                mix(b,cuff,.38)+m*(s*w*.82),cuff-e*99+m*(s*w*.77),
                cuff-e*53+m*(s*w*.735),cuff-e*30+m*(s*w*.754),cuff+m*(s*w*.71)]
        q=resample(curve(straight,tension=.65),45)
        if bend<.77: q=mix(q,resample(curve(bent,tension=.65),45),ease(bend,.77,.15))
        return list(q)
    p=Pen(parts,V(0,0),.001)
    p.part('trousers.'+side,j)
    outline=outer_edge(curve(edge(-1)+[cuff+e*6]+edge(1)[::-1],True,.65))
    # Close the narrow notch between the inside knee and a doubled-back cuff.
    tuck=14*ease(np.linalg.norm(cuff-b),177,72)*ease(bend,.48,-.33)
    if tuck>1e-4:
        cloth=Polygon(outline).buffer(tuck).buffer(-tuck)
        outline=np.array(cloth.exterior.coords)
    p.clip=p(outline,5.6,77,232 if far else 241,.54 if far else .43)
    # In deep foreshortening the knee and cuff share the same narrow
    # strip of paper. Shorten crease lengths with available shin length.
    length=np.linalg.norm(cuff-b)
    space=ease(length,60,257)
    shin=e*min(1,length/238)
    p.lines([curve([a+n*17,mix(a,b,.53)+n*29,b-n*15,b+shin*126-m*22]),
             curve([b-d*44-n*43,b+k*6,b-shin*16+m*37]),
             curve([cuff-shin*38-m*54,cuff-shin*58-m*9,cuff-shin*95+m*11])],2.4,137)
    detail=len(p.current.marks)
    p(curve([b+m*48,b+shin*22,b+shin*98-m*42]),2.4,137)
    p(curve([cuff-shin*37+m*52,cuff-shin*32+m*12,cuff-shin*23-m*25]),2.4,137)
    p(curve([cuff-shin*73-m*48,cuff-shin*104-m*17,cuff-shin*146+m*5,cuff-shin*88-m*25],True),0,0,None,.59)
    p(curve([b+m*55,b+shin*65+m*38,b+shin*122-m*15,b+shin*51],True),0,0,None,.54)
    p(curve([cuff-shin*68+m*52,cuff-shin*106+m*24,cuff-shin*185+m*41]),2.7,135)
    p(curve([cuff-shin*47-m*44,cuff-shin*85-m*18,cuff-shin*159+m*25]),2.4,146)
    p(curve([b-d*19-k*49,b+shin*9-k*52,b+shin*53+k*27,b+shin*17-k*22],True),0,0,None,.7)
    for mark in p.current.marks[detail:]: mark.opacity=space
    if not woman:
        p(curve([b-d*81-n*53,b-d*12-k*39,b+shin*25+m*38,b-k*8],True),0,0,220,.64)
        p(curve([b-d*67-n*52,b-d*9-n*16,b+shin*18+m*31]),2.6,108)
        p(curve([cuff-shin*63+m*47,cuff-shin*36+m*4,cuff-shin*15-m*47,cuff-shin*23+m*13],True),0,0,222,.56)
        p(curve([cuff-shin*21-m*52,cuff-shin*37-m*3,cuff-shin*20+m*59]),2.8,98)

def shoe(parts,J,P,side,woman):
    """Project one last from the ankle. A heel can turn past vertical.
    The body's right axis keeps the instep on the right side of the sole."""
    a=J['ank'+side]
    v=J['_view']
    f=unit(J['toe'+side]-J['heel'+side])
    r=unit(J['r']-f*(J['r']@f))
    u=unit(np.cross(f,r))
    width=.89 if woman else 1.
    X,Y,Z=P(r)*width,P(f)*(.92 if woman else 1.),P(u)
    def at(x,y,z):
        return x*X+y*Y+z*Z
    # Each transverse section has a station, half width, top and bottom.
    stations=[(-63,5,-35,-66),(-58,29,-13,-69),(-43,43,6,-70),
              (-17,48,14,-70),(10,47,15,-70),(39,43,30,-66),
              (68,46,10,-63),(99,54,-15,-67),(127,57,-24,-70),
              (152,54,-27,-69),(176,42,-31,-66),(189,25,-40,-62),(194,4,-47,-58)]
    def hull(points):
        q=cv2.convexHull(np.array(points,np.float32)).reshape(-1,2)
        return np.vstack((q,q[0])).astype(float)
    sole=[]
    sections=[]
    for y,w,h,z in stations:
        h=(h*.78-14) if woman else h
        ring=[]
        for d in (-1,1):
            sole.extend([at(w*d,y,z),at(w*d,y,z+13)])
            ring.extend([at(w*d,y,z),at(w*d,y,z+13),at(.96*w*d,y,z+20),
                         at(.83*w*d,y,h-13),at(.52*w*d,y,h)])
        sections.append(ring)
    along=unit(P(J['knee'+side]-a))
    p=Pen(parts,P(a),.001)
    p.part('shoes.'+side,'ank'+side)
    if woman:
        p(curve([along*82-rot(along)*31,along*80+rot(along)*30,
                 -along*31+rot(along)*33,-along*31-rot(along)*32],True,.25),4,89,248,.2)
    else:
        # The leather collar sits under the trouser break, even if the
        # shank points almost into the lens. Leave room for the ankle bone.
        for d in (-1,1):
            sections[3].extend([along*38+rot(along)*32*d,along*14+rot(along)*39*d])
    # Bridge adjacent cross sections only, retaining the dip between
    # tongue and toe box and the slight rise under the arch.
    shell=unary_union([Polygon(hull(l+r)) for l,r in zip(sections,sections[1:])])
    outline=np.array(shell.buffer(3,quad_segs=3).buffer(-3,quad_segs=3).exterior.coords)
    p.clip=p(outline,5.3,67,241,.39)
    flank=v@r
    for d in (-1,1):
        visible=ease(d*flank,.12,.69)
        p(curve([at(41*d,-45,-12),at(46*d,-15,-26),at(44*d,5,-52)]),2.7*visible,114)
        p(curve([at(44*d,62,-51),at(48*d,83,-27),at(26*d,118,-24)]),2.5*visible,119)
        p(curve([at(42*d,-41,4),at(47*d,-8,-4),at(41*d,29,15)]),3.1*visible,93)
    back=ease(-v@f,.15,.81)
    p(curve([at(-39,-47,-33),at(0,-64,-26),at(39,-47,-33)]),2.7*back,110)
    if not woman:
        seen=ease(v@u,-.35,.12)*ease(v@f,-.81,-.09)
        for i in range(4):
            y=41+12*i
            z=22-9*i
            p(curve([at(-29,y-5,z-7),at(0,y+2,z+2),at(29,y+6,z-9)]),3.9*seen,64)
            p(curve([at(-27,y+6,z-9),at(0,y,z),at(28,y-3,z-6)]),2.2*seen,93)
            for d in (-1,1):
                p.oval(*at(24*d,y,z-3),3,3,2*seen,78)
    # Side of the welt. On the upper side its far edge disappears under
    # the vamp. The underside gains width through the same projection.
    bottom=-v@u
    rim=hull(sole)
    under=ease(bottom,-.02,.25)
    p(rim,4.2,74,222,.34)
    p.current.marks[-1].opacity=under
    for d in (-1,1):
        edge=[at(w*d,y,z+13) for y,w,h,z in stations]
        foot=[at(w*d,y,z) for y,w,h,z in stations]
        p(curve(edge+foot[::-1],True,.48),3.6,79,219,.36)
        p.current.marks[-1].opacity=(1-under)*ease(d*flank,.15,.72)
    # Short horizontal counter welt on end views.
    y0=mix(191,-61,ease(-v@f,-.2,.2))
    p(curve([at(-48,y0*.79,-50),at(0,y0,-55),at(48,y0*.79,-50)]),3.8,82)
    p.current.marks[-1].opacity=(1-under)*ease(abs(v@f),.46,.86)
    p(curve([at(-42,y0*.76,-52),at(0,y0,-56),at(42,y0*.76,-52),
             at(42,y0*.79,-67),at(0,y0,-69),at(-42,y0*.79,-67)],True,.39),2.7,83,213,.36)
    p.current.marks[-1].opacity=(1-under)*ease(abs(v@f),.44,.88)
    # The tread turns in front of the cuff when the heel lifts.
    start=len(p.current.marks)
    p(curve([at(-34,-48,-70),at(0,-57,-70),at(34,-48,-70),
             at(38,9,-70),at(0,15,-70),at(-38,9,-70)],True,.5),3.5,98,211,.44)
    p(curve([at(-40,82,-67),at(0,89,-68),at(40,82,-67),at(47,133,-70),
             at(36,161,-69),at(0,183,-65),at(-38,162,-69),at(-46,126,-70)],True),3.4,91,217,.4)
    for y,w in [(103,39),(119,41),(135,41),(150,36),(164,25)]:
        p(curve([at(-w,y,-70),at(0,y+6,-70),at(w,y,-70)]),2.4,113)
    for mark in p.current.marks[start:]: mark.opacity=ease(bottom,.22,.62)
    # The visibly turning bottom covers the far edge of the cuff.
    # It uses the very same projected welt and never replaces the upper.
    sole=Part('tread.'+side,'ank'+side,0)
    sole.marks.append(Mark(p.map(rim),.0042,72,222,.34,p.clip,ease(bottom,.20,.74)))
    sole.marks.extend(p.current.marks[start:])
    del p.current.marks[start:]
    return sole

def legs(parts,J,P,woman):
    v=J['_view']
    for i,s in enumerate(sorted('LR',key=lambda s:v@(J['hip'+s]+J['knee'+s]+J['ank'+s]))):
        tread=shoe(parts,J,P,s,woman)
        trouser(parts,J,P,s,woman,i==0)
        parts.append(tread)

def _contact(parts,base,side,woman,wrist,e,centre,along,across,amount,holding):
    """Draw in a palm frame. For a grip the second axis runs down the
    shaft, and x=0 is the centre of the 26 mm cylinder. The guide/prop
    can pass between the palm and the returning fingers.
    """
    light,mid,shade=(249,231,211) if woman else (214,194,176)
    p=Pen(parts,centre*.001,.001,along,across)
    p.part(('grip.' if holding else 'rest.')+side,'hand'+side)
    if holding:
        shape='M-41 -29 Q-28 -49 -6 -44 Q23 -45 31 -34 Q43 -23 34 -9 Q42 4 34 12 Q38 25 29 30 Q26 44 7 44 Q-20 45 -40 27'
    else:
        shape='M-52 -24 Q-35 -37 -10 -35 Q7 -36 21 -28 L56 -13 Q69 -5 62 3 Q74 16 59 19 Q59 31 46 31 Q40 42 25 39 L-8 30 Q-37 29 -52 21'
    # Join the palm to the two corners of the wrist inside the cuff.
    axes=p.axes
    axis=rot(e)*np.linalg.det(axes)
    ends=np.array([wrist-e*22-axis*29,wrist-e*22+axis*29])
    q=path(shape)@axes+centre
    outline=curve([ends[0],mix(ends[0],q[0],.6),*q,mix(q[-1],ends[1],.4),ends[1]],False,.3)
    if holding:
        # As the prop rolls, the projecting wrist can be on either side
        # of the fist. Wrap the palm around both instead of crossing itself.
        hull=cv2.convexHull(np.vstack((q,ends,centre+V(-43,7)@axes)).astype('float32')).reshape(-1,2)
        # Start at the same radial seam throughout the roll. Selecting a
        # nearest hull vertex jumps as the wrist recedes inside the palm.
        if np.linalg.det(axes)<0: hull=hull[::-1]
        ray=unit(ends[0]-centre)
        offsets=(hull-centre)@rot(ray)
        nxt=np.roll(offsets,-1)
        ix=np.flatnonzero((offsets>=0)!=(nxt>=0))
        t=offsets[ix]/(offsets[ix]-nxt[ix])
        hits=mix(hull[ix],hull[(ix+1)%len(hull)],t[:,None])
        index=np.argmax((hits-centre)@ray)
        outline=np.vstack([hits[index],np.roll(hull,-ix[index]-1,axis=0),hits[index]])
    # The palm turns over during the reach. Match the direction of the
    # wrist seam before interpolating its two endpoints.
    for part in base:
        for mark in part.marks:
            if mark.clip is None:
                old=mark.xy*1000
                if cv2.contourArea(old.astype("float32"),oriented=True)*np.linalg.det(axes)<0:
                    old=old[::-1]
                edge=mix(resample(old,129),resample(outline,129),amount)
                mark.xy=np.vstack((edge,edge[0]))*.001
            else:
                mark.opacity*=1-amount
                mark.clip=base[0].marks[0].xy
    if amount<1:
        p.clip=base[0].marks[0].xy
    if holding:
        p('M-36 -21 Q-21 -38 4 -29 L14 32 Q-18 49 -38 21',0,0,mid,.34)
        # Taper the little finger and roll each pad a different distance
        # past the centre line. Soft short ellipses describe the nails.
        for i,(x,y,w,r) in enumerate([(-18,32,46,10),(-21,13,55,11),(-23,-7,60,12),(-21,-27,55,12)]):
            pts=[(x+5,y-r+2),(x+w-12,y-r-2),(x+w,y-r*.48),
                 (x+w+1,y+3),(x+w-6,y+r-1),(x+11,y+r),(x,y+5),(x-1,y-2)]
            p(curve(pts,True),2.9,78,light-3+i,.14)
            p(curve([(x,y+2),(x+8,y+r-3),(x+w-6,y+r-3),(x+19,y+r-6)],True),0,0,mid,.26)
            p(curve([(x+16,y-6),(x+5,y-5),(x+3,y+2),(x+12,y+5),(x+16,y+4)]),1.45,128)
            p(curve([(x+w-17,y-8),(x+w-15,y-3),(x+w-16,y)]),1.38,132)
        thumb='M-43 19 C-43 0 -41 -24 -25 -36 Q-16 -43 -5 -42 L18 -32 Q30 -24 19 -15 Q12 -11 2 -16 L-13 -20 Q-22 9 -36 12'
        p(path(thumb)+[2,4],0,0,shade,.33)
        p(thumb,2.75,69,light,.14)
        p('M5 -36 Q14 -34 20 -28 Q24 -18 14 -18 L3 -23 Q0 -29 5 -36',1.5,120)
        p('M-27 -19 Q-23 -22 -14 -21',1.7,100)
        p('M-35 5 Q-25 4 -20 -9',1.65,112)
    else:
        p('M-42 -8 Q-22 0 5 15 L46 29 Q41 40 27 37 L-4 28 Q-29 26 -42 15',0,0,mid,.21)
        for i,(x,y) in enumerate([(62,3),(59,19),(46,31)]):
            p(curve([(x,y),(x-9,y-5),(21-i*5,y-14),(5-i*6,y-18)]),2.5,78)
            p(curve([(x-4,y-9),(x-6,y-13),(x-14,y-15),(x-16,y-10),(x-11,y-7)]),1.52,128)
            p(curve([(x-13,y-10),(x-9,y-8),(x-8,y-5)]),1.4,125)
            p(curve([(7-i*7,y-19),(12-i*7,y-22),(17-i*7,y-20)]),1.8,128)
        thumb='M-45 -10 Q-28 -39 -9 -37 Q14 -39 30 -26 Q36 -16 25 -13 C17 -12 6 -19 -1 -15 Q-10 -3 -21 -2'
        p(path(thumb)+[1,5],0,0,shade,.32)
        p(thumb,2.65,75,light,.12)
        p('M-28 -18 Q-15 -13 -12 -9',1.6,116)
        p('M14 -31 L24 -29 Q32 -23 26 -18 L13 -19 Q9 -24 14 -31',1.45,121)
        p('M-36 11 Q-19 19 -1 15',1.65,126)
    p.fade(amount)

def arm(parts,J,P,side,woman,a_view,far,running,openness):
    a,b,c=[P(J[k+side])*1000 for k in ('sh','el','hand')]
    seated=J['_seated']
    shaft=J['_shafts'].get(side)
    close=J['_contact'].get(side,1.) if shaft is not None else 0.
    target=c.copy()
    if seated and woman:
        c-=P(UP)*seated*(1-close)*48
    if seated and not woman:
        separation=(J['handR']-J['handL'])@J['r']
        rub=ease(separation,.29,.14)*seated*(1-close)
        # Allow the palms to slide past one another without colliding cuffs.
        side_axis=1 if side=='R' else -1
        gap=.36*(.196-separation)
        c+=P(J['r']*side_axis*gap-UP*(.038+.012*side_axis))*1000*rub
    # Project the wrist setback with the forearm. Near end-on, let the
    # knuckles cover the cuff instead of shortening the forearm to zero.
    if close:
        c-=close*.255*(c-b)
    facing=abs(J['_view']@J['f'])
    d,e=unit(b-a),unit(c-b)
    if close:
        # Looking almost along a forearm, its screen direction can turn
        # through half a circle in a frame. Roll the cuff with the upper
        # sleeve here. Neither joint nor grip centre is displaced.
        foreshortened=ease(np.linalg.norm(c-b),186,64)
        e=unit(c-b+d*(133*close*foreshortened))
        c-=e*close*foreshortened*26
    n,m=rot(d),rot(e)
    k=unit(n+m)
    width=49 if woman else 57
    s=-1 if side=='R' else 1
    hand_sign=s
    if a_view>90: s=-s
    p=Pen(parts,V(0,0),.001)
    p.part('sleeve.'+side,'sh'+side)
    def edge(sign):
        r=width*sign
        if d@e<.94:
            inner=(e@n)*sign>0
            apex=b+k*r*(1 if not inner else min(1.9,1/max(.1,n@k)))
            bent=[a+d*14+n*r*.85,mix(a,b,.34)+n*r]+(
                [apex] if inner else [b-d*52+n*r,b+n*r,apex,b+m*r,b+e*40+m*r*.97])+[
                mix(b,c,.75)+m*r*.99,c-e*10+m*r*.95]
        long=[a+d*15+n*r*.85,mix(a,b,.32)+n*r,mix(a,b,.67)+n*r*.93,
                b-d*35+n*r*.94,b+k*r*1.09,b+e*42+m*r*.99,
                mix(b,c,.62)+m*r*1.02,c-e*41+m*r*.95,c-e*10+m*r*.99]
        q=resample(curve(long),23)
        if d@e<.94: q=mix(q,resample(curve(bent),23),ease(d@e,.94,.55))
        if close:
            # The folded forearm sits in front of the elbow. End both
            # upper seams under the cuff as the visible forearm shrinks.
            short=curve([a+d*14+n*r*.85,mix(a,c,.38)+n*r,
                         c-e*46+m*r*.93,c-e*12+m*r*.91])
            q=mix(q,resample(short,23),close*foreshortened)
        return list(q)
    # The outer seam starts under the collar, crosses the shoulder and
    # continues around the elbow. The inside edge fades before the shoulder.
    chest=P((J['shL']+J['shR'])*.5)*1000
    outward=1 if n@V(s,-.6)>0 else -1
    outer,inner=edge(outward),edge(-outward)
    high=chest+V(s*(68 if woman else 78),-77 if woman else -86)
    slope=ease(facing,.24,.84)
    # Draw an edge of constant topology. Collapse the shoulder extension
    # onto a short arc as we look down the shoulder axis.
    middle=mix(high,a,.71-.02*running)+V(s*(1+4*running),-14+running)
    outer[0]=mix(outer[0],a+d*30+n*width*outward*.76,slope)
    inner[0]=mix(inner[0],a+d*61-n*width*outward*.84,slope)
    ridge=mix(a+n*width*outward*.41-d*4,mix(middle,outer[0],.63)-d*10,running)
    across=n*outward*width
    root=mix(np.array([a-d*26,a-d*22+across*.36,a-d*13+across*.69]),
             np.array([high,middle,ridge]),slope)
    last=mix(a-d*15-across*.67,a-d*6-across*.8,slope)
    silhouette=curve(list(root)+outer+[c+e*4]+inner[::-1]+[last],True,.76)
    shell=outer_edge(silhouette)
    p.clip=p(shell,0,0,247 if far else 250,.36)
    if len(shell)==len(silhouette):
        p(silhouette[:-27],5.35,73)
    else:
        p(shell,4.9,76)
    # Pull along the outside of the elbow. Gather short converging
    # creases at the compressed edge, giving them a shaded underside.
    pinch=clamp((1-d@e)*.89)
    turn=np.tanh(5*(e@n))
    inside=n*turn-across*(1-abs(turn))/width
    fore=m*turn-m*outward*(1-abs(turn))
    root=b+inside*width*.74
    p(curve([a+d*56-across*.28,mix(a,b,.62)-across*.72,b-inside*37-d*37]),2.53,126)
    p(curve([a+d*95-across*.50,b-d*115-across*.77,b-d*34-inside*34,b-d*98-across*.4],True),0,0,234,.43)
    p(curve([b+e*74-fore*45,mix(b,c,.53)-fore*34,c-e*56+fore*18]),2.4,129)
    for i,offset in enumerate((-36,-10,16)):
        start=root+d*offset*(1-.38*pinch)
        tip=b+e*(i*29-9)-fore*(21+12*(1-i))
        bend=mix(start,tip,.43)+d*(6+pinch*9)-inside*9
        p(curve([start,bend,tip,bend+d*(5+i*2)],True),0,0,227,.49+.14*pinch)
        p(curve([start,bend,tip]),2.5+i*.33,121-i*7)
    p(curve([c-e*123+m*38,c-e*93+m*7,c-e*76-m*46]),2.6,123)
    p(curve([b+e*58+fore*36,b+e*91+fore*43,c-e*92+fore*11,b+e*120+fore*16],True),0,0,None,.5)
    p.clip=None
    start=len(parts)
    h=Pen(parts,c/1000,.001,-m*hand_sign,e)
    # Match thumb web, fingertips, knuckles and wrist independently.
    fist=['M-34 -24 L-42 26 Q-51 43 -46 66','M-46 66 Q-43 92 -35 99 Q-30 106 -23 105 L-19 102',
          'M-19 102 Q-17 111 -12 115 Q-8 119 3 117',
          'M3 117 Q12 119 14 115 Q30 118 32 105 Q46 102 44 86 L38 47 Q36 38 29 30 L28 -22']
    open_hand=['M-31 -26 C-28 14 -46 35 -42 77','M-42 77 L-38 107 Q-28 123 -23 106 L-22 74',
               'M-22 74 Q-8 85 -13 124 L-29 149 Q-34 161 -21 158',
               'M-21 158 Q-9 157 -6 149 Q3 150 10 138 Q20 137 26 119 L39 76 Q38 50 30 30 L30 -26']
    line=np.vstack([mix(resample(x,30),resample(y,30),openness) for x,y in zip(fist,open_hand)])
    # Roll the silhouette around the wrist as we see the far side.
    reverse=ease(a_view,68,112)
    line=resample(line,141)
    profile=resample('M-31 -24 L-39 26 Q-52 39 -46 70 Q-44 88 -29 99 Q-25 112 -10 109 Q-1 122 13 112 Q27 115 32 98 Q42 91 38 63 L31 29 L32 -23',141)
    long_profile=resample('M-31 -24 Q-31 14 -39 39 Q-44 67 -35 83 L-25 89 Q-28 109 -15 129 Q-8 140 -2 136 Q10 143 16 131 Q25 131 29 113 L37 86 Q39 51 29 16 L30 -23',141)
    across=mix(profile,long_profile,openness)
    line=mix(line,line[::-1]*[-1,1],reverse)
    line=mix(line,across,4*reverse*(1-reverse))
    line[:,1]-=np.maximum(0,line[:,1]-77)*openness*.15
    outline=outer_edge(np.vstack([line,line[0]]))
    skin_tone(h,'hand.'+side,'hand'+side,outline,woman)
    h(outline,5,65)
    h.clip=h.map(outline)
    # One palm plane runs from wrist to the arc of knuckles. Stagger the
    # finger joints and carry the thumb over them as the grasp closes.
    roll=4*reverse*(1-reverse)
    def orient(front,side,rear=None):
        q=resample(front,45)
        return mix(mix(q,resample(rear,45) if rear else q*[-1,1],reverse),resample(side,45),roll)
    plane=orient('M-29 9 Q-11 22 4 43 Q23 59 32 46 L38 86 Q0 61 -17 94 Q-26 41 -29 9',
                 'M-28 9 Q-8 28 -3 51 L31 62 L22 103 Q9 85 -23 84 Q-31 56 -28 9')
    h(plane,0,0,238 if woman else 195,.34)
    h('M-26 12 Q-10 24 -9 41 L-14 55',1.87,137)
    h('M22 6 Q21 35 28 55',1.9,128)
    for i,(closed,relaxed,edge) in enumerate([
        ('M-22 74 Q-24 91 -19 102','M-18 80 Q-6 101 -16 116 L-27 139','M-20 82 Q-18 108 -6 132'),
        ('M-3 75 Q8 96 3 117','M3 80 Q9 98 -1 116 L-19 142','M-3 78 Q7 103 4 113 L1 136'),
        ('M20 69 Q30 92 24 109','M20 77 Q24 99 15 114 L-4 139','M16 71 Q24 96 20 110 L12 131')]):
        a0=orient(closed,closed)
        a1=orient(relaxed,edge)
        h(mix(a0,a1,openness),3.1,84)
        arch=V(i*17-16,72-i*4)
        h(curve([arch+(-5,3),arch+(0,-2),arch+(6,0)]),1.91,121)
    closed=orient('M-42 44 C-29 35 3 43 14 60 Q24 80 4 82 Q-13 72 -27 75 L-39 86',
                  'M-45 42 Q-25 30 -5 44 L20 63 Q25 81 9 83 L-15 71 Q-24 71 -31 85')
    relaxed=orient('M-37 36 Q-21 39 -20 65 L-21 91 Q-26 110 -35 101 L-41 78',
                   'M-36 35 Q-13 46 -12 59 L-12 84 Q-13 98 -25 92 L-38 77')
    thumb=mix(closed,relaxed,openness)
    h(thumb+[2,6],0,0,230 if woman else 172,.31)
    h(thumb,3.58,76,250 if woman else 216,.11)
    nail=thumb[22:30]
    h(mix(nail,thumb[38:30:-1],.32),1.63,124)
    base=parts[start:]
    depth=1-.38*close*foreshortened if close else 1
    cuff=Pen(parts,c/1000,.001,m,e*depth)
    cuff.part('cuff.'+side,'hand'+side)
    w=width+2
    cuff(curve([(-w,-53),(-5,-67),(w,-52),(w,0),(0,-12),(-w,1)],True,.38),4.7,80,249,.23)
    cuff(curve([(-w,-45),(-5,-60),(w,-46)]),2.2,151)
    if woman: cuff.oval(33*hand_sign*(1-2*reverse),-35,10,11,3.6,85,219)

    if seated:
        # Settle the palms on the lap. Aim the fingertips inwards, then
        # let the raised hand slide across the other as the joints move.
        direction=unit(P(J['f']*.082+J['r']*hand_sign*.133-UP*.065))
        across=rot(direction)
        across*=-hand_sign
        centre=c+direction*66
        _contact(parts,base,side,woman,c,e,centre,direction,across,seated,False)
    if close:
        d=unit(P(shaft))
        if np.linalg.norm(d)<.001: d=V(0,1)
        if seated:
            for m in parts[-1].marks: m.opacity*=1-close
        _contact(parts,base,side,woman,c,e,target,-rot(d)*hand_sign,d,close,True)

def buttons(p,x,ys,woman):
    for i,y in enumerate(ys):
        r=12 if woman else 10
        p.oval(x,y,r*.9,r,3.8,81,226,.3)
        p.oval(x,y,r*.55,r*.64,1.5,139)
        p.oval(x-2,y,1.4,2,1,86,97)
        p.oval(x+2,y,1.4,2,1,86,97)

def _kick(joints,side):
    """Backward reach starts the lift before the ankle folds up."""
    offset=np.asarray(joints['hip'])-joints['ank'+side]
    reach=offset@joints['f']
    folded=clamp((.80-offset[1])/.46)
    return reach,folded

def hem_lifts(poses,fps=24):
    """Return one L/R lift dictionary per pose, in actor coordinates.
    Supply consecutive joint dictionaries at the given rate, including the
    poses between held drawings. No camera or persistent state required.
    """
    poses=list(poses)
    if not np.isfinite(fps) or fps<=0: raise ValueError('expected positive fps')
    result=[{} for _ in poses]
    for side in 'LR':
        force=[]
        for j in poses:
            reach,folded=_kick(j,side)
            force.append(ease(reach,.02,.57)*(.12+.88*folded))
        # A rising shin catches the cloth above its edge. The panel is
        # already moving on approach and takes longer to fall free.
        response=[]
        for i in range(-1,len(result)+1):
            values=[]
            for k in range(max(0,i-int(.25*fps)),min(len(force),i+int(.20*fps)+1)):
                dt=(i-k)/fps-.020
                values.append(force[k]*ease(abs(dt),.19 if dt>0 else .145,0))
            response.append(max(values,default=0))
        for i,item in enumerate(result):
            item[side]=float(.28*response[i]+.44*response[i+1]+.28*response[i+2])
    return result

def _panel_lift(joints,side,lifts):
    if lifts is not None and side in lifts:
        value=float(lifts[side])
        if not np.isfinite(value): raise ValueError('expected finite panel lift')
        return clamp(value)
    # A single drawing can use reach as a proxy for the approaching kick.
    reach,folded=_kick(joints,side)
    return (.72*clamp((reach-.09)/.54)+.28*folded)*ease(reach,-.24,.02)

def _lap(J,P,a,sign,woman,lean,pel,hem,end):
    """Unroll the skirt from each side seam over the seat and knee.
    Landmarks are millimetres from the pelvis in the turning view. The seat
    is 100 below the pelvis and its front edge is 230 forward of it.
    """
    front=[(-192,-38),(-207,22),(-226,109),(-224,185),(-186,194),
           (-123,187),(-72,180),(-30,185),(0,181),(39,186),(86,181),
           (135,190),(185,196),(224,182),(226,99),(210,19),(192,-38)]
    quarter=[(-183,-38),(-183,33),(-163,86),(-72,96),(12,94),(73,119),
             (105,187),(164,201),(232,184),(291,175),(340,183),(404,180),
             (456,166),(455,53),(414,-24),(292,-58),(183,-38)]
    profile=[(-154,-38),(-162,31),(-132,88),(-27,96),(118,95),(211,94),
             (246,113),(264,168),(301,196),(347,180),(397,170),(455,178),
             (489,158),(498,59),(459,-38),(323,-65),(154,-38)]
    away=[(-187,-38),(-190,31),(-168,85),(-82,96),(43,96),(124,92),
          (179,103),(213,164),(252,181),(296,167),(350,170),(417,169),
          (457,146),(459,65),(417,-16),(317,-51),(187,-38)]
    back=[(-187,-38),(-202,24),(-208,65),(-196,89),(-163,96),(-120,96),
          (-79,95),(-43,96),(0,96),(46,96),(87,95),(133,96),(161,96),
          (194,91),(210,68),(201,26),(187,-38)]
    q=key(a,front,quarter,profile,away,back)
    size=.91 if woman else 1
    q[:,0]*=size
    # Match the knee line in high views, leaving contact with the seat fixed.
    knee=(P((J['kneeL']+J['kneeR'])*.5-J['hip'])*1000)*[sign,1]
    over=key(a,[0,.45,.84,1,1,1,1,1,1,1,1,1,1,1,.84,.45,0],
             [0,0,0,.12,.34,.49,.6,.81,1,1,1,1,1,1,.94,.6,0],
             [0,0,0,0,.22,.45,.58,.68,.76,.85,.95,1,1,1,1,.63,0],
             [0,0,0,0,0,.25,.45,.7,.8,.9,1,1,1,1,.86,.56,0],np.zeros(17))
    # Resolve camera elevation separately from actual knee bend during descent.
    k=(393 if woman else 439)*sin(radians(a))
    q[:,0]+=over*np.clip(knee[0]-k,-50,60)
    q[:,1]+=over*np.clip(knee[1]-37,-160,78)
    q[:,1]-=np.clip(1-over*2,0,1)*J['_view'][1]*64
    # The same bench supports both figures. Keep the roll at the edge
    # independent of leg length, including the stranger's lower knee.
    support=ease(a,45,90)*ease(a,135,90)
    q[4:8,0]=mix(q[4:8,0],V(118,222,251,269),support)
    q[4:7,1]=mix(q[4:7,1],V(96,95,109)+J['_view'][1]*V(117,220,249),support)
    q=q*[sign,1]+lean
    q[[0,-1]]=lean*(472/510)+np.array([[-pel*size*sign,0],[pel*size*sign,0]])
    edge=curve(q,False,.75)
    def warp(x,y):
        h=np.clip((y-472)/(end-472),0,1)
        u=np.clip(.5+.5*x/(pel+(hem-pel)*h),0,1)
        def along(t):
            return np.stack([np.interp(t,np.arange(len(edge)),v) for v in edge.T],axis=1)
        l,r=along(h*27),along(144-h*27)
        # Both side seams and the scalloped hem constrain the cloth between.
        b=along(27+u*90)-mix(edge[27],edge[117],u[:,None])
        return mix(l,r,u[:,None])+b*h[:,None]**2
    return edge,warp

def coat(parts,J,P,a,woman,sign,running,lifts=None,seated=0):
    sh=(J['shL']+J['shR'])*.5
    sh=mix(sh,J['neck']-.034*unit(J['neck']-J['hip']),.45)
    hip=J['hip']
    base=P(sh)
    lean=(P(hip)-base)*1000
    t=sin(radians(a))
    front=cos(radians(a))
    size=.91 if woman else 1
    lead=max((J['knee'+s]-J['hip'+s])@J['f'] for s in 'LR')
    drive=clamp((lead-.04)*3.2)
    # Follow-through is estimated from the trailing ankle, which lags the
    # pelvis even when the lead knee has already started down.
    stretch=clamp(max((hip-J['ank'+s])@J['f'] for s in 'LR')/.65)
    trail=running*(117+69*drive+88*stretch)*t
    # Use anatomical sides even when the trailing ankle crosses the
    # centre seam in projection. The vent follows the loaded panel.
    rear_view=0 if woman else ease(a,117,155)
    L,R=[rear_view*_panel_lift(J,s,lifts) for s in 'LR']
    push=max(L,R)
    # A very high heel can also push directly into the return of the
    # vent. Localize this fold around the projected calf.
    heels=[]
    for side,amount in zip('LR',(L,R)):
        ankle=P(J['ank'+side]-hip)
        curl=amount*ease(ankle[1],.37,.1)
        if curl: heels.append((ankle[0]*1000,curl))
    drift=-push*t*304*sign+31*(L-R)
    drift*=1-.67*max((curl for _,curl in heels),default=0)
    def warp(pts,fold=True):
        x,y=pts.T
        h=np.minimum(y/510,1)
        flutter=np.clip((y-425)/650,0,1)**1.6
        xx=x*sign*size+lean[0]*h-trail*sign*flutter
        yy=y*size+(lean[1]-510*size)*h-flutter*running*(90-x*.26*t)
        if push:
            across=x*sign
            fall=np.clip((y-500)/565,0,1)
            drop=fall**1.48
            def pull(z):
                # Rise on the inside of the panel and taper into the
                # opposite return of the vent. Leave the free corner low.
                ramp=np.clip((z+124)/170,0,1)
                edge=np.clip((z-54)/188,0,1)
                return ramp*ramp*(3-2*ramp)*(1-.32*edge**2*(3-2*edge))
            height=181*(L*pull(-across)+R*pull(across))
            yy-=drop*height
            xx+=drop*(drift*(1-(across/288)**2)+.10*across*push)
            for centre,curl in heels:
                # A tucked heel pulls the lower outside edge inward too.
                side=np.clip(.5+across*np.tanh(centre/55)/250,0,1)
                xx-=curl*drop**2*side*across*.27
                offset=(xx-lean[0]-centre)/159
                yy-=fall*curl*215*np.exp(-offset**2)
        plain=np.stack([xx,yy],axis=-1)
        if seated and fold and np.any(y>472):
            below=y>472
            plain[below]=mix(plain[below],lap(x[below],y[below]),seated)
        return plain
    p=Pen(parts,base,.001,warp=warp)
    b=key(a,[218,180,192,238],[196,168,183,220],[144,123,154,194],[197,173,187,231],[218,180,192,237])
    shoulder,waist,pel,hem=b
    end=998 if woman else 1060
    waist-=17*woman
    hem+=29*woman
    if seated:
        drape,lap=_lap(J,P,a,sign,woman,lean,pel,hem,end)
    def panel(s):
        return [(s*77,-84),(s*shoulder*.82,-27),(s*shoulder,10),(s*shoulder*.98,133),
                (s*waist,291),(s*(waist+8),352),(s*pel,472),(s*(pel+18),680),
                (s*(hem-13),883),(s*hem,end-22)]
    left,right=panel(-1),panel(1)
    # Let the skirt drape outside the returning knee during the pass.
    for edge,side in [(left,-sign),(right,sign)]:
        reach=(P(J['knee'+('L' if side<0 else 'R')])-P(hip))[0]*side
        flare=rear_view*running*ease(reach,.07,.16)*.27
        x,y=edge[7]
        edge[7]=(x*(1+flare),y)
    flank=ease(a,68,112)
    for i in [3,4,5]:
        x,y=right[i]
        right[i]=(x+t*[19,17,10][i-3]*(1-flank),y)
        x,y=left[i]
        left[i]=(x-t*[16,15,8][i-3]*flank,y)
    lift=0 if woman else running*ease(a,52,87)*ease(a,132,96)
    # The same side and bottom landmarks describe the coat at every speed.
    right[7:]=list(mix(np.array(right[7:]),np.array([(145-65*drive,604),(99-86*drive,700),(46-97*drive,835)]),lift))
    left[7:]=list(mix(np.array(left[7:]),np.array([(-174,682),(-198,845),(-204-40*stretch,1012-64*stretch)]),lift))
    p.part('coat body','neck')
    # Let the shoulder contour come from the outer sleeve. Stop the
    # jacket's side seam under the arm instead of crossing the deltoid.
    for side in 'LR':
        tuck=ease(a,130,163)*running*ease(J['_view']@(J['sh'+side]-J['hand'+side]),.02,.14)
        edge=left if (side=='L')==(sign==1) else right
        for i in range(1,4):
            x,y=edge[i]
            edge[i]=(x*(1-(.22 if i<3 else .11)*tuck),y+17*tuck)
    p(curve(left[:7][::-1]+[(0,-78)]+right[:7],False,.55),5.6,74,249,.36)
    vent=running*ease(a,117,162)
    vx=0
    vy=end+9-vent*129-32*push
    mouth=vent*rear_view
    closed=[(-hem*.70,end+5-28*vent),(-47-32*vent,end+11-22*vent),
            (-21-24*vent,end+8-14*vent),(-11-20*mouth,vy+37*vent),(0,vy),
            (10+20*mouth,vy+37*vent),(19+24*vent,end+9-3*vent),(71,end+6),(hem*.71,end+2)]
    # Keep the hem turning in the same order, from trailing corner to thigh.
    sweep=curve([(-174-21*stretch,1036-60*stretch),(-126,1011-64*stretch),
                 (-30-65*drive,945-75*drive),(21-89*drive,881)])
    resting=resample(curve([(-hem*.65,end+4),(0,end+10),(hem*.69,end+2)]),9)
    mid=list(mix(mix(resting,np.array(closed),ease(vent,0,.6)),resample(sweep,9),lift))
    panel=curve(left[6:]+mid+right[6:][::-1],False,.54)
    rounding=rear_view*ease(running+push,0,.45)
    if lift>0:
        p.part('coat skirt.lining','hip')
        lining=curve([left[6],(-170,683),(-135,884),(-61-41*drive,1060-50*drive),(7,1013-55*drive),
                      (82,820),(123,680),right[6]],False,.68)
        p(mix(resample(panel,120),resample(lining,120),lift),4.9,78,207,.63)
        p.fade(ease(lift,0,.2)*(1-ease(seated,0,.15)))
        lining_mark=p.current.marks[0]
    front_view=0 if woman else ease(a,75,46)
    p.part('coat skirts','hip')
    panel[:,1]-=front_view*45*np.clip((panel[:,1]-875)/160,0,1)
    # Blend matching seam landmarks before drawing. The lining, button
    # band and crease marks use the same coordinates inside this edge.
    rim=p(panel,5.8,72,round(249-54*front_view),.36+.3*front_view)
    if seated:
        standing=base+warp(panel,False)*.001
        # Gather the lower back before weight reaches the bench.
        u=np.arange(len(rim))
        preload=seated*(1-seated)*.65*ease(a,25,80)
        back=np.clip((66-u)/29,0,1)
        rim[:]=mix(standing,base+drape*.001,(seated+preload*back)[:,None])
    if rounding:
        # The first corner lies three Hermite spans below the waist.
        u=np.arange(len(rim))
        # Broader turn at the outer corners, narrower at the vent.
        radius=5.6+2.95*np.exp(-((np.minimum(u,u[::-1])-27)/11)**2)
        weights=np.exp(-.5*((u[:,None]-u)/radius[:,None])**2)
        soft=weights@rim/weights.sum(axis=1)[:,None]
        blend=rounding*np.clip(np.minimum(u,u[::-1])/18,0,1)**2
        rim[:]=mix(rim,soft,blend[:,None])
    mask=p.map(curve(left+mid+right[::-1],True,.53))
    if rounding or seated:
        # Six spans from the shoulder to the top of the skirt.
        start=6*9
        mask[start:start+len(panel)]=rim
    if seated and lift>0:
        lining_mark.clip=mask
    if front_view>0:
        cx=key(a,[0,0],[115,134],[152,188])[0]
        gap=(67*front+running*95)*front_view
        p.clip=mask
        p.part('trouser waist','hip')
        p(curve([(cx-134,411),(cx+92,406),(cx+90,982),(cx+30,1025),(cx+12,743),(cx,581),
                 (cx-15,748),(cx-34,1026),(cx-132,998)],True,.07),4,88,243,.34)
        p(curve([(cx,618),(cx-22,660),(cx-69,810)]),2.8,116)
        p(curve([(cx,430),(cx-1,528),(cx-34,578)]),3.3,101)
        p.fade(front_view)
        p.part('sweater','neck')
        p(curve([(-91,-35),(83,-36),(137,106),(min(182,cx+95),450),(cx,477),(cx-99,469),(-115,224)],True),4.5,97,241,.33)
        p(curve([(cx-106,408),(cx,418),(cx+68,405)]),4,115)
        for i in range(-9,7): p(curve([(cx+i*10,417),(cx+i*10+2,474)]),2,141)
        p.lines([curve([(cx-90,336),(cx-27,381),(cx+74,398)]),curve([(cx+62,363),(cx-8,389),(cx-47,389)])],2.9,134)
        p.fade(front_view)
        p.clip=None
        for s,points in [(-1,left),(1,right)]:
            p.part('coat skirt.'+('R' if s<0 else 'L'),'hip')
            tail=min(hem-28,cx*1.18+s*gap)
            y=end+19-22*ease(a,22,55)*(s>0)-17*(1-front_view)
            line=points+[(mix(points[-1][0],tail,.58),y-4),(tail,y),
                     (cx+s*46*front,565),(cx+s*40*front,322),(cx*.83+s*49*front,134),(cx*.36+s*80*front,-33)]
            # Turn the hem before the long rise to the waist. The tangent
            # of the vertical edge must not carry a pointed tip below it.
            edge=curve(line,True,.39)
            edge[:,1]=np.minimum(edge[:,1],y+2)
            if seated: p.clip=mask
            p(edge,5.75,69,249,.35)
            p(curve([(points[2][0]*.84,21),(points[4][0]*.86,315),(points[7][0]*.78,719),(points[9][0]*.8,1012)]),2.5,150)
            p.fade(ease(a,75,61))
            p.clip=None
        buttons(p,cx-78*front,[246,403,559],False)
        for mark in p.current.marks[-12:]: mark.opacity=front_view
    p.part('coat folds','hip')
    p.clip=mask
    rear=ease(a,89,121)
    if not woman:
        side=ease(a,46,87)*(1-rear)
        edge=mix(np.array([(108,-1),(143,164),(128,335),(151,597),(167,889),(176,end-12)]),
                 np.array([(105,-6),(134,143),(146,316),right[6],right[7],right[8]]),lift)
        p(curve(edge),4*side,80)
        p(curve([(-134,446),(-107,671),(-159,845),(-221,977)]),3.1*lift,118)
        p(curve([(76,532),(-15,693),(-82,913),(9,715)],True),0,0,None,.61)
        p.current.marks[-1].opacity=lift
        p(curve([(-201,989),(-112,913),(8,738),(101,579)]),3.2*lift,101)
    else:
        u=t*129+42*front
        p(curve([(u*.8,16),(u+17*t,175),(u,315),(u*1.13,524),(u*1.24,end+5)]),3.7*(1-rear),104)
        buttons(p,u-30*front,[51,161,406,567,759],True)
        for mark in p.current.marks[-20:]: mark.opacity=ease(a,86,62)
    u=-t*131
    seam=p(curve([(u*.72,-42),(u,292),(u*.94,530),(u*1.28*(1-vent)+vx,vy)]),3.1*rear,120)
    if rounding:
        # Keep the seam sewn to the softened vent and taper its two
        # tension lines back into the panel rather than across the opening.
        delta=rounding*(rim[len(rim)//2]-seam[-1])
        seam+=np.linspace(0,1,len(seam))[:,None]**3*delta
    for pts,weight,grey in [([(vx-4,vy-9),(vx-74,mix(vy,905,.51)),(-161,948)],3,117),
                            ([(vx+1,vy-6),(vx+72,mix(vy,938,.4)),(120,938)],2.6,118)]:
        crease=p(curve(pts),weight*vent,grey)
        if rounding:
            crease+=np.linspace(1,0,len(crease))[:,None]**2*delta
    p(curve([(u*1.15,705),(u*1.21,851),(u*1.28+19,end+8)]),4.8*rear*(1-vent),78)
    for s in [-1,1]:
        x=waist*s
        if not woman:
            p(curve([(s*hem*.83,756),(s*hem*.85,952),(s*hem*.96,end-20),
                     (s*hem*.78,end+4),(s*hem*.81,934)],True),0,0,234,.56)
            p(curve([(s*hem*.87,891),(s*hem*.82,953),(s*hem*.75,end+7)]),2.9,112)
            hemline=curve([(s*hem*.94,end-24),(s*hem*.77,end-11),(s*hem*.44,end-3)])
            p(hemline,2.7,133)
            p(np.vstack((hemline,hemline[::-1]+[0,15])),0,0,None,.57)
        p.lines([curve([(s*shoulder*.85,80),(x*.8,209),(x*.95,295)]),
                 curve([(x*.65,284),(x*.84,318),(x*.98,429)]),
                 curve([(x*.8,447),(x*.94,683),(s*hem*.73,961)]),
                 curve([(s*hem*.87,615),(x*.86,784),(s*hem*.57,910)])],2.45,141)
        p(curve([(x*.75,317),(x*.81,498),(s*hem*.81,745),(s*hem*.82,638)],True),0,0,245,.41)
        p(curve([(x*.7,504),(s*hem*.64,818),(s*hem*.55,965),(s*hem*.73,777)],True),0,0,247,.46)
        p(curve([(x*.95,508),(x*.72,762),(x*.93,601)],True),0,0,None,.42)
        p(curve([(x*.68,301),(x*.72,382),(s*hem*.62,571),(x*.65,423)],True),0,0,None,.52)
        p(curve([(x*.9,402),(s*hem*.77,574),(s*hem*.93,996),(s*hem*.9,637)],True),0,0,None,.43)
        p(curve([(s*shoulder*.78,116),(x*.82,224),(x*.93,285),(x*.83,205)],True),0,0,None,.48)
        p(curve([(s*hem*.64,890),(s*hem*.55,974),(s*hem*.51,end+2)]),2.2,144)
        if woman:
            p(curve([(x*.39,295),(x*.53,469),(s*hem*.48,637)]),2.7,143)
            p(curve([(x*.59,295),(x*.78,572),(x*.63,377)],True),0,0,None,.6)
    if woman:
        p.clip=None
        p.part('belt','hip')
        p(curve([(-waist,285),(0,289),(waist,287),(waist,344),(56,317),(-44,338),(-waist,329)],True,.39),0,0,239,.5)
        p(curve([(-waist-4,249),(0,256),(waist+9,250),(waist+10,296),(0,302),(-waist-6,294)],True,.28),4.8,73,245,.3)
        p.clip=None
        if a<94:
            p.clip=mask
            u=144*t+8
            p(curve([(u-24,250),(u+22,250),(u+22,303),(u-24,303)],True,.43),5,66,227)
            p(curve([(u-15,260),(u+13,260),(u+13,291),(u-15,291)],True,.38),3,82,254)
            p(curve([(u-22,276),(u-6,275)]),3,81)
            x=-110*front+12*t
            p(curve([(x,382),(x+26,392),(x-26,515),(x-53,504)],True,.12),3.4,108,251)
            for mark in p.current.marks[-4:]: mark.opacity=ease(a,94,61)
    if seated:
        p.part('lap folds','hip')
        p.clip=mask
        for s in [-1,1]:
            x=s*pel
            for i in range(3):
                root=(x*(.86-.08*i),475+i*25)
                middle=(x*(.55-.11*i),515+i*61)
                tip=(x*(.24-.09*i),565+i*47)
                p(curve([root,middle,tip,(middle[0],middle[1]+19-i*4)],True),0,0,228,.44)
                p(curve([root,middle,tip]),3.2-i*.4,98+i*12)
        p.fade(seated*(1-rear)*.74)
        # Tension runs over the bent knee. On the inside it doubles back
        # in short creases rising from the point of contact with the bench.
        lap_pen=Pen(parts,P(hip),.001,V(sign,0),V(0,1))
        lap_pen.part('knee folds','hip')
        lap_pen.clip=mask
        k=(rim[13*9]-P(hip))*[1000*sign,1000]
        h=(rim[8*9]-P(hip))*[1000*sign,1000]
        for start,bend,endpt in [
            ((-94,48),(83,61),h+(-5,-15)), ((5,37),(140,16),k+(-78,-71)),
            (h+(-58,-101),h+(28,-150),h+(65,-27)),
            (k+(-117,-92),k+(-51,-61),k+(-48,54)),
            (k+(-63,-84),k+(-21,-47),k+(-23,69))]:
            arc=curve([start,bend,endpt])
            lap_pen(np.vstack([arc,arc[::-1]+np.sin(np.linspace(0,pi,len(arc)))[:,None]*[-12,15]]),0,0,232,.5)
            lap_pen(arc,2.95,116)
        lap_pen.fade(seated*ease(a,16,71)*ease(a,164,122))
        # Break the vertical fall across the upper planes of both knees.
        lap_pen.part('lap returns','hip')
        for s in (-1,1):
            knee=P(J['knee'+('L' if s==sign else 'R')]-hip)*[1000*sign,1000]
            def crease(pts):
                return curve([knee+V(x*s,y) for x,y in pts])
            for arc in [crease([(-63,-32),(-39,-69),(12,-80),(63,-55)]),
                        crease([(-36,-124),(20,-94),(54,-66),(71,-15)]),
                        crease([(-76,-8),(-51,-30),(-42,15),(-30,59)])]:
                lap_pen(np.vstack([arc,arc[::-1]+[7*s,9]]),0,0,231,.35)
                lap_pen(arc,2.6,127)
        lap_pen.fade(seated*ease(a,52,23))
    p.clip=None
    return p

def neckline(p,J,P,a,woman,sign,headscale,headtop):
    t=sin(radians(a))
    f=cos(radians(a))
    c=60*t
    # join the head to the moving shoulder base in screen coordinates
    pivot=J['neck']-.034*unit(J['neck']-J['hip'])
    base=P(pivot)
    # The crown swings forward in projection when looking down. The
    # throat stays at the base of the skull, behind the turned cheek.
    sideways=ease(abs(P(J['hu'])[0]),.05,.29)
    tilt=ease(-J['hf'][1],.12,.36)*max(sideways,ease(J['_seated'],0,.18))
    if tilt:
        centre=P(J['head'])
        socket=mix(centre,base,.28)-V(0,headscale*128)
        headtop=mix(headtop,socket,tilt)
    origin=(headtop-base)*1000
    dx=origin[0]*sign+6*t
    top=origin[1]+headscale*1000*119
    r=(46 if woman else 52)-tilt*9
    neck=Pen(p.parts,base,.001,V(sign,0),V(0,1))
    contour=curve([(dx-r,top),(dx-r,top+50),(-r,-80),(-r-21,-82),(-43,-56),(c,-44),
                (62,-57),(55,-79),(dx+r,top+47),(dx+r,top)],True,.45)
    skin_tone(neck,'neck','neck',contour,woman)
    neck(contour[:29],5,73)
    neck(contour[55:82],5,73)
    neck.clip=neck.map(contour)
    if woman:
        neck(curve([(dx-r,top+40),(dx+54,top+29),(dx+45,top+102),(dx+18*t,top+116)],True),0,0,233,.43)
    neck.lines([curve([(dx-41,top+57),(-27,-72),(c,-15)]),curve([(dx+43,top+64),(36,-66),(28,-22)])],2.45,134)
    original=p.warp
    def higher(q):
        return original(q-V(0,54 if woman else 59))
    p.warp=higher
    # One near leaf wraps around the neck and broadens into the back band.
    # The far leaf narrows behind it. Keep the notch and point registered.
    side=ease(a,43,86)
    rear=ease(a,86,136)
    if not woman and a<81:
        p.part('sweater collar','neck')
        p('M-77 -24 Q-9 44 76 -18 L78 6 Q19 71 -73 9 Z',4,77,243,.22)
        for x in range(-67,72,10):
            y=9-.0054*x*x
            p(curve([(x,y),(x+3,y+27)]),2,113)
        p.fade(ease(a,81,45))
    p.part('collar','neck')
    x=-t*39
    if woman:
        u=t*112
        def leaf(s):
            return np.array([(u,18),(u*.19+s*60,-55),(u*.54+s*119,-32),
                          (u*.79+s*98,41),(u*.93+s*63,53),(u+s*22,24)])
        profile=np.array([(126,27),(-50,-76),(-114,-22),(-65,-13),(48,38),(109,64)])
        band=np.array([(x+72,-53),(x-64,-52),(-143,11),(-70,5),(18,0),(140,11)])
        tension=.79
    else:
        u=t*139
        def leaf(s):
            return np.array([(u*.12+s*58,-55),(u*.35+s*159,31),(u*.55+s*99,28),
                     (u*.65+s*147,76),(u+s*41*f,276),(u*.8+s*53*f,117),
                     (u*.61+s*56,58),(u*.4+s*57,4)])
        profile=np.array([(-62,-78),(-112,-30),(-112,-9),(-8,5),
                          (148,249),(152,93),(108,45),(136,43)])
        band=np.array([(x-67,-52),(-118,-9),(-143,11),(18,0),
                       (140,11),(115,-18),(x+72,-53),(x,-62)])
        tension=.13+.26*side+.21*rear
    near=mix(mix(leaf(-1),profile,side),band,rear)
    far=mix(leaf(1),near,ease(a,40,78))
    for shape,amount in [(far,1-ease(a,40,78)),(near,1)]:
        if amount<=0: continue
        edge=curve(shape,True,tension)
        p(edge+[0,8],0,0,None,.54*amount)
        p(edge,3.52 if woman else 4.65,97 if woman else 76,251,.21)
        p.current.marks[-1].opacity=amount
    if not woman:
        p(curve([(-90,-24),(13,-14),(109,41)]),2.5*side*(1-rear),121)
    p(curve([(-134,21),(x,10),(135,16)]),(1.9 if woman else 2.9)*rear,122)
    p.warp=original

def satchel(parts,J,P,a,sign,running,seated=0):
    t=sin(radians(a))
    top=P(J['shR']-J['r']*.052+UP*.048)
    if sign>0:
        top-=V(0,.043*clamp((a-43)/17)*clamp((76-a)/16))
    bag=P(J['hipL']-J['r']*.075-J['f']*(.069+running*.043)+UP*.104)
    b=Pen(parts,bag,.001,V(sign,0),V(0,1))
    quarter=ease(a,17,41)*ease(a,91,42) if sign==1 else 0
    w=(46+54*t)*(1-.34*quarter)
    b.origin=mix(b.origin,P(J['hip'])+V(.17,-.104),quarter)
    # Wrap the satchel round the far side. Its visible strip approaches
    # the silhouette on each side of the body.
    hidden=ease(a,47,79)*ease(a,137,107) if sign>0 else 0
    b.origin+=V(-.04*hidden,0)
    if sign>0 and seated:
        hidden=mix(hidden,ease(a,14,42)*ease(a,134,110),seated)
    dx=-running*t*54-12*t+quarter*28
    if seated:
        # Keep the bottom on the seat beside the anatomical left hip.
        rest=P(J['hip']-J['r']*.284-J['f']*.097-UP*.100)
        b.origin=mix(b.origin,rest-V(0,.268),seated)
        dx*=1-seated
    b.part('bag','hipL')
    def bagline(pts):
        return curve([(x+y*dx/260,y) for x,y in pts],True,.66)
    b(bagline([(-w,28),(-w*.73,-4),(w*.7,0),(w,41),(w,233),(.68*w,267),(-.69*w,263),(-w,235)]),5,63,232,.42)
    b(bagline([(-w*.9,23),(-w*.51,7),(w*.49,11),(w*.66,126),(-w*.39,147),(-w*.92,130)]),4.5,74,241,.32)
    b(curve([(w*.66,32),(w*.7+dx*.5,130),(w*.61+dx,247),(-w*.32+dx,260)]),3,102)
    b.oval(dx*.43,114,10,9,3,70,213)
    p=Pen(parts,V(0,0),.001)
    p.part('strap','shR')
    end=b.origin+V(sign*w*.00053*(1-quarter),.022)
    wrap=ease(a,45,88)*ease(a,139,94) if sign>0 else 0
    # Keep the buckle on the bag while both recede behind the hip.
    # Slide toward the remaining visible edge of the flap.
    end[0]+=w*.00056*hidden*(1-2*ease(a,78,104))
    bow=mix(.06,-.04,ease(a,68,135))
    mid=mix(top,end,.49)+V(sign*t*bow+.036*wrap,-.014-.016*quarter)
    line=curve(np.array([top,mid,end])*1000)
    delta=np.gradient(line,axis=0)
    normal=np.array([unit(rot(v)) for v in delta])*17
    normal*=1-wrap*(1-np.clip(np.linspace(3.5,.065,len(line))[:,None],.065,1))
    line[-3:,1]-=V(0,1,3)*wrap
    p(np.vstack((line-normal,(line+normal)[::-1],line[0]-normal[0])),4.6,64,219,.42)
    p(line+normal*.68,2.1,105)
    p(np.vstack((line[-4]-normal[-4],line[-4]+normal[-4])),4*(1-wrap),82)
    # The exposed ribbon loses pressure as the anchor rounds the flank.
    p.fade(max(ease(hidden,.96,.27),seated*ease(a,77,42)))
    return hidden

def draw_parts(joints,camera,character='eli',hands=None,cloth=None,lifts=None,seated=0,shafts=None,contact=None):
    """Return named Part objects in painter order. Accept Actor.body's dictionary
    and a subject-to-viewer vector in world axes. No input arrays are modified.
    hands maps L/R to fist (0) through relaxed (1, default). cloth sets
    independent skirt trail from settled (0) to full stride (1). With None
    infer it from the current pose. lifts optionally supplies independent
    L/R rear hem responses in [0,1] from hem_lifts. Pass Actor.sit(t) as
    seated and optionally map hand sides to world shaft directions in shafts.
    contact optionally maps each of those sides to its grip weight (0..1,
    default 1). Insert a prop immediately before grip.L or grip.R.
    """
    hands={} if hands is None else hands
    def amount(x):
        if not np.isfinite(x): raise ValueError('expected a finite amount')
        return clamp(float(x))
    seated=amount(seated)
    grip={s:amount(hands.get(s,1)) for s in 'LR'}
    J={k:np.asarray(v,float) for k,v in joints.items() if isinstance(v,(list,tuple,np.ndarray))}
    J['_seated']=seated
    J['_contact']={side:amount(value) for side,value in (contact or {}).items()}
    J['_shafts']={}
    for side,direction in (shafts or {}).items():
        d=np.asarray(direction,float)
        if side not in ('L','R') or d.shape!=(3,) or not np.isfinite(d).all() or np.linalg.norm(d)<1e-9:
            raise ValueError('expected L/R and nonzero finite shaft directions')
        J['_shafts'][side]=unit(d)
    woman=character.lower()=='stranger'
    if character.lower() not in ('eli','stranger'): raise ValueError(character)
    direction=np.asarray(camera,float)
    if direction.shape!=(3,) or not np.isfinite(direction).all() or np.linalg.norm(direction)<1e-9:
        raise ValueError('camera must be a nonzero, finite 3-vector')
    view=J['_view']=unit(direction)
    right=unit(np.cross(view,UP))
    if np.linalg.norm(right)<.01: right=-J['r']
    P=lambda v: np.array([right@v,np.cross(view,right)@v])
    def turn(r,f):
        yaw=degrees(atan2(view@r,view@f))
        return abs(yaw),1 if yaw>=0 else -1
    a,sign=turn(J['r'],J['f'])
    ha,hs=turn(J['hr'],J['hf'])
    hy=unit(P(-J['hu']))
    hx=-rot(hy)*hs
    pitch=clamp(abs(J['hu']@view)*2.25)*np.sign(-J['hu']@view)
    headscale=.00112 if woman else .00124
    # Rotate around the ear line. The crown drops as the chin tips up.
    headtop=P(J['head'])-hy*headscale*(100-27*max(0,pitch))
    motion=clamp((max(np.linalg.norm(J['knee'+s]-J['hip'+s]-UP*((J['knee'+s]-J['hip'+s])@UP)) for s in 'LR')-.07)*3.6)
    # A trailing ankle still holds the skirt out as the knees pass.
    extension=clamp((max((J['hip']-J['ank'+s])@J['f'] for s in 'LR')-.08)/.56)
    trail=amount(cloth) if cloth is not None else .33*motion+.67*extension
    if seated: trail*=1-seated
    parts=[]
    legs(parts,J,P,woman)
    far='L' if sign>0 else 'R'
    behind=[far] if abs(sin(radians(a)))>.44 else []
    if a>145:
        behind=[s for s in 'LR' if view@(J['hand'+s]-J['sh'+s])<-.08]
    for s in behind:
        start=len(parts)
        arm(parts,J,P,s,woman,a,True,motion,grip[s])
        if a>145 and J['hand'+s][1]>J['el'+s][1]:
            # The wrist is farther from a rear camera than its upper arm.
            parts.append(parts.pop(start))
    accessories=[]
    if not woman:
        hidden=satchel(accessories,J,P,a,sign,motion,seated)
        bag,strap=accessories
        # Let the coat cover a progressively wider part of the bag.
        # A second, clipped foreground pass preserves the outer sliver.
        parts.append(bag)
        if sign>0:
            back=Pen(parts,V(0,0),1)
            back.part('strap return','hipL')
            start=P(J['shR']-J['r']*.052+UP*.048)
            finish=bag.marks[0].xy[14]
            back(curve([start,mix(start,finish,.5)-V(.03,0),finish]),.029,125)
            back.fade(hidden)
        if hidden<1:
            rim=Part('bag overlap','hipL',0)
            x0,y0=bag.marks[0].xy.min(0)
            x1,y1=bag.marks[0].xy.max(0)
            # At the rear it is the left edge of the bag that emerges first.
            lo=mix(x0-.008,x1+.008,hidden if a<90 else 0)
            hi=mix(x1+.008,x0-.008,hidden if a>=90 else 0)
            clip=np.array([[lo,y0-.01],[hi,y0-.01],[hi,y1+.01],[lo,y1+.01]])
            rim.marks=[Mark(m.xy,m.weight,m.grey,m.fill,m.hatch,clip) for m in bag.marks]
            # A short seam at the overlap keeps the flap from ending in air.
            edge=lo if a<90 else hi
            inset=mix(.048,.011,4*hidden*(1-hidden))
            rim.marks.append(Mark(np.array([[edge,y0+inset],[edge,y1-inset]]),
                                  .0038,97,opacity=4*hidden*(1-hidden)))
    p=coat(parts,J,P,a,woman,sign,trail,lifts,seated)
    if not woman:
        if hidden<1: parts.append(rim)
        if sign<0: parts.append(strap)
    for s in 'LR':
        if s not in behind: arm(parts,J,P,s,woman,a,False,motion,grip[s])
    neckline(p,J,P,a,woman,sign,headscale,headtop)
    if not woman and sign>0: parts.append(strap)
    portrait(parts,headtop,headscale,ha,woman,pitch,hx,hy)
    for order,part in enumerate(parts):
        part.order=order
    return parts

def stand(character='eli',pitch=0):
    woman=character=='stranger'
    H,S,W,h,L,A,B=(1.64,1.33,.38,.87,.40,.28,.30) if woman else (1.8,1.46,.41,.95,.44,.31,.33)
    r,f=angle(90),angle(0)
    J=dict(hip=h*UP,neck=(S+.034)*UP,head=(H-(.112 if woman else .124))*UP,
           r=r,f=f,hr=r,hu=UP*cos(radians(pitch))-f*sin(radians(pitch)),
           hf=f*cos(radians(pitch))+UP*sin(radians(pitch)))
    for s,k in [('L',-1),('R',1)]:
        hip=J['hip']+k*r*(.081 if woman else .098)
        ank=hip-UP*L*2
        shoulder=S*UP+r*k*W*.5
        el=shoulder+A*unit(V(.134*k,-1,-.07))
        hand=el+B*unit(V(.033*k,-1,.19))
        ff=angle(10*k)
        for key,v in dict(hip=hip,knee=hip-UP*L,ank=ank,sh=shoulder,el=el,hand=hand,
                          heel=ank-UP*.07-ff*.06,toe=ank-UP*.07+ff*.19,footUp=UP).items():
            J[key+s]=v
    return J

def run(phase):
    """Retarget Cycle.at by direction. Keep foot orientation and ground clearance."""
    search_path=sys.path[:]
    try:
        sys.path.insert(0,str(HERE.parent.parent/'pillar-09-run'))
        from cycle import Cycle, MAN
    finally:
        sys.path[:]=search_path
    q,contacts=Cycle(MAN).at(phase)
    def world(v): return V(v[2],v[1],v[0])
    hip=world(q['hip'])*1.8/96
    spine=unit(world(q['neck']-q['hip']))
    r=unit(world(q['arms']['R']['sh']-q['arms']['L']['sh']))
    f=unit(np.cross(r,spine))
    neck=hip+spine*.544
    yaw,pitch,roll=q['head']
    look=angle(yaw)*cos(radians(pitch))+UP*sin(radians(pitch))
    hr=angle(yaw+90)*cos(radians(roll))+unit(np.cross(look,angle(yaw+90)))*sin(radians(roll))
    J=dict(hip=hip,neck=neck,head=neck+unit(spine+UP)*.182,r=r,f=f,
           hr=hr,hu=np.cross(look,hr),hf=look)
    gaps=[]
    for s,k in [('R',1),('L',-1)]:
        l,arm0=q['legs'][s],q['arms'][s]
        h=hip+world(l['hip']-q['hip'])*1.8/96
        knee=h+unit(world(l['knee']-l['hip']))*.44
        an=knee+unit(world(l['ankle']-l['knee']))*.44
        sh=hip+spine*.51+r*k*.205
        el=sh+unit(world(arm0['el']-arm0['sh']))*.31
        wrist=el+unit(world(arm0['wr']-arm0['el']))*.33
        a=radians(l['ang'])
        u=V(0,cos(a),-sin(a))
        ff=V(0,sin(a),cos(a))
        heel=an-u*.07-ff*.06
        toe=an-u*.07+ff*.19
        gaps.append(min(heel[1],toe[1]))
        for key,v in dict(hip=h,knee=knee,ank=an,sh=sh,el=el,hand=wrist,
                          heel=heel,toe=toe,footUp=u).items(): J[key+s]=v
    for key in J:
        if key.startswith(('hip','knee','ank','toe','heel','sh','el','hand','neck','head')):
            J[key]-=UP*(min(gaps) if contacts else min(0,min(gaps)))
    return J

def sheet(poses,rows,cols,w,h,ppm,baseline,bust=False,hands=None):
    page=np.full((h*rows,w*cols),255,'uint8')
    for i,(name,j,yaw) in enumerate(poses):
        parts=draw_parts(j,angle(yaw),name,hands=hands)
        x,y=i%cols*w,i//cols*h
        cy=baseline+ppm*j['head'][1] if bust else baseline
        tile=raster(parts,w,h,(w*.5,cy),ppm)
        if bust:
            u,v=np.meshgrid(np.linspace(-1,1,w),np.linspace(0,1,h))
            fade=np.clip((1-v-u*u*.15)*8,0,1)*np.clip((1-abs(u))*9,0,1)
            tile=255-np.rint((255-tile)*fade).astype('uint8')
        page[y:y+h,x:x+w]=tile
    if not bust:
        for row in range(rows):
            i=row*h+baseline
            page[i,30:-30]=np.minimum(page[i,30:-30],155)
    return Image.fromarray(page).convert('RGB')

def render(folder=HERE):
    folder=Path(folder)
    folder.mkdir(exist_ok=True)
    names=['eli','stranger']
    turns=[(n,stand(n),a) for n in names for a in range(0,181,45)]
    heads=[(n,stand(n,q),a) for n in names for a,q in [(0,0),(45,0),(90,0),(135,0),(180,0),(0,-27),(0,24)]]
    poses=[('eli',run(k),a) for a in (90,180) for k in (0,1,2,3)]
    rotation=[(n,stand(n),a) for n in names for a in range(0,181,15)]
    sheet(rotation,2,13,334,404,1060,154,True).save(folder/'turn.png')
    sheet(turns,1,10,403,1050,536,1008).save(folder/'turnaround.png')
    sheet(heads,2,7,490,585,1510,222,True).save(folder/'heads.png')
    sheet(poses,2,4,962,946,483,905,hands={'L':0,'R':0}).save(folder/'moving.png')

if __name__=='__main__':
    render(Path(sys.argv[1]) if len(sys.argv)>1 else HERE)

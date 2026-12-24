"""Pencil study. Run python3 -B heads2.py. Coordinates and view frames from heads.py.
All turn data are triples in front, three-quarter, profile order. No image inputs.
"""
from pathlib import Path
from functools import lru_cache
from dataclasses import dataclass
import sys
sys.dont_write_bytecode = True

import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
import heads as first

OUT=Path(__file__).resolve().parent
BASE=first.build_heads()
WHITE=255
INK=38
ORIGIN=np.array(first.ORIGIN)
A=np.asarray


def curve(knots, steps=9):
    """Hermite handles relative to adjacent landmarks. Same indexing across keys."""
    p=A(knots,float)
    v=np.gradient(p,axis=0)
    t=np.linspace(0,1,steps,endpoint=False)[:,None]
    out=((1-3*t*t+2*t**3)*p[:-1,None]+(3*t*t-2*t**3)*p[1:,None]
         +t*(1-t)**2*v[:-1,None]+t*t*(t-1)*v[1:,None])
    return np.vstack((out.reshape(-1,2),p[-1]))


def bez(a,b,c,n=9):
    t=np.linspace(0,1,n)[:,None]
    return (1-t)**2*a+2*t*(1-t)*b+t*t*c


def unit(v):
    return v/np.maximum(.00001,np.linalg.norm(v,axis=-1,keepdims=True))


def normal(v):
    return unit(v)[...,::-1]*(-1,1)


def at(p,s):
    """Evaluate matched fractions along one named segment, preserving its endpoints."""
    d=np.r_[0,np.linalg.norm(np.diff(p,axis=0),axis=1).cumsum()]
    return np.stack([np.interp(A(s)*d[-1],d,col) for col in p.T],-1)


def stroke(p,w):
    p=A(p,float)
    w=np.atleast_1d(w)
    t=np.linspace(0,1,len(p))
    r=np.interp(t,np.linspace(0,1,len(w)),w)
    side=normal(np.gradient(p,axis=0))*(r*.5)[:,None]
    return np.vstack((p+side,(p-side)[::-1]))


@dataclass
class Layer:
    name:str
    paths:list
    clip:object=None


class Plate:
    def __init__(self):
        self.layers=[]

    def layer(self,key,clip=None):
        self.layers.append(Layer(key,[],clip))

    def fill(self,p,tone=INK):
        self.layers[-1].paths.append((A(p,float),int(tone)))

    def line(self,p,w,tone=INK):
        self.fill(stroke(p,w),tone)

    def pen(self,points,w,tone=INK,breaks=()):
        """Lifts are positions along the stroke. Ease off, then catch the edge again."""
        p=curve(points)
        if not breaks:
            self.line(p,w,tone)
            return
        for start,end in zip([0]+[b[1] for b in breaks],[b[0] for b in breaks]+[1]):
            t=np.linspace(start,end,max(9,int((end-start)*len(p)*1.8)))
            widths=np.interp(t,np.linspace(0,1,len(w)),w)
            if start:
                widths[:3]*=[.15,.68,.94]
            if end<1:
                widths[-3:]*=[.8,.4,.06]
            self.line(at(p,t),widths,tone)

    def tuft(self,a,b,c,w,tone):
        self.line(bez(a,b,c),(.06,w*.92,w,w*.6,.025),tone)


class Turn:
    def __init__(self,woman,yaw):
        assert 0<=yaw<=90
        self.f=woman
        self.yaw=yaw
        self.keys=BASE[int(woman)]
        self.i=min(int(yaw//45),1)
        self.t=yaw/45-self.i
        self.p=Plate()
        self.rng=np.random.default_rng(514+int(woman))

    def mix(self,*values):
        # Blend corresponding anchors and their tangent offsets, never rendered pixels.
        i,t=self.i,self.t
        return A(values[i])*(1-t)+A(values[i+1])*t

    def part(self,key,rev=(),count=36):
        segments=[]
        for j,pose in enumerate(self.keys):
            m=pose.get(key)
            if m is None:
                m=self.keys[1][key]
            pts=first.sample(m)
            segments.append(at(pts[::-1] if j in rev else pts,np.linspace(0,1,count)))
        return self.mix(*segments)

    def draw(self):
        self.structure()
        self.head_hair()
        self.near_ear()
        if not self.f:
            self.beard()
        self.rng=np.random.default_rng(27)
        self.eye(-1)
        self.eye(1)
        self.nose()
        self.lips()
        return self.p

    def structure(self):
        p,k,f=self.p,self.mix,self.f
        self.root=k(*[q['ear_L'].frame[:2] for q in self.keys])
        self.chin=k(0,51,94)
        if f:
            # Ear, angle, chin shelf, mental fold, lips, alar base, orbit, forehead.
            jaw=k([[-83,143],[-82,192],[-72,230],[-61,255],[-41,279],[-20,294],[0,300],[22,293],
                   [43,277],[59,258],[67,244],[70,235],[73,227],[76,215],[80,199],[84,176],[84,150],[84,119],[76,93],[60,58]],
                  [[-52,160],[-51,204],[-42,232],[-28,251],[7,279],[34,295],[51,300],[66,296],
                   [79,281],[90,261],[96,244],[98,236],[100,227],[102,215],[106,199],[105,175],[102,150],[104,119],[96,93],[78,58]],
                  [[-4,165],[-3,202],[9,233],[21,250],[53,275],[77,293],[94,300],[105,298],
                   [109,281],[106,261],[109,246],[112,238],[109,232],[114,224],[105,202],[100,176],[95,150],[101,119],[94,93],[69,58]])
        else:
            jaw=k([[-91,143],[-87,203],[-82,246],[-70,266],[-39,292],[-18,299],[0,300],[29,297],
                   [64,272],[81,250],[84,235],[85,221],[87,202],[89,181],[91,150],[92,116],[86,92],[71,48]],
                  [[-57,157],[-57,202],[-50,248],[-34,266],[6,287],[30,296],[51,300],[76,297],
                   [90,282],[95,252],[98,235],[100,221],[105,202],[106,180],[101,150],[103,116],[96,92],[80,48]],
                  [[0,163],[0,204],[5,250],[13,267],[47,289],[70,296],[94,300],[111,298],
                   [115,284],[109,252],[112,235],[114,217],[112,202],[103,181],[99,150],[103,116],[94,92],[81,48]])
        # A point on the front plane follows an arc, not the chord between keys.
        self.advance=np.sin(np.pi*self.t) if self.i else 0.
        jaw[4:9,0]+=self.advance*A([2,4,6,3,1])
        jaw[7,1]-=1.6*self.advance
        self.chin+=6*self.advance
        self.jaw=jaw
        # The rear ear and pendant belong behind the face.
        visible=max(0,1-self.yaw/27)
        if visible:
            p.layer('far_ear')
            for name in ('ear_R','helix_R','concha_R'):
                v=first.sample(self.keys[0][name])
                x=jaw[-4,0]-1
                v[:,0]=x-3+(v[:,0]-x+3)*visible
                if name=='ear_R':
                    p.fill(v,WHITE)
                p.line(v,(.45,2.3,1.9,2.4,1.36) if name=='ear_R' else (.2,1.4,1.75,.05))
        if f and self.yaw<72:
            p.layer('far_hoop')
            cx=k(87,102,82)-3.4*np.sin(self.t*np.pi)*(1-self.i)
            for name in ('hoop_R','hoop_return_R'):
                v=first.sample(self.keys[0][name])
                v[:,0]+=cx-86
                v[:,1]+=k(0,6,5)
                p.line(v,(.2,2.05,1.75,1.45,.25))
            p.pen([(cx-8,212),(cx+1,210+k(0,6,5)),(cx+6,214+k(0,6,5))],(.15,1.75,.25))
        p.layer('neck')
        neck=[self.part('neck_'+side) for side in 'LR']
        # Keep both insertions tucked inside the moving jaw and skull.
        neck[0][0]+=(-1,-6)
        neck[1][0]+=(-2,-6)
        p.fill(np.vstack((neck[0],neck[1][::-1],[0,110],[-63,125])),WHITE)
        for j,n in enumerate(neck):
            p.line(n,(2.2,2.68,1.9,2.4,1.15,1.5,.06),47)
            sweep=at(n,np.linspace(.47,.88,15))
            p.line(sweep+normal(np.gradient(sweep,axis=0))*np.linspace(1.8,-.6,len(sweep))[:,None],(.1,.93,.04),105)
            p.line(self.part('tendon_'+'LR'[j]),(.04,.84,1.16,.43,.04),89)
        p.layer('under_chin')
        for i in range(10):
            x=self.chin+k(-22,-46,-66)+i*5
            y=np.interp(x,jaw[2:9,0],jaw[2:9,1])-3
            length=(1-abs(i-4)/6)*k(18,18,15)*self.rng.uniform(.7,1.15)
            p.pen([(x,y),(x-length*.5,y+length*.6),(x-length*.98,y+length)],(.4,1.1,.05),95)
        p.layer('face_reserve')
        outline=curve(jaw)
        p.fill(np.vstack((outline,[0,27],[-63,40],[-91,78],self.root+[-5,-39])),WHITE)
        p.layer('jaw')
        p.pen(jaw,(1.7,2.9,1.6,2.1,1.6,2.94,1.92,2.65,1.2,2.45,2.75,1.6,2.35,1.4),INK,
              ((.29,.294),(.90,.903)))
        p.pen([jaw[4]+[-4,-4],jaw[5]+[-1,2],jaw[6]+[7,1]],(.06,1.05,.06),91)
        self.face=outline
        if f:
            p.pen([jaw[-5]+[1,-6],jaw[-4]+[-1,5],jaw[-3]+[-1,8]],(.03,.82,.04),84)
            p.pen([jaw[6]+[-6,-.6],jaw[7]+[2,-2],jaw[8]+[3,-7]],(.04,.92,.05),109)
        # Short second touches at the jaw turn and at the throat.
        p.pen([jaw[2]+[-2,-7],jaw[3]+[-1,2],jaw[4]+[0,2]],(.06,1.1,.05),92)
        for sign,n in zip((-1,1),neck):
            p.line(at(n,np.linspace(.24,.56,13))+[sign*1.6,.2],(.06,.95,.06),93)

    def near_ear(self):
        p,k,f=self.p,self.mix,self.f
        p.layer('ear_L')
        v=self.part('ear_L')
        p.fill(v,WHITE)
        if f:
            front=max(0,1-self.yaw/35)
            if front:
                p.pen([v[0],v[0]+[1,14],v[-1]+[-1,-8],v[-1]],(.4,2.1*front,1.45*front,.06),45)
            p.pen([v[-1]+(-2,-1),v[-1],self.jaw[1]+[0,9]],(.2,1.15,.05),64)
        p.line(v,(.5,2.6,1.95,2.55,1.8,2.8,1.2))
        p.line(self.part('helix_L'),(.05,1.38,1.9,1.2,.08),53)
        p.line(self.part('concha_L'),(.1,2.25,1.4,2.4,.1))
        for i in range(3):
            x,y=self.part('concha_L')[14]
            p.tuft((x-4,y+i*2+1),(x-1,y+i*2),(x+3,y+i*2-5),.76,99)
        if f:
            p.layer('hoop_L')
            for name in ('hoop_L','hoop_return_L'):
                p.line(self.part(name),(.6,2.4,2,2.15,.3) if name=='hoop_L' else (.1,1.38,1.7,.35))

    def eye(self,side):
        p,k,f=self.p,self.mix,self.f
        far=side==1
        suffix='_R' if far else '_L'
        # Far eye travels to the silhouette and is covered as the bridge passes it.
        if far and self.yaw>=69:
            return
        s=max(0,min(1,(self.yaw-45)/26))
        pos=k(-43 if f else -44,13,74 if f else 76) if not far else k(43 if f else 44,79,116)+9*s**5
        if not far:
            pos+=self.advance*5.0
        width=k(1,1.03, .64) if not far else k(1,.62,.24)*(1-s**4)
        centre=pos+(k(0,5,6) if not far else k(0,2,3)*width)
        p.layer('eye'+suffix,self.face if far else None)
        profile=max(0,self.yaw/45-1) if not far else 0.
        # Local x runs left to right. Mirror the far eye before positioning.
        def local(points):
            return A(points)*((-width if far else width),1)+(pos,149)
        high=9.7 if f else 6.65
        upper=A([[-23,-1],[-13,-high+1.5],[0,-high],[14,-high*.58],[22,4]])
        lower=A([[-22,-1],[-13,5],[0,8.2 if f else 6.5],[11,7],[18,5]])
        upper=(1-profile)*upper+profile*A([[-28,-1],[-16,-4],[-4,-6],[10,-6],[17,-4]])
        lower=(1-profile)*lower+profile*A([[-24,0],[-14,3],[-1,6],[9,7],[15,8]])
        top,bot=local(upper),local(lower)
        p.pen(top,(1.1,3.7 if f else 3.1,2.65,1.58,.15))
        p.pen(bot,(1.5,1.3,1.08,.75,.05),55,((.6,.72),))
        if not f and not far and self.yaw<76:
            p.pen([bot[2]+[2,5],bot[3]+[0,4],bot[4]+[1,3]],(.05,.87,.06),88)
        if f:
            lift=width*(.6 if far else .94)
            p.pen([top[1],top[0]+(-side,-2.3),top[0]+(side*7*lift,-5*lift)],(2,3.3,.05))
            p.pen([top[1],top[1]+(side*5*lift,-1),top[1]+(side*11*lift,-5)],(.95,1.5,.05))
        p.pen([top[0]+(0,-4),top[1]+(0,-4.5),top[2]+(0,-4),top[3]+(0,-3)],(.1,1.1,1.25,.04),61)
        r=(9.6 if f else 8.4)*width**.7*(1-profile*.34)
        loop=np.linspace(0,2*np.pi,34)
        ring=A([np.cos(loop)*r,np.sin(loop)*9.2]).T+(centre,147.7)
        opening=np.vstack([curve(top),curve(bot)[::-1]])
        if far:
            profile_edge=self.face[-28:][::-1]
            limit=np.interp(opening[:,1],profile_edge[:,1],profile_edge[:,0])
            opening[:,0]=np.minimum(opening[:,0],limit-.45)
        p.layer('iris'+suffix,opening)
        p.fill(ring,61)
        p.line(ring,(1.2,1.95,1.4,1.8,1.2),29)
        p.fill((ring-(centre,147.7))*.65+(centre,146.4),21)
        p.fill((ring-(centre,147.7))*.215+(centre-.29*r,145.8),WHITE)
        p.tuft((centre,154),(centre+r*.6,153),(centre+r*.76,151),1.1,154)
        p.layer('brow'+suffix,self.face if far else None)
        ridge=A([[-34,-14],[-23,-22],[-13,-23],[6,-21],[22,-18.5],[28,-17]])
        ridge[:,1]+=(-4 if f else 0)
        ridge=ridge*(1-profile)+profile*A([[-53,-18],[-34,-23],[-14,-25],[0,-24],[13,-21],[21,-16]])
        ridge=local(ridge)
        if far and top[-1,0]>self.jaw[-4,0]:
            return
        if far:
            ridge[:,1]+=1.
        else:
            ridge[:,1]-=1.2*(1-profile)

        weight=7.6 if f else 11.2
        p.pen(ridge,(.2,weight*.56,weight*.92,weight,weight*.92,weight*.29),54)
        if not far or self.yaw<56:
            for j in range(3):
                x,y=ridge[-1]
                p.tuft((x-side*j*1.8,y+4),(x+side*2,y-2),(x+side*(5+j*2),y-6),1.1,47)
        ridge=curve(ridge)
        for i in range(26):
            t=self.rng.uniform(.16,1)
            y=self.rng.uniform(-.39,.5)*weight
            v=at(ridge,[t,max(t*.55,t-.13),max(0,t-.29)])
            v[:,1]+=A([y+1,y-1,y-3])*min(1,t*2.5)
            p.tuft(*v,self.rng.uniform(.62,1.85),self.rng.choice([27,28,32,35,42,122,145]))

    def nose(self):
        p,k,f=self.p,self.mix,self.f
        p.layer('nose')
        if f:
            bridge=k([[7,169],[9,178],[15,188],[15,194],[11,197],[5,201]],
                     [[62,156],[66,171],[77,187],[76,193],[71,197],[64,201]],
                     [[95,150],[102,164],[121,186],[121,192],[115,197],[105,202]])
        else:
            bridge=k([[11,154],[14,171],[22,186],[22,193],[18,197],[8,201]],
                     [[61,150],[69,169],[80,185],[80,191],[74,196],[65,201]],
                     [[99,150],[111,168],[126,186],[126,193],[121,197],[112,202]])
        # Project the nose tip further around the arc than its root.
        if self.yaw>45:
            t=self.t
            bridge[:,0]+=self.advance*A([8,8,11,11,9,6])
            p.fill(np.vstack((curve(bridge),[bridge[0,0]-2,202],[bridge[0,0]-3,bridge[0,1]])),WHITE)
        p.pen(bridge,(.1,1.38,2.04,1.34,.1) if self.yaw<=45 else (1.65*self.t**3,2.25,2.6,1.85,1.3))
        for name in ('wing','nostril_L','nose_base','nostril_R'):
            if name not in self.keys[0]:
                continue
            if name=='nostril_R' and self.yaw>=32 or name=='nose_base' and self.yaw>60:
                continue
            if name=='nostril_R':
                v=first.sample(self.keys[0][name])+(bridge[-1]-A([5 if f else 8,201]))
            elif name=='nose_base':
                v=self.part(name)
                if self.yaw>45:
                    v[:,0]+=bridge[-1,0]-(64 if f else 65)
            else:
                v=self.part(name)+[6*self.advance,0]
            if name.startswith('nostril') and not f:
                p.fill(v)
            else:
                p.line(v,(.05,1.75,2 if name.startswith('nostril') else 1.2,.1))
        x,y=bridge[1]
        for i in range(3):
            p.tuft((x-4+i*1.7,y+4+i*1.8),(x-5+i*1.7,y+7+i*1.8),(x-6+i*1.7,y+9+i*1.8),.72,102)

    def lips(self):
        p,k,f=self.p,self.mix,self.f
        p.layer('mouth')
        lip=self.part('mouth')
        u=np.linspace(0,1,len(lip))
        lip[:,0]+=self.advance*(7-3*u)
        if not f:
            lip[:,0]+=(1-u)**3*k(1.2,1.3,1.6)
        lift=3.55 if f else 3.3
        lip[:,1]-=lift*((1-u)**3+u**3*k(1,.7,0))
        p.line(lip,(1.8,2.55,1.48,1.25,1.75,1.05,1.9,1.1))
        p.pen([lip[0]+(-1,-1.7),lip[0],lip[0]+(3,1.6)],(.1,2.1,.1))
        if f:
            p.line(self.part('lip_bow')+[self.advance*5,0],(.05,1.03,.87,.08),65)
            p.line(self.part('lower_lip')+[self.advance*5,0],(.05,1.45,.15),51)
        else:
            v=k([[-17,241],[0,243],[15,240]],[[46,240],[61,243],[74,241]],[[94,241],[103,242],[110,240]])
            p.pen(v+[self.advance*5,0],(.04,1.08,.08),63)

    def head_hair(self):
        p,k,f=self.p,self.mix,self.f
        if f:
            self.knot()
            outer=k([[-83,166],[-97,150],[-110,126],[-112,92],[-103,56],[-85,31],[-52,11],[-15,1],
                      [20,2],[58,13],[85,34],[104,69],[111,103],[106,136],[84,166]],
                    [[-73,221],[-96,203],[-115,172],[-128,131],[-124,89],[-105,50],[-74,21],[-40,7],
                      [-4,0],[31,6],[62,21],[89,49],[98,78],[103,99],[103,117]],
                    [[-74,230],[-104,213],[-134,187],[-146,144],[-144,101],[-129,61],[-99,29],[-61,10],
                      [-22,1],[15,6],[49,20],[73,41],[86,63],[92,80],[95,101]])
            hairline=k([[-83,166],[-80,131],[-71,100],[-55,83],[-34,70],[-15,68],[1,73],[21,68],[46,73],[69,93],[80,124],[84,166]],
                       [[-54,172],[-49,143],[-39,117],[-20,92],[10,73],[36,68],[55,73],[70,70],[81,75],[92,84],[99,101],[103,117]],
                       [[-5,173],[0,142],[12,118],[27,97],[45,79],[60,70],[70,71],[75,69],[81,72],[87,79],[92,88],[95,101]])
        else:
            outer=k([[-90,163],[-103,133],[-107,104],[-103,72],[-93,48],[-75,29],[-49,12],[-18,4],
                      [4,1],[37,8],[66,20],[91,44],[104,73],[108,115],[90,164]],
                    [[-78,206],[-103,178],[-114,144],[-115,101],[-107,68],[-87,38],[-58,17],[-29,6],
                      [7,1],[35,6],[64,19],[84,40],[95,60],[100,83],[100,112]],
                    [[-81,228],[-107,199],[-128,160],[-132,121],[-128,82],[-108,48],[-84,29],[-51,12],
                      [-16,2],[18,4],[44,14],[66,26],[82,43],[89,57],[90,77]])
            hairline=k([[-90,163],[-85,130],[-79,112],[-80,83],[-73,64],[-56,53],[-20,49],[1,53],
                        [38,49],[67,56],[79,82],[80,113],[86,134],[90,164]],
                       [[-55,172],[-48,139],[-42,119],[-25,92],[-23,79],[-12,59],[23,51],[49,54],
                        [68,51],[80,56],[89,67],[94,82],[97,96],[100,112]],
                       [[1,172],[10,137],[15,116],[33,89],[30,76],[31,63],[52,51],[67,52],
                        [74,51],[79,52],[84,55],[87,61],[89,69],[90,77]])
        # Conceal the buried forehead edge and lift curls away from the active brow.
        if self.yaw>0:
            # Continue the hair up to the forehead stroke. Both edges meet under the cap.
            t=min(1,self.yaw/45)
            hairline[-3:-1,0]-=A([3.5,4])*t
            hairline[-1,0]-=t*1.4
        cap,edge=curve(outer),curve(hairline)
        back=curve(k([hairline[0],outer[0],outer[0]],
                     [[-55,170],[-65,202],outer[0]],[[0,170],[-34,212],outer[0]]))
        shape=np.vstack((cap,edge[::-1],back))
        p.layer('hair_mass')
        p.fill(shape,58 if f else 59)
        if self.yaw>=35:
            # The turned forehead overlaps the root of the far temple.
            anchor=self.jaw[-1]
            p.fill([hairline[-5],anchor,outer[-2],outer[-1],hairline[-2],hairline[-3]],58 if f else 59)
        p.layer('hair_locks',shape)
        if f:
            self.sweeps(edge)
        else:
            self.curls(shape)
        if not f:
            # A last family turns the far temple under the crown.
            temple=curve(hairline[-5:])
            rand=np.random.default_rng(36)
            for i in range(19):
                x,y=at(temple,rand.uniform(.12,.91))
                x+=rand.uniform(1,7)
                for j in range(3):
                    p.tuft((x-5,y+j*1.6),(x+1,y-6+j*1.8),(x+6,y+3+j*1.7),
                           rand.uniform(.7,1.9),rand.choice([29,41,47,87,126]))
        p.layer('hair_contour')
        # Turn the outline under the ear with a few broken ends at the nape.
        self.fringe(cap[:len(cap)-int(7+11*min(1,self.yaw/45))],not f)
        if self.yaw>0:
            p.line(back,(.1,1.48,2.15,1.3,.12))
            for u in np.linspace(.36,.96,11):
                x,y=at(back,u)
                p.tuft((x-5,y-6),(x-4,y-2),(x+self.rng.uniform(-5,2),y+self.rng.uniform(.2,3)),1.45,45)
        self.roots(edge)
        if f:
            for name in ('temple_L','wisp_L','bun_loop'):
                p.line(self.part(name),(.04,1.45,.9,.06),54)
            if self.yaw>=28:
                p.line(self.part('nape'),(.08,1.55,1.15,.05),58)
            else:
                p.line(first.sample(self.keys[0]['wisp_R'])+(self.yaw*.23,0),(.1,1.5,.83,.06),60)

    def fringe(self,edge,curly):
        """An irregular sequence of contour accents, in unequal overlapping families."""
        p,r=self.p,self.rng
        t=0
        while t<1:
            span=r.uniform(.016,.054) if curly else r.uniform(.055,.18)
            a,b,c=at(edge,[t,t+span*.55,t+span])
            n=normal(c-a)
            rise=r.uniform(.5,4.2) if curly else r.uniform(0,3)
            for j in range(5 if curly else 3):
                d=r.uniform(-2,1.4)
                p.tuft(a+n*d,b-n*(rise+j*.65),c+n*(d+1),r.uniform(1,2.65),r.integers(26,62))
            if curly and r.random()<.65:
                p.tuft(a+3*n,a-7*n+(c-a)*.35,b+n,1.2,37)
            t+=span*r.uniform(.65,1.12)

    def roots(self,edge):
        p,r,f=self.p,np.random.default_rng(419),self.f
        t=.023
        while t<.98-min(1,self.yaw/42)*.19:
            length=r.uniform(8,23) if f else r.uniform(5,10)
            for i in range(r.integers(4,10)):
                u=t+r.uniform(-.016,.016)
                a,b,c=at(edge,[u-.012,u,u+.012])
                n=normal(c-a)
                d=unit(c-a)
                h=r.uniform(.1,.95)*length
                side=r.uniform(-.6,.6)
                p.tuft(b+n*r.uniform(-1,2.2)-d*2,b-n*h*.32+d*side*h,b-n*h+d*h*side*.65,
                       r.uniform(.72,2.55),r.integers(23,58))
            t+=r.uniform(.018,.055)

    def curls(self,shape):
        """Place unequal hooks inside independently directed patches. Reserve quieter temples."""
        p,k,r=self.p,self.mix,self.rng
        # Moving centres of curl families across the crown, occiput and temples.
        patches=k([[-83,86,21,38],[-59,42,36,21],[-15,28,40,17],[28,27,25,17],[64,40,28,21],[93,89,13,36],[-88,115,13,21]],
                  [[-80,99,34,50],[-70,55,39,39],[-32,30,40,20],[9,24,36,18],[55,34,34,16],[-54,98,22,31],[-93,157,20,44]],
                  [[-87,112,41,54],[-78,66,36,39],[-42,40,46,28],[4,29,40,24],[50,32,32,17],[-18,94,31,49],[-85,169,42,39]])
        for light in (False,True):
            for idx,(cx,cy,rx,ry) in enumerate(patches):
                r=np.random.default_rng(2100+idx+int(light)*50)
                for j in range(round([34,38,32,23,23,20,21][idx]*(.52 if light else 1))):
                    a,b=r.uniform(-1,1,2)
                    o=A([cx+rx*a,cy+ry*b])
                    direction=r.normal(-.58+.45*a,.64)
                    size=r.uniform(4,11)
                    x=A([np.cos(direction),np.sin(direction)])
                    y=normal(x)
                    value=r.integers(76,151) if light else r.integers(20,51)
                    if light and idx in (1,2,4) and r.random()<.33:
                        value=r.integers(175,243)
                    for h in range(r.integers(2,6)):
                        width=size*r.uniform(.63,1.4)
                        start=o+y*(h-2)*1.55+x*r.uniform(-2,2)
                        end=start+x*width+y*r.uniform(-2,3)
                        control=(start+end)*.5-y*r.uniform(.24,1.06)*width
                        p.tuft(start,control,end,r.uniform(.48,1.13) if light else r.uniform(.74,2.8),value)
                    if not light and r.random()<.58:
                        p.tuft(end,end+y*5+x*2,end-x*3+y*4,1.75,31)

    def sweeps(self,edge):
        p,k,r=self.p,self.mix,self.rng
        # The bundle bends out at the temple before returning to the knot.
        knot=k([0,-9],[-48,-6],[-89,2])
        for i in range(47):
            u=(i+.45)/47
            a=at(edge,u)
            pull=2*u-1
            b=k([pull*161,32+pull**2*78],[-47+pull*176,21+max(0,-pull)*134],
                [-88+pull*160,5+max(0,-pull)*212])
            end=knot+[pull*44,0]
            self.lock(a,b,end,9 if i%4 else 15,r.random())
        # Underside, from nape to tie.
        for i in range(34):
            a=k([-100,151],[-86,216],[-74,229])
            b=k([(-1)**i*140,104],[-189,110],[-212,131])
            a=a+[i*3-19,14]
            self.lock(a,b+[i*4,10],knot,8,.4)

    def lock(self,a,b,c,breadth,light):
        p,r=self.p,self.rng
        path=bez(a,b,c,42)
        ns=normal(np.gradient(path,axis=0))
        for bright in (False,True):
            mid=r.uniform(.24,.77)
            for j in range(6 if bright else 14):
                t=np.clip(mid+r.normal(0,.053) if bright else r.random(),.03,.97)
                span=r.uniform(.024,.095) if bright else r.uniform(.06,.28)
                off=r.uniform(-.52,.52) if bright else r.uniform(-1,1)
                line=path+ns*(off*breadth+np.linspace(-1,1,len(ns))[:,None]*r.uniform(-2.5,2.5))
                v=at(line,np.linspace(max(0,t-span),min(t+span,1),9))
                if bright:
                    value=r.integers(68,125) if light<.8 else r.integers(125,238)
                    w=r.uniform(.42,1.42)
                else:
                    value=r.integers(19,49)
                    w=r.uniform(.7,3.1)
                p.line(v,(.06,w,.78*w,.03),value)

    def knot(self):
        p,k,r=self.p,self.mix,self.rng
        shape=self.part('bun',count=126)
        p.layer('bun')
        p.fill(shape,51)
        p.layer('bun_locks',shape)
        centre=k([0,-14],[-40,-14],[-82,-7])
        for i in range(34):
            u=i/34
            a=centre+[u*197-92,75]
            b=centre+[u*179-129,-24+np.sin(u*8)*51]
            c=centre+[u*174-27,-58+u*8]
            self.lock(a,b,c,7,r.random())
        # Separate the rolled outer lock from the tucked hair at its base.
        for i in range(7):
            start=centre+[-79+i*6,35+i*3]
            self.lock(start,centre+[14,39-i*4],centre+[81,-35+i*7],6,.35)
        p.layer('bun_edge')
        self.fringe(shape[:86],False)
        p.line(self.part('bun_loop_R'),(.1,1.5,.8,.1),52)

    def beard(self):
        p,k,r=self.p,self.mix,np.random.default_rng(940)
        # Split the jaw wrap, the descending sideburn, and the two halves of the lip.
        top=k([[-89,145],[-78,191],[-53,226],[-30,212],[0,208],[31,212],[53,226],[77,194],[89,148]],
              [[-54,145],[-35,186],[18,224],[32,212],[63,207],[83,211],[97,222],[100,218],[103,210]],
              [[3,149],[23,186],[70,222],[84,212],[105,207],[114,209],[117,220],[115,224],[113,229]])
        left=k([[-89,145],[-88,169],[-89,188],[-86,209],[-83,247]],
               [[-54,145],[-55,170],[-51,188],[-55,208],[-50,248]],
               [[3,149],[1,170],[5,190],[1,207],[5,250]])
        bottom=self.jaw[2:13].copy()
        bottom[:,1]+=1
        bottom[-2:]=k([[87,208],[89,148]],[[100,220],[103,210]],[[109,247],[113,229]])
        top[2:6,0]+=self.advance*A([6,6,5,2])
        boundary=curve(top)
        chin=curve(bottom)
        shape=np.vstack((boundary,chin[::-1],curve(left)[::-1]))
        p.layer('beard_mass')
        p.fill(shape,64)
        p.layer('beard_locks',shape)
        for light in (False,True):
            # Each family starts on the cheek and fans down to the chin.
            for j in range(54 if light else 168):
                u=r.random()
                x=left[2,0]+(bottom[:,0].max()-left[2,0])*u
                lower=np.interp(x,bottom[:8,0],bottom[:8,1])
                upper=np.interp(x,top[:,0],top[:,1])
                y=r.uniform(min(upper,lower),lower+2)
                lean=k((.48-u)*.63,.22-u*.42,.1-u*.31)+r.normal(0,.104)
                size=r.uniform(8,23)
                tone=r.integers(79,132) if light else r.integers(20,47)
                if light and j%11==0:
                    tone=225
                for i in range(r.integers(2,6)):
                    start=A([x+i*1.7,y+r.normal(0,4)])
                    end=start+A([lean+r.normal(0,.06),1])*size*r.uniform(.62,1.29)
                    p.tuft(start,(start+end)*.5+[r.uniform(-1.5,.8),0],end,
                           r.uniform(.52,1.23) if light else r.uniform(.94,2.25),tone)
        p.layer('beard_edge')
        p.pen(left,(.15,1.95,2.2,1.9,2.8),33,((.42,.49),))
        p.line(chin,(2.1,2.5,1.8,2.9,1.55,2.3,1.6))
        self.fringe(chin[:55],False)
        # Allow short locks to turn under the jaw on the outer edge.
        for u in (.12,.18,.33,.49,.63,.77):
            for j in range(4):
                x,y=at(chin[:62],u+j*.012)
                p.tuft((x-1,y-9),(x+1,y-4),(x+r.uniform(-1,3),y+r.uniform(0,3)),1.18,47)
        for j in range(87):
            # One seed per tuft keeps the other hairs still when an edge turns away.
            r=np.random.default_rng(713+j)
            u=r.random()
            x,y=at(boundary,u)
            if x>top[2,0] and (x<top[6,0] or top[8,0]-top[6,0]<9):
                continue
            dx=np.clip((self.chin-x)*.12,-6,6)
            if y<211:
                dx*=.65
            for i in range(r.integers(2,6)):
                a=A([x+r.uniform(-3,3),y+r.uniform(-5,3)])
                p.tuft(a,a+[dx*.3,5],a+[dx+r.uniform(-2,2),r.uniform(7,17)],r.uniform(.7,2.6),r.integers(20,59))
        opening=k([[-45,230],[-31,222],[1,220],[32,222],[45,230],[42,250],[27,262],[12,252],[0,248],[-15,252],[-29,262],[-42,252]],
                  [[22,230],[36,222],[62,220],[81,222],[92,230],[87,250],[76,260],[70,252],[59,248],[50,252],[41,261],[25,252]],
                  [[77,231],[88,222],[104,220],[111,222],[113,230],[111,243],[107,248],[104,247],[98,246],[96,250],[89,258],[79,248]])
        opening[1:4,1]-=1.25
        opening[:,0]+=self.advance*A([6,6,5,3,3,3,3,4,5,6,6,6])
        mouth=curve(np.vstack([opening,opening[0]]))
        p.layer('lip_reserve')
        p.fill(mouth,WHITE)
        for j in range(32):
            r=np.random.default_rng(617+j)
            u=r.uniform(.06,.94)
            a=at(mouth,u)
            if self.yaw>45 and a[0]>opening[3,0]-3:
                continue
            n=normal(at(mouth,u+.01)-at(mouth,u-.01))
            for i in range(3):
                o=a+[i*1.2,r.uniform(-1.5,1.5)]
                p.tuft(o-n*5,o-n*1.5+[1,1],o+n*r.uniform(.3,2.4),r.uniform(.45,1.3),r.integers(31,75))
        p.layer('moustache')
        r=np.random.default_rng(516)
        # Individual roots soften the boundary below the nose.
        for side in (-1,1):
            if side>0 and top[8,0]-top[6,0]<3:
                continue
            half=curve(top[4:7] if side==1 else top[4:1:-1])
            for u in np.linspace(.02,.78,13):
                x,y=at(half,u)
                p.tuft((x,y-r.uniform(.9,3.25)),(x+side*2,y+3),(x+side*5,y+6),1.36,43)
        for side in (-1,1):
            if side>0 and top[8,0]-top[6,0]<9:
                continue
            x,y=top[4+2*side]
            corner=opening[0 if side<0 else 4]
            p.fill([[x,y+4],[x-side*2,y-2],[x-side*9,y-5],corner,corner+[0,5]],50)
            for j in range(5):
                p.tuft((x-side*(10+j),y-5),(x-side*(3-j),y-5+j*.6),(x+side*2,y+6-j),1.42,39)
        p.layer('moustache_locks',shape)
        r=np.random.default_rng(29)
        for side in [-1,1]:
            half=curve(top[4:7] if side==1 else top[4:1:-1])
            for i in range(24):
                a=at(half,i/25)
                p.tuft(a+[0,r.uniform(-1,2)],a+[side*4,4],a+[side*r.uniform(4,9),r.uniform(7,11)],
                       r.uniform(.6,1.7),r.integers(75,155) if i%4==0 else r.integers(21,49))


        # Give the lip its own silhouette as the far cheek turns out of sight.
        if self.yaw>45:
            p.layer('lip_profile')
            corner=opening[4,0]
            t=self.t
            p.pen([(corner-1,222),(corner+2*t,227),(corner,232),(corner+1.5*t,237),(corner-2,245)],
                  (.2,2.6*t,1.75*t,2.2*t,.25),34)


def cell(plate,label,scale,background=WHITE):
    w,h=np.rint(A(first.CELL)*scale).astype(int)
    k=3
    canvas=np.full((h*k,w*k),background,np.uint8)
    def xy(v):
        return np.rint(((v+ORIGIN)*scale*k-.5)*16).astype(np.int32)
    for layer in plate.layers:
        target=canvas if layer.clip is None else canvas.copy()
        for path,tone in layer.paths:
            cv2.fillPoly(target,[xy(path)],tone,shift=4)
        if layer.clip is not None:
            mask=np.zeros_like(canvas)
            cv2.fillPoly(mask,[xy(layer.clip)],255,shift=4)
            cv2.copyTo(target,mask,canvas)
    img=Image.fromarray(cv2.resize(canvas,(w,h),interpolation=cv2.INTER_AREA))
    ImageDraw.Draw(img).text((w/2,489*scale),label,font=ImageFont.load_default(round(10*scale)),fill=65,anchor='mm')
    return img


@lru_cache(None)
def drawing(f,a):
    return Turn(f,a).draw()


def sheet(angles,scale,labels=None):
    w,h=np.rint(A(first.CELL)*scale).astype(int)
    img=Image.new('L',(len(angles)*w,2*h),WHITE)
    for i in range(2):
        for j,a in enumerate(angles):
            img.paste(cell(drawing(i,a),labels[j] if labels else str(a)+'°',scale),(j*w,i*h))
    return img



KEYS=(0,45,90)
PROOF=(0,20,45,65,90)


def path_data(points):
    # Keep individual pencil strokes selectable. Work in hundredths of a unit.
    coords=np.rint(points*100).astype(int)
    return 'M'+' '.join('%d %d'%(x,y) for x,y in coords)+'Z'


def write_svg(scale):
    lines=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{int(1350*scale)}" height="{int(1040*scale)}" viewBox="0 0 1350 1040">',
           '<rect id="paper" width="1350" height="1040" fill="white"/>']
    for i,character in enumerate(('man','woman')):
        lines.append(f'<g id="{character}">')
        for j,yaw in enumerate(KEYS):
            prefix=character+'-'+first.VIEWS[j]
            lines.append(f'<g id="{prefix}" transform="translate({225+450*j} {86+520*i})">')
            lines.append('<g transform="scale(.01)">')
            for layer in drawing(i,yaw).layers:
                key=prefix+'-'+layer.name
                clip=''
                if layer.clip is not None:
                    lines.append(f'<defs><clipPath id="{key}-mask"><path d="{path_data(layer.clip)}"/></clipPath></defs>')
                    clip=f' clip-path="url(#{key}-mask)"'
                lines.append(f'<g id="{key}"{clip}>')
                for path,value in layer.paths:
                    color='#'+('%02x'%value)*3
                    lines.append(f'<path fill="{color}" d="{path_data(path)}"/>')
                lines.append('</g>')
            lines.append('</g>')
            lines.append(f'<text x="0" y="407" font-family="sans-serif" text-anchor="middle" font-size="10" fill="#414141">{first.LABELS[j]}</text>')
            lines.append('</g>')
        lines.append('</g>')
    lines.append('</svg>')
    (OUT/'heads2.svg').write_text('\n'.join(lines)+'\n',encoding='utf8')


def process(scale=1.8):
    """Expose the actual splines, then the untextured layout, then final graphite."""
    w,h=np.rint(A(first.CELL)*scale).astype(int)
    img=Image.new('L',(3*w,2*h),WHITE)
    for i,yaw in enumerate((45,0)):
        model=Turn(i,yaw)
        model.structure()
        block=Plate()
        block.layer('levels')
        for y in first.GUIDES:
            block.pen([[-168,y],[0,y],[168,y]],(.03,.92,.03),159)
        guide,_,_=first.stages(BASE[i][int(yaw==45)],yaw==45)
        for key,m in guide.items():
            if key.startswith(('ball','turn','plane','eye_line','cheek','bun_axis')):
                block.line(first.sample(m),(.4,1.3,.7),120)
        block.pen(model.jaw,(1.1,1.8,1.2),49)
        for name in ('neck_L','neck_R','ear_L'):
            block.line(model.part(name),(.3,1.8,1.1),52)
        rough=Plate()
        rough.layer('guides')
        for path,value in block.layers[0].paths:
            rough.fill(path,195+value*.2)
        clean=drawing(i,yaw)
        for group in clean.layers:
            if group.name in ('neck','face_reserve','under_chin','hair_contour','beard_edge',
                              'bun_edge','moustache','moustache_locks') or group.name.endswith('_locks'):
                continue
            rough.layer(group.name,group.clip)
            for path,value in group.paths:
                if group.name in ('hair_mass','bun','beard_mass','lip_reserve'):
                    rough.line(path,(.6,1.3,.85),80)
                    break
                if value<WHITE:
                    rough.fill(path,64+value*.45)
        for j,(plate,label) in enumerate(zip((block,rough,clean),('CONSTRUCTION','ROUGH','CLEAN'))):
            img.paste(cell(plate,label,scale),(j*w,i*h))
    img.save(OUT/'passes2.png')


def comparison(scale=1.8):
    """Redraw both versions from their code at exactly the same scale and origin."""
    w,h=np.rint(A(first.CELL)*scale).astype(int)
    img=Image.new('L',(3*w,4*h),WHITE)
    for i in range(2):
        for j,yaw in enumerate(KEYS):
            name=first.LABELS[j]
            before=first.cell(BASE[i][j],'01    /    '+name,scale)
            after=cell(drawing(i,yaw),'02    /    '+name,scale)
            img.paste(before,(j*w,2*i*h))
            img.paste(after,(j*w,(2*i+1)*h))
    img.save(OUT/'before-after.png')


if __name__=='__main__':
    sheet(KEYS,2.4,first.LABELS).save(OUT/'heads2.png')
    sheet(PROOF,1.8).save(OUT/'turn2.png')
    comparison()
    process()
    write_svg(2.4)

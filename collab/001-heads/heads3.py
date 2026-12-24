"""Turn study. Run python3 -B heads3.py from this round. Requires ffmpeg.
All measures are drawing units. The keys, labels and pressure pen come from
the two preceding studies. No raster art is read by the drawing functions.
"""
import subprocess
import sys
sys.dont_write_bytecode = True
from functools import lru_cache
import numpy as np
import cv2
from PIL import Image
import heads2 as prev
from heads2 import (A, BASE, INK, KEYS, OUT, Plate, WHITE, at, cell, curve,
                    first, normal, path_data, unit)


def ramp(x,lo,hi):
    t=np.clip((x-lo)/(hi-lo),0,1)
    return t*t*(3-2*t)


def pencils(plate,a,b,c,width,tone,n=8):
    """One tapered quadratic per row. Keep them separate for SVG editing."""
    t=np.linspace(0,1,n)[None,:,None]
    a,b,c=(v[:,None,:] for v in (a,b,c))
    d=(1-t)*(b-a)+t*(c-b)
    q=(1-t)**2*a+2*(1-t)*t*b+t*t*c
    pressure=np.interp(t,[0,.21,.41,.73,1],[.04,.88,1,.73,.015])
    r=normal(d)*pressure*width[:,None,None]*.5
    paths=np.concatenate((q+r,(q-r)[:,::-1]),axis=1)
    plate.layers[-1].paths.extend(zip(paths,tone.astype(int).tolist()))


class Head(prev.Turn):
    def __init__(self,woman,yaw,pitch=0,stage=2):
        super().__init__(woman,yaw)
        self.pitch=pitch
        self.stage=stage

    def draw(self):
        self.structure()
        if self.stage<2:
            self.construction()
            if self.stage==0:
                return self.p
        self.head_hair()
        # Place the knot behind the forehead, including on the raised head.
        if self.f and self.stage==2:
            groups=self.p.layers
            rear=[g for g in groups if g.name.startswith("bun")]
            self.p.layers=rear+[g for g in groups if not g.name.startswith("bun")]
        if self.stage==1:
            self.p.layer("ear_detail")
            self.p.line(self.part("helix_L"),(.05,1.29,.1),80)
        else:
            self.near_ear()
        self.rng=np.random.default_rng(27)
        self.eye(-1)
        self.eye(1)
        self.nose()
        self.lips()
        if not self.f:
            self.beard()
        if self.pitch:
            self.nod()
        return self.p

    def construction(self):
        self.p=p=Plate()
        p.layer('axes')
        for level in first.GUIDES:
            p.pen([[-168,level],[0,level],[168,level]],(.04,.96,.04),176)
        guide,_,_=first.stages(self.keys[self.i],self.i)
        for name,mark in guide.items():
            if name.startswith(('ball','turn','plane','eye_line','cheek','bun_axis')):
                p.line(first.sample(mark),(.4,1.35,.7),120 if not self.stage else 191)
        p.pen(self.jaw,(1,1.7,1),65)
        if self.yaw==0:
            p.line(first.sample(self.keys[0]['ear_R']),(.3,1.8,1.1),62)
        for name in ('neck_L','neck_R','ear_L'):
            p.line(self.part(name),(.3,1.8,1.1),62)

    def structure(self):
        p,k,f=self.p,self.mix,self.f
        self.root=k(*[q['ear_L'].frame[:2] for q in self.keys])
        self.chin=k(0,51,89 if f else 94)
        if f:
            # Ear, angle, chin shelf, mental fold, lips, alar base, orbit, forehead.
            jaw=k([[-83,143],[-82,192],[-72,230],[-61,255],[-41,279],[-20,294],[0,300],[22,293],
                   [43,277],[59,258],[67,244],[70,235],[73,227],[76,215],[80,199],[84,176],[84,150],[84,119],[76,93],[60,58]],
                  [[-52,160],[-51,204],[-42,232],[-28,251],[6,276],[32,290],[51,294],[68,290],
                   [81,277],[90,259],[96,244],[98,236],[100,227],[102,215],[106,199],[105,175],[102,150],[104,119],[96,93],[78,58]],
                  [[-4,165],[-3,202],[9,233],[22,248],[52,267],[73,280],[89,284],[101,280],
                   [105,270],[104,257],[109,246],[112,238],[109,232],[114,224],[105,202],[100,176],[95,150],[101,119],[94,93],[69,58]])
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
        jaw[7,1]-=.45*self.advance
        self.chin+=6*self.advance
        # The bridge takes ownership of the silhouette as the eye turns away.
        self.orbit=ramp(self.yaw,50,60)
        jaw[-5,0]-=self.orbit*6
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
        if f:
            p.layer('far_hoop')
            cx=k(87,102,68)-3.4*np.sin(self.t*np.pi)*(1-self.i)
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
        neck[1][:,1]-=np.linspace(1,0,36)**2*k(0,14,20 if f else 8)
        if self.pitch:
            for n in neck:
                delta=n[0]-n[4]
                n[0]=n[0]+unit(delta)*48
        p.fill(np.vstack((neck[0],neck[1][::-1],[0,110],[-63,125])),WHITE)
        for j,n in enumerate(neck):
            p.line(n,(2.2,2.68,1.9,2.4,1.15,1.5,.06),47)
            sweep=at(n,np.linspace(.47,.88,15))
            p.line(sweep+normal(np.gradient(sweep,axis=0))*np.linspace(1.8,-.6,len(sweep))[:,None],(.1,.93,.04),105)
            p.line(self.part('tendon_'+'LR'[j]),(.04,.84,1.16,.43,.04),89)
        p.layer("neck_accents")
        for sign,n in zip((-1,1),neck):
            p.line(at(n,np.linspace(.24,.56,13))+[sign*1.6,.2],(.06,.95,.06),93)

        p.layer('under_chin')
        for i in range(10):
            x=self.chin+k(-22,-46,-66)+i*5
            y=np.interp(x,jaw[2:9,0],jaw[2:9,1])-3
            length=(1-abs(i-4)/6)*k(18,18,15)*(1+max(0,self.pitch)*.044)*self.rng.uniform(.7,1.15)
            p.pen([(x,y),(x-length*.5,y+length*.6),(x-length*.98,y+length)],(.4,1.1,.05),95)
        p.layer('face_reserve')
        outline=curve(jaw)
        p.fill(np.vstack((outline,[0,27],[-63,40],[-91,78],self.root+[-5,-39])),WHITE)
        p.layer('jaw')
        p.pen(jaw,(1.1,1.55,2.12,2.6,2.4,2.95,2.52,2.24,1.63,1.57,1.36,1.85,2.35,1.4),INK,
              ((.29,.294),(.90,.903)))
        p.pen([jaw[4]+[-4,-4],jaw[5]+[-1,2],jaw[6]+[7,1]],(.06,1.05,.06),91)
        self.face=outline
        if f:
            p.pen([jaw[-5]+[1,-6],jaw[-4]+[-1,5],jaw[-3]+[-1,8]],(.03,.82,.04),84)
            p.pen([jaw[6]+[-6,-.6],jaw[7]+[2,-2],jaw[8]+[3,-7]],(.04,.92,.05),109)
        # Short second touch at the jaw turn.
        p.pen([jaw[2]+[-2,-7],jaw[3]+[-1,2],jaw[4]+[0,2]],(.06,1.1,.05),92)

    def eye(self,side):
        p,k,f=self.p,self.mix,self.f
        far=side==1
        suffix='_R' if far else '_L'
        # Far eye travels to the silhouette and is covered as the bridge passes it.
        if far and self.yaw>=75:
            return
        s=ramp(self.yaw,43,73)
        pos=k(-43 if f else -44,13,74 if f else 76) if not far else k(43 if f else 44,79,111)-2*s
        if not far:
            pos+=self.advance*5.0
        width=k(1,1.03, .64) if not far else k(1,.62,.30)*(1-.25*s)
        centre=pos+(k(0,5,6) if not far else k(0,2,3)*width)
        if far:
            # Hide the inner corner behind the root of the projected nose.
            # Leave the lateral canthus inside the face until it rolls out of view.
            pos=min(pos,self.jaw[-4,0]-width*24-2)
            centre=pos+width*1.5
            inside=pos-28*width+(57*width+3)*ramp(self.yaw,49,61)
            self.eye_cut=inside
            def socket(y):
                return inside-1.65+.017*(y-148)**2
            rim=self.face[-37:][::-1]
            boundary=at(rim,np.linspace(0,1,100))
            inner=socket(boundary[:,1])
            edge=np.maximum(inner,boundary[:,0]-1)
            eye_clip=np.vstack((np.c_[edge,boundary[:,1]],np.c_[inner,boundary[:,1]][::-1]))
        p.layer('eye'+suffix,eye_clip if far else None)
        profile=max(0,self.yaw/45-1) if not far else 0.
        # Local x runs left to right. Mirror the far eye before positioning.
        def local(points):
            return A(points)*((-width if far else width),1)+(pos,149)
        high=9.7 if f else 6.65
        upper=A([[-23,-1],[-13,-high+1.5],[0,-high],[14,-high*.58],[22,4]])
        lower=A([[-22,-1],[-13,5],[0,8.2 if f else 6.5],[11,7],[18,5]])
        upper=(1-profile)*upper+profile*A([[-28,-1],[-16,-4],[-4,-6],[10,-6],[17,-4]])
        lower=(1-profile)*lower+profile*A([[-24,0],[-14,3],[-1,6],[9,7],[15,8]])
        if far:
            # The outer canthus turns away first. The iris continues behind the orbit.
            dome=np.linspace(1,0,5)
            upper[:,1]+=s*(2.7*dome-1)
            lower[:,1]-=s*(4*dome+1)
        if self.pitch<0:
            upper[:,1]+=A([0,2,3,2,0])
            lower[:,1]-=A([0,1,1,1,0])
        top,bot=local(upper),local(lower)
        if self.stage==1:
            p.pen(top,(.6,2.2,1),71)
            p.pen(bot,(.3,1.1,.06),109)
            p.pen(local([[-31,-16],[-16,-22],[22,-17]]),(.5,4,1.6),86)
            p.pen([(centre-7*width,144),(centre-6*width,152),(centre,155),(centre+6*width,152),(centre+7*width,144)],(1,2,1),79)
            return
        p.pen(top,(1.1,3.7 if f else 3.1,2.65,1.58,.15))
        p.pen(bot,(1.5,1.3,1.08,.75,.05),55,((.6,.72),))
        if not f and not far and self.yaw<87:
            p.pen([bot[2]+[2,5],bot[3]+[0,4],bot[4]+[1,3]],(.05,.87*(1-ramp(self.yaw,54,87)),.06),88)
        if f:
            lift=width*(.46 if far else .91)
            p.pen([top[1],top[0]+(-side,-2.3),top[0]+(side*7*lift,-5*lift)],(2,3.3,.05))
            p.pen([top[1],top[1]+(side*5*lift,-1),top[1]+(side*11*lift,-5*lift)],(.95,1.5,.05))
        p.pen([top[0]+(0,-4),top[1]+(0,-4.5),top[2]+(0,-4),top[3]+(0,-3)],(.1,1.1,1.25,.04),61)
        r=(9.6 if f else 8.4)*width**.7*(1-profile*.34)
        loop=np.linspace(0,2*np.pi,34)
        ring=A([np.cos(loop)*r,np.sin(loop)*9.2]).T+(centre,147.7-self.pitch*.135)
        opening=np.vstack([curve(top),curve(bot)[::-1]])
        if far:
            profile_edge=self.face[-28:][::-1]
            limit=np.interp(opening[:,1],profile_edge[:,1],profile_edge[:,0])
            opening[:,0]=np.maximum(socket(opening[:,1]),np.minimum(opening[:,0],limit-1))
        p.layer('iris'+suffix,opening)
        p.fill(ring,61)
        p.line(ring,(1.2,1.95,1.4,1.8,1.2),29)
        p.fill((ring-(centre,147.7))*.65+(centre,146.4-self.pitch*.05),21)
        p.fill((ring-(centre,147.7))*.215+(centre-.29*r,145.8-self.pitch*.11),WHITE)
        p.tuft((centre,154),(centre+r*.6,153),(centre+r*.76,151),1.1,154)
        p.layer('brow'+suffix,self.face if far else None)
        ridge=A([[-34,-14],[-23,-22],[-13,-23],[6,-21],[22,-18.5],[28,-17]])
        ridge[:,1]+=(-4 if f else 0)
        ridge=ridge*(1-profile)+profile*A([[-53,-18],[-34,-23],[-14,-25],[0,-24],[13,-21],[21,-16]])
        ridge=local(ridge)
        if far:
            ridge[:,0]+=37*ramp(self.yaw,47,69)
            ridge[:,1]+=1.
        else:
            ridge[:,1]-=1.2*(1-profile)

        weight=7.6 if f else 11.2
        p.pen(ridge,(.2,weight*.56,weight*.92,weight,weight*.92,weight*.29),54)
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
            bridge[:,0]+=self.advance*A([8,8,11,11,9,6])
        bridge[0]=(1-self.orbit)*bridge[0]+self.orbit*self.jaw[-4]
        bridge[1,0]=(1-self.orbit)*bridge[1,0]+self.orbit*(self.jaw[-4,0]+k(0,2,7 if f else 12))
        # Follow the tip's longer arc as the bridge passes over the inner canthus.
        bridge[2:4,0]+=self.advance*(1-self.t)*11
        bridge[3,0]+=self.advance*1.25
        bridge[4,0]+=self.advance*2.5
        if self.yaw<75:
            reveal=ramp(self.yaw,46,54)*(1-ramp(self.yaw,56,60))
            bridge[0]+=reveal*(A([self.eye_cut-2,147])-bridge[0])
        if self.yaw>0:
            p.fill(np.vstack((curve(bridge),[bridge[0,0]-9,202],[bridge[0,0]-8,bridge[0,1]])),WHITE)
        if 45<self.yaw<65:
            amount=ramp(self.yaw,45,54)*(1-ramp(self.yaw,57,65))
            x,y=bridge[0]
            p.pen([(x+3*amount,y-13*amount),(x,y-6*amount),(x,y+1)],A([.05,1.45,1.03])*amount,52)
        p.pen(bridge,A([.1,1.38,2.04,1.34,.1])+ramp(self.yaw,42,69)*A([1.55,.87,.56,.51,1.2]))
        if self.stage==1:
            return
        for name in ('wing','nostril_L','nose_base','nostril_R'):
            if name not in self.keys[0]:
                continue
            if (name=='nostril_R' and self.yaw>=32) or (name=='nose_base' and self.yaw>=60):
                continue
            if name=='nostril_R':
                v=first.sample(self.keys[0][name])+(bridge[-1]-A([5 if f else 8,201]))
            elif name=='nose_base':
                v=self.part(name)
                if self.yaw>45:
                    v[:,0]+=bridge[-1,0]-(64 if f else 65)
            else:
                v=self.part(name)+[6*self.advance,0]
            if name.startswith('nostril') and self.pitch>0:
                v[:,1]=v[:,1].mean()+1.5*(v[:,1]-v[:,1].mean())-1
            amount=1.
            if name in ('nostril_R','nose_base'):
                amount=1-(ramp(self.yaw,12,32) if name=='nostril_R' else ramp(self.yaw,45,60))
                v=v.mean(0)+(v-v.mean(0))*amount
            if name.startswith('nostril') and not f:
                p.fill(v)
            else:
                p.line(v,(.05,1.75*amount,2*amount if name.startswith('nostril') else 1.2,.1))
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
        self.lip=lip
        if self.stage==1:
            p.line(lip,(.6,1.85,.5),58)
            return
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
        back=curve([hairline[0],k([-90,165],[-65,202],[-34,212]),outer[0]])

        shape=np.vstack((cap,edge[::-1],back))
        if self.stage==1:
            p.layer('hair_plan')
            p.line(cap,(1,2,1),69)
            p.line(edge,(.4,1.7,.5),82)
            p.line(back,(.4,1.7,.5),82)
            return
        p.layer('hair_reserve')
        p.fill(shape,WHITE)
        p.layer('hair_locks',shape)
        if f:
            self.sweeps(hairline,outer)
        else:
            self.curls()
        p.layer('hair_contour')
        if f:
            self.fringe(cap[:39],False)
            self.fringe(cap[93:],False)
            self.wrap()
        else:
            p.line(cap,(.7,1.8,1.45,1.9,1.2,1.74,.3),43)
            self.fringe(cap,True)
        p.layer("hair_nape")
        p.line(back,(.1,1.9,2.15,1.3,.12))
        p.layer("hair_roots")
        self.roots(edge)
        if f:
            p.layer('bun_loop')
            p.line(self.part('bun_loop'),(.04,1.45,.9,.06),54)
            p.layer('temple')
            for name in ('temple_L','wisp_L'):
                p.line(self.part(name),(.04,1.45,.9,.06),54)
            reveal=ramp(self.yaw,12,45)
            v=self.part('nape')
            p.line(v[:1]+(v-v[:1])*reveal+(outer[0]-v[0])*(1-reveal),A([.08,1.55,1.15,.05])*reveal,58)
            v=first.sample(self.keys[0]['wisp_R'])
            p.line((v-v[:1])*(1-reveal)+v[:1]+(edge[-3]-v[0])*reveal,A([.1,1.5,.83,.06])*(1-reveal),60)

    def roots(self,edge):
        r=np.random.default_rng(419)
        t=.018
        while t<.99:
            length=r.uniform(9,22) if self.f else r.uniform(5,12)
            for i in range(r.integers(4,11)):
                u=(t+r.uniform(-.016,.016))*(1-.18*ramp(self.yaw,0,45))
                a,b,c=at(edge,[u-.012,u,u+.012])
                n=normal(c-a)
                d=unit(c-a)
                h=r.uniform(.1,.95)*length
                side=r.uniform(-.6,.6)
                self.p.tuft(b+n*r.uniform(-1,2.2)-d*2,b-n*h*.32+d*side*h,b-n*h+d*h*side*.65,
                            r.uniform(.72,2.55),r.integers(23,58))
            t+=r.uniform(.018,.049)

    def curls(self):
        """A comb of uneven curl families on meridians of the skull.
        Rotate their roots in longitude. Neighbours share the bend of the parent hook.
        The paper is the only ground, including behind the ear.
        """
        r=np.random.default_rng(974)
        y,longitude=np.mgrid[-8:246:5.8,-3.6:2.15:.053].reshape(2,-1)
        count=len(y)
        y+=r.normal(0,1.72,count)
        longitude+=r.normal(0,.016,count)
        angle=longitude+np.deg2rad(self.yaw)
        # Project beyond the hairline, then occlude at its drawn contour.
        radius=self.mix(114,124,134)
        mid=self.mix(0,-6,-13)
        x=mid+radius*np.sin(angle)
        centres=np.c_[x,y]
        light=np.exp(-((y-30)/51)**2)*(.64+.33*np.cos(longitude*6))
        lean=r.normal(-.63+.45*np.sin(5*longitude+y*.055),.52,count)
        size=r.uniform(9,18,count)
        arch=r.uniform(.42,1.24,count)*r.choice([-1,1],count,p=[.16,.84])
        shade=r.uniform(22,60,count)+light*18
        # Denser short under-strokes behind the ear and below the occiput.
        shadow=(y>122)&(abs(angle)<1.58)
        pivot=centres[shadow]
        down=np.c_[np.sin(angle[shadow])*-4,np.full(len(pivot),12.)]
        for i in range(4):
            offset=A([i*1.8-3,0])
            origin=pivot+offset
            pencils(self.p,origin,origin+down*.45+[3,0],origin+down,
                    np.full(len(origin),2.48),np.full(len(origin),38+i*3))
        # Keep the lighter streaks in small groups over the forehead.
        for detail in [False, True]:
            m=3 if detail else 5
            idx=np.repeat(np.arange(count),m)
            n=len(idx)
            theta=lean[idx]+r.normal(0,.16,n)
            d=np.c_[np.cos(theta),np.sin(theta)]
            h=normal(d)
            w=size[idx,None]*r.uniform(.68,1.15,(n,1))
            j=(np.arange(n)%m-(m-1)*.5)
            o=centres[idx]+h*(j*1.55+r.normal(0,.54,n))[:,None]+d*r.normal(0,1.6,(n,1))
            a=o-d*w*.5
            b=o-h*w*(arch[idx]+r.normal(0,.13,n))[:,None]+d*r.uniform(-3,3,(n,1))
            c=o+d*w*.5+h*r.normal(0,1.7,(n,1))
            if detail:
                thick=r.uniform(.36,1.16,n)
                tone=(r.uniform(53,127,count)+r.uniform(37,116,count)*light)[idx]
            else:
                thick=r.uniform(1.65,3.9,n)*(1-.27*light[idx])
                tone=shade[idx]+r.uniform(-9,13,n)
            # Each stroke keeps its seed. Cull only outside the clipping contour.
            keep=(abs(angle[idx])<1.58)&(y[idx]<self.mix(190,232,256)+22)
            if detail:
                keep&=(r.random(count)<(.32+.32*light))[idx]
            pencils(self.p,a[keep],b[keep],c[keep],thick[keep],tone[keep])

    def bundle(self,rails,seed,density=345):
        """Fan pencil strokes between neighbouring quadratic flow guides."""
        r=np.random.default_rng(seed)
        n=density
        u=(np.arange(n)+r.uniform(0,1,n))/n
        j=u*(len(rails)-1)
        t=(j%1)[:,None,None]
        i=j.astype(int)
        rail=rails[i]*(1-t)+rails[i+1]*t
        rail[:,1]+=r.normal(0,2.6,(n,2))
        a,b,c=rail.transpose(1,0,2)
        def point(t):
            t=t[:,None]
            return (1-t)**2*a+2*t*(1-t)*b+t*t*c
        sheen=.5+.5*np.cos(u*41+np.sin(u*21)*3)
        for pass_no in range(4):
            if pass_no==3:
                mid=.38+.15*np.cos(u*16)+r.normal(0,.054,n)
                span=r.uniform(.035,.21,n)
                w=r.uniform(.32,1.17,n)
                tone=r.uniform(56,96,n)+sheen**4*r.uniform(53,160,n)
            else:
                mid=.14+.34*pass_no+r.normal(0,.065,n)
                span=r.uniform(.21,.4,n)
                w=r.uniform(1.4,3.1,n)
                tone=r.uniform(23,55,n)+sheen*r.uniform(0,22,n)
            l,h=point(mid-span),point(mid+span)
            centre=2*point(mid)-(l+h)*.5
            pencils(self.p,l,centre,h,w,tone,11)

    def knot(self):
        p=self.p
        centre=self.mix([0,-11],[-40,-11],[-83,0])
        self.tie=centre
        outline=curve(A([[-67,38],[-81,14],[-77,-12],[-59,-35],[-26,-49],
                         [6,-52],[42,-44],[67,-27],[81,-6],[79,20],[59,40],[14,57],[-33,57],[-67,38]])+centre)
        p.layer('bun')
        if self.stage==1:
            p.line(outline,(.6,1.8,.8),86)
            return
        p.fill(outline,WHITE)
        p.layer('bun_locks',outline)
        self.bundle(centre+A([[[-91,44],[-112,-41],[-39,-70]],
                              [[-68,64],[-72,-38],[6,-64]],
                              [[-48,75],[-17,-34],[39,-68]],
                              [[-27,72],[46,-6],[49,-65]],
                              [[-12,74],[96,0],[65,-65]],
                              [[15,79],[132,30],[85,-41]]]),184,221)
        p.layer('bun_edge')
        self.fringe(outline[:89],False)
        p.line(self.part('bun_loop_R'),(.1,1.5,.8,.1),52)

    def sweeps(self,edge,outer):
        # Lateral flow, crown and far temple run back into the same gathering point.
        k=self.mix
        tie=self.tie
        a=np.vstack((outer[[1,0]],(outer[0]+edge[0])*.5,edge))
        b=k([[-156,66],[-138,92],[-124,103],[-119,119],[-109,96],[-85,93],[-68,59],[-55,51],
             [-30,35],[2,43],[40,31],[71,40],[87,50],[123,63],[147,85]],
            [[-186,87],[-154,116],[-128,111],[-115,115],[-97,96],[-80,79],[-54,72],[-34,46],
             [-20,36],[4,25],[21,29],[46,21],[91,41],[117,44],[129,56]],
            [[-207,117],[-189,147],[-142,138],[-113,137],[-101,125],[-78,107],[-52,99],[-20,78],
             [0,51],[12,44],[33,35],[62,21],[81,20],[101,22],[109,24]])
        c=tie+np.c_[np.linspace(-60,71,len(a)),np.full(len(a),-15)]
        rails=np.stack([a,b,c],axis=1)
        self.bundle(rails,491,538)

    def wrap(self):
        # Broken, long return strokes over the join, continuing inside the knot.
        tie=self.tie
        self.p.layer('gather')
        r=np.random.default_rng(928)
        for j in range(58):
            off=np.clip(r.normal(3,14),-17,29)
            end=tie+[off+27,-29]
            start=tie+[off-9,49]
            self.p.tuft(start,tie+[off-18,6],end,r.uniform(.5,1.41),r.choice([27,34,46,51,91,120]))

    def beard(self):
        """Build from the sideburn to each corner of the actual mouth.
        Stroke starts recede under the lower lip. There is no knockout path.
        """
        p,k=self.p,self.mix
        lip=self.lip
        l,r=lip[[0,-1]]
        mid=at(lip,k(.5,.58,.82))
        a=k([-89,150],[-54,148],[2,150])
        b=k([-77,194],[-32,188],[23,189])
        far=k([88,155],[102,196],[112,223])
        j=self.jaw
        fold=ramp(self.yaw,40,88)
        # The far corner continues around the muzzle, behind its silhouette.
        right=r+[fold*25,0]
        top=A([a,b,(b+l)*.5+[-2,5],l+[-11,1],l+[-6,-1],l+[0,15],l+[9,31],
               mid+[-12,29],mid+[-5,17],mid+[5,17],mid+[12,28-17*fold],right+[-10,30-14*fold],right+[0,16],
               right+[5,1],right+[k(11,5,5),3],(far+right)*.5+[k(12,2,2)+fold*12,4],far+[fold*49,0]])
        upper=curve(top)
        if self.stage==1:
            p.layer('beard_plan')
            p.line(upper,(.3,1.5,.5),92)
            p.pen([l,mid+[0,-23],r],(.3,2,.5),74)
            return
        p.layer('beard_locks',np.vstack((self.face,[0,137])))
        rng=np.random.default_rng(401)
        def root_height(x):
            return np.interp(x,np.maximum.accumulate(upper[:,0]),upper[:,1])
        # Short downward marks in overlapping rows, curling towards the chin.
        # Root spacing is tied to the moving corners and sideburns.
        for detail in (False,True):
            n=410 if detail else 2180
            x=np.interp(rng.random(n),[0,.36+.18*fold,.55+.14*fold,.73+.1*fold,1],
                        [a[0]-7,l[0],mid[0],right[0],far[0]+8+49*fold])
            y0=root_height(x)
            length=rng.uniform(10,29,n)
            dx=np.clip((self.chin-x)*.006,-.37,.34)+.08*np.sin(x*.24)+rng.normal(0,.16,n)
            y1=np.interp(x,j[2:9,0],j[2:9,1])+8
            y=y0+rng.uniform(-.055,1,n)*np.maximum(4,y1-y0)
            start=np.c_[x,y]
            end=start+np.c_[dx*length,length]
            control=(start+end)*.5+np.c_[rng.normal(-.8,1.27,n),rng.normal(0,1,n)]
            tone=rng.uniform(70,149,n) if detail else rng.uniform(22,69,n)
            w=rng.uniform(.38,1.32,n) if detail else rng.uniform(1.15,2.94,n)
            pencils(p,start,control,end,w,tone)
        p.layer('beard_edge',np.vstack((self.face,[0,137])))
        p.pen([a,(a+j[1])*.5+[3,1],j[1],j[2]],(.12,2,1.9,2.4),35)
        p.line(self.face[18:79],(1.85,2.34,1.34,2.62,.06))
        for u in rng.uniform(.02,.96,79):
            x,y=at(upper,u)
            dx=np.clip((self.chin-x)*.1,-4,4)
            for i in range(3):
                o=A([x+i*1.1,y+rng.uniform(-5,3)])
                p.tuft(o,o+[dx*.4,5],o+[dx,13],rng.uniform(.57,1.51),rng.integers(32,94))
        # Short soul patch and hairs turning under the lip towards the jaw.
        for u in rng.uniform(-1,1,42):
            x=mid[0]+u*11
            y=245-abs(u)*1+rng.normal(0,.9)
            p.tuft((x,y),(x-u*2,y+6),(x-u*3,y+13),rng.uniform(.45,1.53),rng.integers(36,99))
        p.layer('moustache')
        for side,corner in ((-1,l),(1,r)):
            span=abs(mid[0]-corner[0])
            for u in rng.uniform(0,1,99):
                root=mid+[side*(.15+u*span*.99),-24+u*u*13+rng.uniform(-1,2)]
                tip=mid+[side*(span*u+(.05+u)*rng.uniform(5,10)),-12+u*u*15+rng.uniform(-1.8,1.8)]
                if side==1:
                    tip[0]=min(tip[0],j[11,0])
                    tip[1]-=fold*u*u*8
                control=(root+tip)*.5+[side*2,-3]
                p.tuft(root,control,tip,rng.uniform(.74,2.28),rng.choice([26,33,39,46,55,62,101]))
        p.pen([l,l+[9,1],mid+[-5,-6],mid+[-1,-5],mid+[5,-6],r],(.1,.72,.46,.82,.6,.1),79)


    def nod(self):
        """Rotate drawing points around the transverse axis at ear height.
        Depth is measured along the head's forward axis. A separate nose wedge
        projects beyond the cheeks. The fixed shoulders are outside this rotation.
        """
        phi=np.deg2rad(self.pitch)
        cp,sp=np.cos(phi),np.sin(phi)
        turn=np.sin(np.deg2rad(self.yaw))
        centre=self.mix(0,54,102)
        ear=self.mix(-99,-71,-16)

        def rotate(q,name):
            x,y=q.T
            if name.startswith('bun'):
                z=-35+(.19*(y+20))
            elif name=='gather':
                z=-35+84*ramp(y,-12,56)
            else:
                # The eye sockets sit on a shallow plane above round cheeks.
                if not self.yaw:
                    front=1-.11*(x/68)**2-.8*ramp(abs(x),64,112)
                    front=np.clip(front,0,1)
                else:
                    front=1-(1-ramp(x,ear-12,centre))**1.6
                    front=.67*front+.33*ramp(x,-74,-8)
                z=6+front*105
                z-=16*ramp(y,238,310)
                if self.pitch>0:
                    z+=22*ramp(y,218,302)*front
                z-=30*(1-front)*ramp(-x,91,128)
                z*=ramp(y,0,90)
                if name=='nose':
                    z+=22*ramp(y,154,188)*(1-ramp(y,188,203))
                if name=='far_hoop':
                    z=0*x+(91 if self.yaw else 0)
                if name in ('ear_L','hoop_L','far_ear'):
                    z=0*x
            # Roll the silhouette over the vault, maintaining the crown height.
            forward=(y-166)*sp+z*(cp-1)
            yn=166+(y-166)*cp-z*sp
            if name.startswith(('hair','face_reserve')):
                yn-=9*(1-ramp(y,0,66))
            return np.c_[x+turn*forward,yn]
        for g in self.p.layers:
            if g.name.startswith("neck") or not g.paths:
                continue
            if g.clip is not None:
                g.clip=rotate(g.clip,g.name)
            paths,tones=zip(*g.paths)
            q=rotate(np.vstack(paths),g.name)
            g.paths=list(zip(np.split(q,np.cumsum(list(map(len,paths)))[:-1]),tones))


@lru_cache(8)
def drawing(f,a,pitch=0,stage=2):
    return Head(f,a,pitch,stage).draw()


def sheet(angles,scale,labels=None):
    w,h=np.rint(A(first.CELL)*scale).astype(int)
    img=Image.new('L',(len(angles)*w,2*h),WHITE)
    for i in range(2):
        for j,a in enumerate(angles):
            img.paste(cell(drawing(i,a),labels[j] if labels else str(a)+'°',scale),(j*w,i*h))
    return img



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
    (OUT/'heads3.svg').write_text('\n'.join(lines)+'\n',encoding='utf8')


def pitch_sheet(scale):
    w,h=np.rint(A(first.CELL)*scale).astype(int)
    img=Image.new('L',(4*w,2*h),WHITE)
    for i in range(2):
        for j,(yaw,pitch) in enumerate(((0,20),(45,20),(0,-20),(45,-20))):
            label=('UP' if pitch>0 else 'DOWN')+' 20°    /    '+first.LABELS[yaw//45]
            img.paste(cell(drawing(i,yaw,pitch),label,scale),(w*j,h*i))
    return img


def turn_sheet():
    # One continuous reading order per character, with a half-cell indent
    # on the second line so the two endpoints have the same margin.
    w,h=540,624
    img=Image.new('L',(10*w,4*h),WHITE)
    for f in (0,1):
        for i,a in enumerate(range(0,91,5)):
            tile=cell(drawing(f,a),str(a)+'°',1.2)
            img.paste(tile,((i%10)*w+(i//10)*w//2,(2*f+i//10)*h))
    return img


def stages(scale=1.8):
    w,h=np.rint(A(first.CELL)*scale).astype(int)
    img=Image.new('L',(3*w,2*h),WHITE)
    for f,yaw in enumerate((45,0)):
        for j,name in enumerate(('CONSTRUCTION','ROUGH','CLEAN')):
            img.paste(cell(drawing(f,yaw,stage=j),name,scale),(j*w,f*h))
    return img


def comparison(scale=1.8):
    w,h=np.rint(A(first.CELL)*scale).astype(int)
    img=Image.new('L',(3*w,4*h),WHITE)
    for f in (0,1):
        for j,yaw in enumerate(KEYS):
            label=first.LABELS[j]
            img.paste(cell(prev.drawing(f,yaw),'02    /    '+label,scale),(j*w,2*f*h))
            img.paste(cell(drawing(f,yaw),'03    /    '+label,scale),(j*w,(2*f+1)*h))
    return img


def movie():
    """96 exposures with a shared profile frame. Reverse the drawings exactly."""
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s','1920x1080',
         '-framerate','24','-i','pipe:0','-an','-c:v','libx264','-preset','fast',
         '-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',str(OUT/'turn3.mp4')]
    frames=[]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
        for i in range(49):
            yaw=45*(1-np.cos(np.pi*i/48))
            frame=Image.new('L',(1920,1080),WHITE)
            for f in (0,1):
                frame.paste(cell(drawing(f,float(yaw)),'',2),(30+960*f,20))
            frames.append(frame.tobytes())
            enc.stdin.write(frames[-1])
        for i in range(47,0,-1):
            enc.stdin.write(frames[i])
    if enc.returncode:
        raise RuntimeError('Video encoding failed')


if __name__=='__main__':
    sheet(KEYS,2.4,first.LABELS).save(OUT/'heads3.png')
    write_svg(2.4)
    turn_sheet().save(OUT/'turn3.png')
    pitch_sheet(1.8).save(OUT/'pitch3.png')
    stages().save(OUT/'passes3.png')
    comparison().save(OUT/'before-after3.png')
    movie()

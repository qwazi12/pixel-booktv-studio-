"""First Print. All coordinates are native pixels. Draw back to front."""
import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from pbs.acting import blink, drawing_time, exposure, track
from pbs.grip import BLOCK, far, near, finger_curls, joints
from pbs.face import eye, mouth, pick, tracks


def block(plan, s):
    return dict(height=.9, distance=2, yaw=0, points=[[0,.9,0]])


class Brush:
    def __init__(self, image, x=0, y=0):
        self.image = image
        self.tilt = 0
        self.draw = ImageDraw.Draw(image)
        self.x, self.y = round(x), round(y)

    def move(self, x, y):
        child=Brush(self.image,self.x+x-self.tilt*y,self.y+y+self.tilt*x)
        child.tilt=self.tilt
        return child

    def pts(self, xy):
        return [(self.x+round(x-self.tilt*y), self.y+round(y+self.tilt*x)) for x,y in zip(xy[::2], xy[1::2])]

    def bounds(self,x,y,u,v):
        # Move the shape centre with the face and preserve the pixel radii.
        dx=round(-self.tilt*(y+v)/2)
        dy=round(self.tilt*(x+u)/2)
        return [(self.x+round(a)+dx,self.y+round(b)+dy) for a,b in [(x,y),(u,v)]]

    def box(self, c, *xy):
        self.draw.rectangle(self.bounds(*xy), c)

    def oval(self, c, *xy):
        self.draw.ellipse(self.bounds(*xy), c)

    def poly(self, c, *xy):
        self.draw.polygon(self.pts(xy), c)

    def line(self, c, *xy, w=1):
        self.draw.line(self.pts(xy), c, width=w, joint='curve')


def studio(b, n):
    b.box(12,0,0,479,269)
    for x in range(0,240,60):
        b.box(13,x,0,x+56,220)
        for y in range(-12,215,34):
            b.box(18,x+2,y,x+53,y+31)
            b.box(20,x+4,y+2,x+52,y+27)
            b.line(14,x+4,y+26,x+4,y+2,x+52,y+2)
            b.box(12,x+18,y+8,x+38,y+19)
            b.box(15,x+20,y+9,x+36,y+15)
            b.line(13,x+23,y+12,x+30,y+12)
            b.box(21,x+24,y+18,x+32,y+21)
    b.box(82,240,0,479,190)
    b.box(5,263,0,479,161)
    for x in range(265,480,45):
        b.box(4,x,92+x%19,x+39,160)
        b.poly(3,x-4,94+x%19,x+16,69+x%19,x+43,94+x%19)
        for i in range(4):
            b.box(5,x+5+i*9,110,x+8+i*9,123)
    r=random.Random(72)
    for _ in range(95):
        x=r.randrange(268,480)
        y=(r.randrange(184)+n*r.choice([2,3,5]))%184-16
        b.line(45,x,y,x-2,y+7)
    for x in [255,360,455]:
        b.box(39,x,0,x+10,169)
        b.box(42,x+9,0,x+12,169)
    b.box(40,251,45,479,51)
    b.box(40,245,161,479,200)
    b.box(43,245,161,479,164)
    for x in [43,117,397]:
        for i in range(9):
            u=x+r.randrange(-35,35)
            y=r.randrange(65,126)
            b.line(18,u,y,x+i-4,184,w=4)
            b.line(23,u+1,y,u+round((x-u)*.25),y+round((184-y)*.25))
            b.oval(24,u-4,y-10,u+4,y+4)
            b.line(14,u-1,y-8,u-1,y)
        b.oval(39,x-21,145,x+20,211)
        b.box(81,x-18,150,x+19,205)
        b.box(83,x+7,151,x+16,202)
        b.box(113,x-21,146,x+20,150)
        b.line(84,x-15,182,x-6,174,x+2,182,x+12,174,w=2)
    b.box(48,0,205,479,269)
    for y in range(208,270,4):
        x=r.randrange(0,350)
        b.line(13,x,y,x+r.randrange(15,140),y)
    for x,y in [(0,213),(338,227),(365,212)]:
        for i in range(4):
            b.box(12,x-i,y-i*5,x+118,y-i*5+5)
            b.box(16,x-i,y-i*5,x+117,y-i*5+3)
            b.line(69,x-i,y-i*5,x+117,y-i*5)


class Bent:
    """Draws through a Brush, sliding points right of the sternum down and out by k."""
    def __init__(self, b, k):
        self.b, self.k = b, k

    def pts(self, xy):
        out=[]
        for x,y in zip(xy[::2],xy[1::2]):
            w=min(1,max(0,(x-40)/80))*self.k
            out+=[x+round(4*w),y+round(9*w)]
        return out

    def poly(self, c, *xy):
        self.b.poly(c,*self.pts(xy))

    def line(self, c, *xy, w=1):
        self.b.line(c,*self.pts(xy),w=w)

    def oval(self, c, x, y, u, v):
        (x,y,u,v)=self.pts((x,y,u,v)) if x>40 else (x,y,u,v)
        self.b.oval(c,x,y,u,v)

    def box(self, c, *xy):
        self.b.box(c,*xy)


def quarter_head(h):
    """Right-facing return, with a broad near cheek and narrow far temple."""
    h.oval(24,-85,-101,60,40)
    h.poly(46,-58,-35,32,-61,60,-37,66,-17,63,7,65,21,53,44,37,65,21,68,-27,49,-57,18)
    h.poly(56,-54,-34,31,-59,57,-36,63,-17,60,7,62,20,51,42,35,62,22,65,-24,46,-54,17)
    h.poly(57,-37,-35,48,-40,61,-15,59,9,61,19,48,41,34,60,20,60,-19,34,-33,13)
    h.poly(59,52,-34,63,-17,60,7,62,20,49,42,35,58,44,34,46,13)
    h.line(60,59,-25,63,-16,61,7,63,19,54,36,w=2)
    h.poly(48,-56,8,-24,-23,-10,-17,14,-26,26,-21,43,-33,60,-27,44,-58,-56,-51)
    # Keep the stud from the opening portrait.
    h.oval(46,-70,-12,-42,23)
    h.oval(57,-68,-10,-44,20)
    h.poly(49,-64,6,-64,-3,-59,-6,-50,-2,-48,8,-56,13,-54,4,-59,1)
    h.line(59,-66,4,-65,-4,-59,-8,-53,-7,w=2)
    h.oval(21,-61,13,-52,22)
    h.oval(23,-60,13,-53,20)
    h.line(69,-56,14,-54,16,w=2)
    for x,y,r in [(-70,-33,21),(-64,-62,30),(-38,-81,31),(-4,-84,33),
                  (28,-75,32),(49,-54,23),(-33,-47,23),(-5,-53,25),(23,-53,23)]:
        h.oval(24,x-r,y-r,x+r,y+r)
        h.oval(31,x-r+3,y-r+3,x+r-5,y+r-10)
        h.line(129,x-r+6,y-6,x-r+11,y-r+11,x-3,y-r+5,w=2)
        if x>20:
            h.line(23,x+6,y-r+1,x+r-5,y-r//2,x+r,y-6,w=2)
    h.poly(24,-54,-35,-32,-41,-35,-10,-44,2,-43,-13,-52,-6)
    h.line(31,-47,-30,-41,-26,-42,-14,w=3)


class FarEye:
    """Compress eye drawing coordinates horizontally around the far socket."""
    def __init__(self,brush):
        self.brush=brush

    def narrow(self,points):
        return [round(c*.67) if i%2==0 else c for i,c in enumerate(points)]

    def oval(self,c,*xy):
        self.brush.oval(c,*self.narrow(xy))

    def box(self,c,*xy):
        self.brush.box(c,*self.narrow(xy))

    def line(self,c,*xy,w=1):
        self.brush.line(c,*self.narrow(xy),w=w)


def quarter_features(h,p,shape,ink,asym):
    # Draw the distant socket first. Clamp its gaze to the shortened lid.
    for x,y,w,side in [(49,1,9,-1),(-3,3,17,1)]:
        e=h.move(x,y)
        far_eye=side<0
        q=dict(p)
        if far_eye:
            q['look']=round(p['look']*.85)
            q['open']*=.81
            q['raise']+=asym
        q['look_y']=min(q['look_y'],1)
        e.oval(58,-w+2,13,w-1,17)
        eye(FarEye(e) if far_eye else e,14 if far_eye else w,q,side,ink)
        for dx in (-6,0,5):
            e.box(49,dx,19+dx%3,dx+1,19+dx%3)
    # Bridge projects over the far cheek, turning into a short cast shadow.
    h.poly(56,27,-5,33,2,43,19,38,25,24,26,19,22,26,19)
    h.poly(59,31,1,42,18,32,21)
    h.line(60,34,8,40,17,37,18,w=2)
    h.line(48,23,23,30,25,37,24,41,21,w=2)
    h.line(49,24,22,27,22,w=2)
    # Shorten the far corner without changing the acting clock.
    if shape in ('press','flat'):
        y=42 if shape=='press' else 40
        h.line(46,16,y+2,24,y,34,y,41,y+1,w=2)
    elif shape=='o':
        h.oval(46,26,35,35,46)
        h.oval(48,28,37,33,44)
    elif shape=='part':
        h.poly(46,19,40,39,39,35,43,27,44)
    else:
        h.line(46,10,35,20,41,32,42,43,35,w=3)
        if shape=='grin':
            h.poly(46,10,34,41,34,35,44,27,47,19,44)
            h.poly(69,14,36,38,35,35,38,18,39)
            h.poly(58,22,44,27,42,33,43,28,45)
        h.line(56,7,36,9,33,12,33)
    h.line(60,25,49 if shape=='grin' else 46,32,48 if shape=='grin' else 45)


# Head turn: the return opens on the three-quarter drawing and turns to the frontal drawing under the blink
# at +170. The in-betweens blend matched outlines, so the head never pops between the two key drawings.
TURN=((162,0),(172,1))
FRONT_HEAD=dict(
    skin=(-83,-97,66,39),
    shapes=[(46,(-56,-50,48,-62,64,-13,59,30,43,56,18,70,-6,67,-45,43,-58,6)),
            (56,(-54,-48,47,-60,61,-14,58,29,40,54,17,67,-5,64,-42,42,-55,6)),
            (57,(-41,-32,50,-53,61,-10,55,30,36,53,16,62,-7,55,-32,32)),
            (59,(47,-38,60,-14,56,25,42,46,49,22)),
            (48,(-57,-9,-39,-23,-16,-19,7,-30,26,-25,44,-39,58,-32,48,-62,-54,-61))],
    hair=[(-67,-36,23),(-63,-66,29),(-36,-80,32),(-6,-82,30),(26,-78,34),(49,-57,25),(-36,-48,24),(-10,-54,24),(17,-55,22)],
    ear=(-74,-13,-46,21), eyes=((-19,2,16,1.),(36,2,12,1.)))
QUARTER_HEAD=dict(
    skin=(-85,-101,60,40),
    shapes=[(46,(-58,-35,32,-61,60,-37,66,-17,63,7,65,21,53,44,37,65,21,68,-27,49,-57,18)),
            (56,(-54,-34,31,-59,57,-36,63,-17,60,7,62,20,51,42,35,62,22,65,-24,46,-54,17)),
            (57,(-37,-35,48,-40,61,-15,59,9,61,19,48,41,34,60,20,60,-19,34,-33,13)),
            (59,(52,-34,63,-17,60,7,62,20,49,42,35,58,44,34,46,13)),
            (48,(-56,8,-24,-23,-10,-17,14,-26,26,-21,43,-33,60,-27,44,-58,-56,-51))],
    hair=[(-70,-33,21),(-64,-62,30),(-38,-81,31),(-4,-84,33),(28,-75,32),(49,-54,23),(-33,-47,23),(-5,-53,25),(23,-53,23)],
    ear=(-70,-12,-42,23), eyes=((-3,3,17,1.),(49,1,9,.67)))


def outline(xy, n=24):
    """Resample a closed outline to n points by arc length, clockwise from its topmost point."""
    pts=np.array(list(zip(xy[::2],xy[1::2])),float)
    area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(pts,np.roll(pts,-1,0)))
    if area<0:
        pts=pts[::-1]
    pts=np.roll(pts,-int(np.argmin(pts[:,1])),0)
    ring=np.vstack([pts,pts[:1]])
    seg=np.hypot(*np.diff(ring,axis=0).T)
    at=np.concatenate([[0],np.cumsum(seg)])
    out=[]
    for d in np.linspace(0,at[-1],n,endpoint=False):
        i=min(np.searchsorted(at,d,side='right')-1,len(seg)-1)
        out.append(ring[i]+(ring[i+1]-ring[i])*(d-at[i])/seg[i])
    return np.array(out)


def mix(a, b, v):
    return [round(x+(y-x)*v) for x,y in zip(a,b)]


def turning_head(h, v):
    """In-between head, v=0 three-quarter, v=1 frontal."""
    q,f=QUARTER_HEAD,FRONT_HEAD
    h.oval(24,*mix(q['skin'],f['skin'],v))
    for (c,a),(_,b) in zip(q['shapes'],f['shapes']):
        h.poly(c,*[round(z) for z in (outline(a)*(1-v)+outline(b)*v).ravel()])
    ex=mix(q['ear'],f['ear'],v)
    h.oval(46,*ex)
    h.oval(57,ex[0]+2,ex[1]+2,ex[2]-2,ex[3]-5)
    h.oval(49,ex[0]+7,ex[1]+7,ex[2]-6,ex[3]-11)
    h.line(59,ex[0]+5,ex[1]+12,ex[0]+9,ex[1]+5,ex[0]+15,ex[1]+5,w=2)
    h.oval(23,ex[0]+6,ex[3]-8,ex[0]+13,ex[3])
    for (x,y,r),(u,w,k) in zip(q['hair'],f['hair']):
        x,y,r=mix((x,y,r),(u,w,k),v)
        h.oval(24,x-r,y-r,x+r,y+r)
        h.oval(31,x-r+3,y-r+3,x+r-5,y+r-10)
        h.line(129,x-r+6,y-6,x-r+11,y-r+11,x-3,y-r+5,w=2)
        if x>20:
            h.line(23,x+6,y-r+1,x+r-5,y-r//2,x+r,y-6,w=2)


class Narrow(FarEye):
    def __init__(self, brush, k):
        super().__init__(brush)
        self.k=k

    def narrow(self, points):
        return [round(c*self.k) if i%2==0 else c for i,c in enumerate(points)]


def turning_features(h, p, shape, ink, asym, v):
    q,f=QUARTER_HEAD['eyes'],FRONT_HEAD['eyes']
    for (x,y,w,k),(u,z,m,j),inner,extra in zip(q,f,(1,-1),(0,asym)):
        e=h.move(*mix((x,y),(u,z),v))
        w=round(w+(m-w)*v)
        k=k+(j-k)*v
        e.oval(58,-w,14,w,19)
        eye(Narrow(e,k) if k<.99 else e,w,dict(p,**{'raise':p['raise']+extra}),inner,ink)
    # Nose and mouth slide from the near cheek line to the centre line.
    m=h.move(round(12*(1-v)),0)
    m.poly(56,13,3,23,23,10,26)
    m.line(48,11,25,18,26,23,23,w=2)
    mouth(m,shape,dict(line=24,lip=60,inside=46,teeth=69,tongue=59,crease=59))


def reach_eye(e, inner, t):
    """Small socket drawn directly on the wide grid. Clip the iris at the lower lid."""
    x,y=map(round,(e.x,e.y))
    w=5 if inner==1 else 4
    # The block sits below and left. One fast saccade, then fixation as the head catches up.
    dx,dy=pick(t,(-140,(1,0)),(-138,(-2,2)),(-126,(-1,2)))
    lid=round(track(t,(-140,0),(-136,1),(-130,2),(-122,2),(-116,1)))
    brow=round(track(t,(-140,1),(-132,-1),(-118,0)))
    b=Brush(e.image,x,y)
    b.line(48,-inner*w,-5, -inner,-6, inner*w,-5-brow)
    for row in range(-2+lid,3):
        half=w-int(abs(row)==2)-int(row==-2)
        b.line(69,-half,row,half,row)
        if abs(row-dy)<=2:
            width=1 if abs(row-dy)==2 else 2
            b.line(24,max(-half,dx-width),row,min(half,dx+width),row)
    b.box(49,dx-1,dy,dx+1,2)
    b.box(45,dx,dy-1,dx,dy-1)
    b.line(24,-w-1,-1+lid,-w+2,-3+lid,w-2,-3+lid,w+1,-1+lid)
    b.line(48,-w+2,3,w-2,3)


def portrait(b, t, quarter=True, foreground=True):
    # The gaze settles before the chin. The shoulders lag the smile.
    relief=track(t,(91,0),(110,0),(132,1))
    lean=track(t,(-174,0),(-154,-2),(-115,12),(87,12),(132,-4),(156,0))
    breath=round(2*math.sin(t*.084)+relief*7)
    a=b.move(232,94+breath)
    # Her far shoulder (screen right) rolls down and forward as the reach starts, so the
    # insert's arrival reads as the same move. It settles back after the return cut.
    a=Bent(a,track(t,(-152,0),(-124,1),(-111,1),(87,.7),(106,0)))
    a.poly(24,-136,154,-115,94,-85,74,-35,61,28,60,93,75,122,96,142,171,-142,171)
    a.poly(107,-134,159,-111,96,-77,76,-39,67,36,67,95,80,118,100,139,168,-134,168)
    a.poly(82,33,67,94,79,115,99,128,142,91,114,84,138,26,117)
    a.poly(84,63,73,99,80,119,101,132,150,115,113,88,90)
    a.poly(48,-39,41,28,46,34,75,15,94,-9,98,-32,83)
    a.poly(57,-27,63,24,58,27,77,11,91,-7,92)
    for side in [-1,1]:
        x=side*72
        a.poly(38,x-9,77,x+8,76,x+8,146,x-11,146)
        a.line(41,x-6,79,x-7,134)
        a.oval(21,x-5,114,x+5,124)
        a.oval(23,x-3,114,x+3,120)
    a.box(38,-86,126,86,182)
    a.line(41,-81,130,81,130)
    a.line(41,-46,177,-46,150,38,150,38,176)
    h=a.b.move(lean*.45,lean+math.sin(t*.06)*2)
    h.tilt=track(t,(122,0),(148,.075),(171,.054))
    reaching=not foreground and -140<=t<-110
    if reaching:
        # Pivot about the neck. The chin follows the eyes, then eases back without losing the target.
        dip=track(t,(-136,0),(-124,1),(-120,1),(-116,.36))
        h=a.b.move(2-9*dip,9+9*dip-breath)
        h.tilt=-.105*dip
    turn=track(t,*TURN) if quarter and t>0 else 1
    if 0<turn<1:
        turning_head(h,turn)
    elif turn==0:
        quarter_head(h)
    else:
        h.oval(24,-83,-97,66,39)
        h.oval(48,-74,-13,-46,21)
        h.oval(57,-71,-10,-51,16)
        h.oval(49,-66,-5,-56,10)
        h.oval(23,-68,14,-61,22)
        h.poly(46,-56,-50,48,-62,64,-13,59,30,43,56,18,70,-6,67,-45,43,-58,6)
        h.poly(56,-54,-48,47,-60,61,-14,58,29,40,54,17,67,-5,64,-42,42,-55,6)
        h.poly(57,-41,-32,50,-53,61,-10,55,30,36,53,16,62,-7,55,-32,32)
        h.poly(59,47,-38,60,-14,56,25,42,46,49,22)
        h.line(60,57,-19,61,-10,57,25,48,37,w=2)
        h.poly(48,-57,-9,-39,-23,-16,-19,7,-30,26,-25,44,-39,58,-32,48,-62,-54,-61)
        for i,(x,y,r) in enumerate([(-67,-36,23),(-63,-66,29),(-36,-80,32),(-6,-82,30),(26,-78,34),(49,-57,25),(-36,-48,24),(-10,-54,24),(17,-55,22)]):
            h.oval(24,x-r,y-r,x+r,y+r)
            h.oval(31,x-r+3,y-r+3,x+r-5,y+r-10)
            h.line(32 if i in (4,5) else 129,x-r+7,y-7,x-7,y-r+6,x+4,y-r+5,w=2)
            if x>20:
                h.line(23,x+7,y-r+1,x+r-4,y-r//2,x+r,y-4,w=2)
    # Acting keys in contact-relative frames. Shot 1 (t<0): nerves, then a held, focused stare into the cut.
    # Shot 2 (t>0): the focused face holds two drawings after the cut, the eyes widen before the lips change,
    # a small parted-lip exhale closes into the blink, then a smile that reaches the eyes.
    close=blink(t,-161,108,170)
    look=track(t,(-175,-5),(-171,5),(-141,5),(-137,1),(94,1),(99,-4),(143,-4),(150,3))
    p=tracks(t,{
        'open':  ((-195,1),(-150,1),(-138,.85),(91,.85),(95,1.15),(106,1.15),(112,.55),(124,.6),(134,.85)),
        'squint':((-195,0),(118,0),(132,.55)),
        'raise': ((-195,0),(-170,2),(-150,1),(-138,-1),(91,-1),(95,4),(106,4),(114,1),(132,2)),
        'worry': ((-195,1),(-172,4),(-146,4),(-136,-2),(91,-2),(95,1),(112,1),(132,0)),
        # Eyes drop to the block before the cut so the insert answers the look; they lift on the return.
        'look_y':((-150,0),(-128,3),(91,3),(95,0)),
    })
    p['look']=look
    p['open']*=1-close
    asym=track(t,(132,0),(146,2))
    ink=dict(line=24,white=69,iris=24,pupil=49,shine=45,brow=48,skin=57,crease=59)
    shape=pick(t,(-400,'flat'),(-168,'press'),(97,'o'),(106,'part'),(110,'flat'),(124,'smile'),(142,'grin'))
    if 0<turn<1:
        turning_features(h,p,shape,ink,asym,turn)
        return
    if turn==0:
        quarter_features(h,p,shape,ink,asym)
        return
    if reaching:
        # Pitch the features down inside the skull, keeping the hairline attached.
        h=h.move(-3*dip,5*dip)
    for x,w,inner,extra in [(-19,16,1,0),(36,12,-1,asym)]:
        e=h.move(x,2)
        e.oval(58,-w,14,w,19)
        if reaching:
            reach_eye(e,inner,t)
        else:
            eye(e,w,dict(p,**{'raise':p['raise']+extra}),inner,ink)
        for dx in (-7,-1,5):
            e.box(49,dx,20+dx%3,dx+1,20+dx%3)
    h.poly(56,13,3,23,23,10,26)
    h.line(48,11,25,18,26,23,23,w=2)
    h.line(60,18,14,21,20,w=2)
    mouth(h,shape,dict(line=24,lip=60,inside=46,teeth=69,tongue=59,crease=59))
    if foreground and t < -85:
        b.box(24,0,252,479,269)
        b.box(20,0,252,479,257)
        b.oval(18,285,228,348,278)
        b.oval(21,289,228,344,259)
        b.oval(23,296,231,328,239)


def pose(t):
    # Block bottom is the constraint. The palm continues down as the rubber yields.
    x=track(t,(-96,128),(-79,128),(-43,293),(-31,282),(-16,282),(46,282),(85,444))
    y=track(t,(-87,188),(-80,190),(-58,133),(-39,145),(-25,149),(-13,140),
            (0,211),(34,211),(40,207),(54,143),(85,113))
    grip=track(t,(-111,0),(-96,.25),(-86,1),(84,1))
    force=track(t,(0,0),(5,7),(12,5),(29,5),(38,0))
    return round(x),round(y),grip,round(force)


def insert(b,t):
    b.box(20,0,0,479,269)
    r=random.Random(19)
    for y in range(0,270,3):
        x=r.randrange(-120,460)
        b.line(r.choice([13,14,21]),x,y,x+r.randrange(12,144),y)
    for y in (49,129,238):
        b.line(12,0,y,479,y)
        b.line(14,0,y+1,479,y+1)
    b.poly(48,139,155,410,155,469,251,104,251)
    b.poly(16,143,151,412,151,471,246,109,246)
    b.poly(69,143,151,411,151,470,240,109,240)
    b.line(45,111,239,146,152,410,152,w=2)
    b.line(15,157,162,154,170,165,170)
    b.line(15,401,215,404,221,394,221)
    b.oval(24,-15,144,195,209)
    b.oval(13,-14,139,195,199)
    b.oval(26,-7,144,188,195)
    b.oval(27,4,147,178,189)
    x,y,g,f=pose(t)
    impressions(b,INSERT,t)
    a=b.move(x,y)
    r.seed(42)
    rim=a.move(0,-50)
    far(rim,BLOCK,g,f)
    a.box(24,-76,-50,76,0)
    a.box(26,-74,-8,74,-2)
    a.box(21,-74,-48,74,-10)
    a.box(22,-73,-48,73,-45)
    for i in range(11):
        u=r.randrange(-74,40)
        a.line(20,u,-25+i%5*3,u+r.randrange(8,34),-25+i%5*3)
    a.box(12,-32,-54,32,-46)
    a.box(20,-29,-56,29,-48)
    a.box(22,15,-52,24,-48)
    a.oval(18,-47,-114,47,-45)
    a.oval(20,-43,-112,44,-51)
    a.oval(22,-26,-108,39,-74)
    taps=track(t,(-28,0),(-26,11),(-22,0),(-20,11),(-16,0))
    near(rim,BLOCK,finger_curls(t),f,taps,palm=g)


class Scaled(Brush):
    """A Brush that draws native-pixel artwork at scale s (and vertical squash q), so one drawing serves a
    wider camera. q < 1 foreshortens a drawing made from a steeper camera."""
    def __init__(self, image, x=0, y=0, s=1., q=1.):
        super().__init__(image)
        self.x, self.y, self.s, self.q = x, y, s, q

    def move(self, x, y):
        child=Scaled(self.image,self.x+self.s*(x-self.tilt*y),self.y+self.s*self.q*(y+self.tilt*x),self.s,self.q)
        child.tilt=self.tilt
        return child

    def pts(self, xy):
        return [(round(self.x+self.s*(x-self.tilt*y)),round(self.y+self.s*self.q*(y+self.tilt*x)))
                for x,y in zip(xy[::2],xy[1::2])]

    def bounds(self,x,y,u,v):
        dx,dy=-self.tilt*(y+v)/2,self.tilt*(x+u)/2
        return [(round(self.x+self.s*(a+dx)),round(self.y+self.s*self.q*(b+dy))) for a,b in [(x,y),(u,v)]]

    def line(self, c, *xy, w=1):
        self.draw.line(self.pts(xy), c, width=max(1,round(w*self.s)), joint='curve')


class Camera:
    """Pinhole camera over the table. World metres: x right, y up from the table top, z toward camera."""
    def __init__(self, pos, target, f, cx=240, cy=135):
        self.pos=np.array(pos,float)
        self.fwd=np.array(target,float)-self.pos
        self.fwd/=np.linalg.norm(self.fwd)
        self.right=np.cross(self.fwd,[0,1,0])
        self.right/=np.linalg.norm(self.right)
        self.up=np.cross(self.right,self.fwd)
        self.f,self.cx,self.cy=f,cx,cy

    def project(self, p):
        d=np.asarray(p,float)-self.pos
        z=d@self.fwd
        return self.cx+self.f*(d@self.right)/z, self.cy-self.f*(d@self.up)/z

    def table(self, x, y, h=0.):
        """The world point at height h seen at pixel (x, y)."""
        d=self.fwd+(x-self.cx)/self.f*self.right-(y-self.cy)/self.f*self.up
        return self.pos+(h-self.pos[1])/d[1]*d


# One table, three cameras. The insert pose is authored in INSERT pixels; every other view of the block, the
# wrist and the elbow comes from the same world points, so a cut cannot move the prop or bend the arm.
INSERT=Camera((0.02,0.55,0.40),(0.0,0,-0.08),892)
WIDE=Camera((0.0,0.50,2.20),(0.0,0.25,-0.30),800)
SHOULDER_DOME=0.45    # depth of the sleeve's rounded top, as a share of its half-width
CAP_DROP=np.array([-0.01,-0.035,0.0])   # the sleeve leaves the torso below the shoulder line, clear of her jaw
SHOULDER=np.array([0.12,0.38,-0.34])    # her screen-right shoulder joint, on the drawn torso
HEAD=np.array([0.0,0.50,-0.42])
BLOCK_SIZE=(0.12,0.08,0.045)            # width, depth, height
UPPER,FOREARM=0.29,0.26
WRIST_PX=(95,-69)                        # wrist end of the drawn hand, relative to the rim, insert pixels
INSERT_FOREARM=(138,-92)                 # axis of the insert's drawn sleeve
HAND_SQUASH=0.72


POLE_REACH=(0.2,-0.3,0.0)
POLE_REST=(0.25,0.0,-0.4)    # back and a little out: square to the hanging arm, so the bend never flips


def elbow(shoulder, wrist, pole=POLE_REACH):
    """Two-bone solve; the elbow drops low and back beside her."""
    d=wrist-shoulder
    n=d/np.linalg.norm(d)
    L=min(np.linalg.norm(d),UPPER+FOREARM-1e-6)
    a=(UPPER**2-FOREARM**2+L*L)/(2*L)
    h=math.sqrt(max(UPPER**2-a*a,0))
    p=np.array(pole)-(np.array(pole)@n)*n
    return shoulder+n*a+p/np.linalg.norm(p)*h


def wrist_rise(t):
    """Height the drawn hand lift adds to the wrist, in metres.

    The insert draws the sleeve end lifted by 54*(1-grip) pixels and lowered by 0.3*load. Raise the
    rig's wrist until the insert camera sees it exactly there, so every camera solves the elbow from the
    wrist that is actually drawn.
    """
    x,y,g,f=pose(t)
    w0=INSERT.table(x+WRIST_PX[0],y-50+WRIST_PX[1],BLOCK_SIZE[2]+0.03)
    want=INSERT.project(w0)[1]+round(f*.3)-54*(1-g)
    lo,hi=-0.1,0.3
    for _ in range(40):
        mid=(lo+hi)/2
        if INSERT.project(w0+[0,mid,0])[1]>want:
            lo=mid
        else:
            hi=mid
    return (lo+hi)/2


PAD_REST=(128,190)        # insert pixels of the block resting on the ink pad
PRINT_REST=(282,211)      # and on the paper


def relief():
    """Register the master drawing on the paper once, including dry skips in the ink."""
    def paper(*xy):
        return [INSERT.table(x,y,.002) for x,y in zip(xy[::2],xy[1::2])]
    marks=[
        (27,paper(211,182,266,189,315,164,297,188,347,179,304,201,277,205,227,208,254,200)),
        (28,paper(217,184,268,190,302,174,276,196)),
        (69,paper(264,199,297,189,296,190)),
        (69,paper(301,191,304,191,304,192,301,192))]
    mask=Image.new('L',(480,270))
    for col,points in marks:
        ImageDraw.Draw(mask).polygon(projected(INSERT,points),col)
    rng=random.Random(32)
    for _ in range(42):
        x,y=rng.randrange(234,325),rng.randrange(179,210)
        if mask.getpixel((x,y)) in (27,28):
            marks.append((16,paper(x,y,x+1,y,x,y+.4)))
    return marks


def projected(cam,points):
    return [tuple(map(round,cam.project(p))) for p in points]


PRINT=relief()
PAD=INSERT.table(90,176)
# Reflected window on the freshly exposed ink. Leave breaks in the rim.
WET=[(col,[PAD+[.064*math.cos(a),.006,.029*math.sin(a)]
           for a in np.linspace(start,end,20)])
     for col,start,end in [(26,.1,2.9),(28,3.4,4.7),(29,4.85,5.3),(28,5.5,6.1)]]


def impressions(b,cam,t):
    """Project permanent marks and a moving, palette-indexed contact shadow before the block."""
    base=block_world(t)
    if t>=-79:
        for col,arc in WET:
            b.draw.line(projected(cam,arc),col,width=2 if cam is INSERT else 1)
    if t>=0:
        for col,points in PRINT:
            b.draw.polygon(projected(cam,points),col)
    # A lifted block casts a broader, paler footprint away from the window.
    # Remap only the receiving surfaces so the printed bird stays legible.
    w,d,_=BLOCK_SIZE
    height=base[1]
    centre=base+[-.36*height,-height,.10*height-d/2]
    points=[centre+[x*w/2,.002,z*d/2] for x,z in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    mask=Image.new('L',b.image.size)
    ImageDraw.Draw(mask).polygon(projected(cam,points),255)
    size=math.dist(cam.project(points[0]),cam.project(points[1]))
    blur=size*(.008+.22*height/w)
    # Quantize the falloff on a fixed screen grid to avoid crawling random noise.
    opacity=np.asarray(mask.filter(ImageFilter.GaussianBlur(blur)),float)/(255*(1+18*height))
    threshold=np.array([[.125,.625],[.875,.375]])
    levels=(opacity*2.8+np.tile(threshold,((mask.height+1)//2,(mask.width+1)//2))
            [:mask.height,:mask.width]).astype(int)
    pixels=np.array(b.image)
    paper=(pixels==69)&(levels>0)
    pixels[paper]=18-levels[paper]
    pixels[(pixels==20)&(levels>=2)]=13
    b.image.paste(Image.fromarray(pixels))


def block_world(t):
    """Front-bottom centre of the block in world metres.

    At rest it sits on the table under its insert pixel. While it travels, the insert shows it rising, so
    hold its depth on a line between the two rests and solve height and sideways position from the pixel.
    """
    x,y,*_=pose(t)
    if t<=-79 or 0<=t<=34:
        return INSERT.table(x,y)
    a,z=INSERT.table(*PAD_REST),INSERT.table(*PRINT_REST)
    k=min(max((x-PAD_REST[0])/(PRINT_REST[0]-PAD_REST[0]),0),1) if t<0 else 1
    depth=a[2]+(z[2]-a[2])*k
    d=INSERT.fwd+(x-INSERT.cx)/INSERT.f*INSERT.right-(y-INSERT.cy)/INSERT.f*INSERT.up
    point=INSERT.pos+(depth-INSERT.pos[2])/d[2]*d
    point[1]=max(point[1],0.)
    return point


def arm_world(t):
    """Block front-bottom centre, rim, wrist and elbow in world metres for one drawing."""
    x,y,g,f=pose(t)
    flat=INSERT.table(x,y)
    base=block_world(t)
    rim=base+[0,BLOCK_SIZE[2],0]
    # The hand rides with the block: keep the wrist's offset from it as seen at table height.
    wrist=base+INSERT.table(x+WRIST_PX[0],y-50+WRIST_PX[1],BLOCK_SIZE[2]+0.03)-flat+[0,wrist_rise(t),0]
    # Before the grip she brings the hand in from beside the ink pad, close to her body.
    reach=track(t,(-136,0),(-112,1))
    rest=np.array([0.15,0.0,-0.26])      # hand low on the table edge, close to her
    shift=(1-reach)*(rest-wrist)
    # The elbow hangs at rest and swings out late, trailing the wrist by about eight frames.
    swing=track(t,(-128,0),(-104,1))
    pole=np.array(POLE_REST)*(1-swing)+np.array(POLE_REACH)*swing
    return base,rim+shift,wrist+shift,elbow(SHOULDER,wrist+shift,pole),g,f


def limb(b, joints, camera=None):
    """Sleeve through world joints (point, width in metres), tapered, with rounded joints and a lit edge."""
    camera=camera or WIDE
    pts=[np.array(camera.project(p)) for p,_ in joints]
    rad=[camera.f*w/2/np.linalg.norm(p-camera.pos) for p,w in joints]
    for grow,c in ((1.5,39),(0,82)):
        for (a,ra),(z,rz) in zip(zip(pts,rad),zip(pts[1:],rad[1:])):
            d=(z-a)/np.linalg.norm(z-a)
            n=np.array([-d[1],d[0]])
            quad=[a+n*(ra+grow),z+n*(rz+grow),z-n*(rz+grow),a-n*(ra+grow)]
            b.draw.polygon([tuple(map(round,q)) for q in quad],c)
        for (x,y),r in zip(pts[1:-1],rad[1:-1]):    # round the elbow
            r+=grow
            b.draw.ellipse([round(x-r),round(y-r),round(x+r),round(y+r)],c)
        # The shoulder end is a shallow dome along the arm, so the sleeve meets the torso
        # in a curve instead of a flat cut across the strap, without rising to her jaw.
        a,r=pts[0],rad[0]+grow
        d=(pts[1]-a)/np.linalg.norm(pts[1]-a)
        n=np.array([-d[1],d[0]])
        dome=[a-d*SHOULDER_DOME*r*math.sin(u)+n*r*math.cos(u) for u in np.linspace(0,math.pi,24)]
        b.draw.polygon([tuple(map(round,q)) for q in dome],c)
    # Light from the window side, along the upper edge of each segment.
    for (a,ra),(z,rz) in zip(zip(pts,rad),zip(pts[1:],rad[1:])):
        d=(z-a)/np.linalg.norm(z-a)
        n=np.array([-d[1],d[0]])
        if n[1]>0:
            n=-n
        p,q=a+n*(ra-2.5),z+n*(rz-2.5)
        b.line(84,round(p[0]),round(p[1]),round(q[0]),round(q[1]),w=2)


def wide(b, t, n):
    """Medium-wide of hand and face together, from the WIDE camera."""
    base,rim,wrist,el,g,f=arm_world(t)
    hx,hy=WIDE.project(HEAD)
    s=(WIDE.project(HEAD+[0.08,0,0])[0]-WIDE.project(HEAD-[0.08,0,0])[0])/150
    b.box(13,0,0,479,269)
    # Studio at the portrait's scale, tiled so drawers stay left of her and the window right.
    d=240*s
    ox,oy=hx-222*s,hy-64*s
    for row in (-1,0):
        for j in (3,2,1,0):
            studio(Scaled(b.image,ox+(j-1)*d,oy+row*160*s,s),n)
        for k in (3,2,1):
            studio(Scaled(b.image,ox-k*d,oy+row*160*s,s),n)
    # Back cabinets below the counter, behind her.
    low=round(oy+203*s)
    b.box(12,0,low,479,269)
    for x in range(-4,480,34):
        b.box(18,x+2,low+3,x+31,269)
        b.box(20,x+4,low+5,x+29,269)
        b.line(14,x+4,low+5,x+29,low+5)
        b.box(21,x+14,low+12,x+19,low+14)
    # The portrait stops at its frame edge; continue her torso down to the table.
    body=Scaled(b.image,ox,oy,s)
    body.poly(24,92,250,374,250,360,700,104,700)
    body.poly(107,96,250,370,250,356,700,108,700)
    body.box(38,146,260,318,700)
    body.line(41,151,262,151,700)
    body.line(41,313,262,313,700)
    portrait(body,t,quarter=False,foreground=False)
    # Table top from her side to the camera edge.
    corners=[WIDE.project(p) for p in ([-1.2,0,-0.27],[1.2,0,-0.27],[1.2,0,0.6],[-1.2,0,0.6])]
    b.draw.polygon([(round(x),round(y)) for x,y in corners],20)
    r=random.Random(19)
    top=round(corners[0][1])
    for y in range(top,270,3):
        x=r.randrange(-60,480)
        b.line(r.choice([13,14,21]),x,y,x+r.randrange(12,90),y)
    b.line(12,0,top,479,top)
    b.line(14,0,top+1,479,top+1)
    def flat(points,c):
        b.draw.polygon([tuple(round(v) for v in WIDE.project(p)) for p in points],c)
    # Ink pad and paper are the insert's, carried through the table.
    flat([INSERT.table(*q) for q in [(139,155),(410,155),(469,251),(104,251)]],48)
    flat([INSERT.table(*q,0.002) for q in [(143,151),(411,151),(470,240),(109,240)]],69)
    pad=INSERT.table(90,176)
    ring=lambda rad,h=0:[pad+[rad*math.cos(a),h,rad*.55*math.sin(a)] for a in np.linspace(0,2*math.pi,28)]
    flat(ring(0.105),24)
    flat(ring(0.1,0.004),13)
    flat(ring(0.088,0.006),26)
    flat(ring(0.078,0.006),27)
    impressions(b,WIDE,t)
    # Upper arm and forearm from her shoulder, in the wide camera; the hand is the insert's drawing.
    gs=(WIDE.project(rim+[BLOCK_SIZE[0]/2,0,0])[0]-WIDE.project(rim-[BLOCK_SIZE[0]/2,0,0])[0])/152
    rx,ry=WIDE.project(rim)
    # The hand is the insert's drawing, foreshortened for the lower camera.
    # Place the drawing so its sleeve end sits on the rig's wrist, the point the elbow was solved for.
    wx,wy=WIDE.project(wrist)
    cx,cy=rx+gs*WRIST_PX[0],ry+gs*HAND_SQUASH*(WRIST_PX[1]+round(f*.3)-54*(1-g))
    hand=Scaled(b.image,rx+wx-cx,ry+wy-cy,gs,HAND_SQUASH)
    limb(b,[(SHOULDER+CAP_DROP,.1),(el,.092),(wrist,.072)])
    far(hand,BLOCK,g,f,arm=False)
    w_,dpt,h=BLOCK_SIZE
    box=lambda x0,x1,y0,y1,z0,z1:[base+[x,y,z] for x,y,z in [(x0,y1,z1),(x1,y1,z1),(x1,y0,z0),(x0,y0,z0)]]
    flat(box(-w_/2,w_/2,h,h,0,-dpt),22)
    flat([base+[x,y,0] for x,y in [(-w_/2,h),(w_/2,h),(w_/2,0),(-w_/2,0)]],21)
    flat([base+[x,y,0] for x,y in [(-w_/2,.008),(w_/2,.008),(w_/2,0),(-w_/2,0)]],12)
    kx,ky=WIDE.project(base+[0,h+0.012,-dpt/2])
    b.oval(18,kx-11,ky-7,kx+11,ky+5)
    b.oval(22,kx-8,ky-6,kx+6,ky+1)
    near(hand,BLOCK,finger_curls(t),f,palm=g)


# Low right-hand view. Preserve the projected front corner, knob and cuff.
SIDE=Camera((.31,.15,.16),(-.085,.047,-.06),645)


def side(b,t):
    base,rim,wrist,el,g,_=arm_world(t)
    def plane(col,points):
        b.draw.polygon([tuple(round(v) for v in SIDE.project(p)) for p in points],col)

    # Cabinet rails and the bright edge of the window over the bench.
    b.box(12,0,0,479,269)
    for x in range(-36,372,99):
        b.box(13,x,0,x+92,122)
        for y in (-19,34,87):
            b.box(18,x+4,y,x+88,y+48)
            b.box(20,x+6,y,x+86,y+43)
            b.line(14,x+6,y+41,x+6,y,x+86,y,w=2)
            b.box(12,x+28,y+9,x+64,y+29)
            b.box(15,x+31,y+11,x+61,y+20)
            b.box(21,x+40,y+25,x+52,y+31)
    b.box(40,361,0,479,137)
    b.box(5,378,0,479,115)
    b.box(4,378,65,479,115)
    b.box(40,427,0,438,115)
    b.box(48,0,118,479,269)
    b.box(20,0,124,479,269)
    rng=random.Random(71)
    for y in range(126,270,3):
        x=rng.randrange(-70,450)
        b.line(rng.choice((13,14,21)),x,y,x+95,y+2)
    plane(69,[INSERT.table(*q,.002) for q in [(143,151),(411,151),(470,240),(109,240)]])
    w,d,h=BLOCK_SIZE
    def corners(y):
        return [base+[x,y,z] for x,z in ((-w/2,0),(w/2,0),(w/2,-d),(-w/2,-d))]
    bottom,strip,top=map(corners,(0,.009,h))
    pad=INSERT.table(90,176)
    for rad,pad_height,col in [(.105,0,24),(.102,.004,13),(.091,.006,26),(.081,.006,27)]:
        plane(col,[pad+[rad*math.cos(a),pad_height,rad*.55*math.sin(a)]
                   for a in np.linspace(0,2*math.pi,48)])
    impressions(b,SIDE,t)
    for i,col in enumerate((21,14)):
        def band(lo,hi):
            return [lo[i],lo[i+1],hi[i+1],hi[i]]
        plane(24,band(bottom,strip))
        plane(col,band(strip,top))
        plane(22,band(corners(h-.003),top))
        for j in range(4):
            line=corners(.014+j*.006)
            p,q=line[i],line[i+1]
            b.line(20,*SIDE.project(p+.12*(q-p)),*SIDE.project(q-.18*(q-p)))
    plane(23,top)
    # Knob and fingers use the same physical centre, on opposite sides of it.
    kx,ky=SIDE.project(base+[0,h+.046,-d/2])
    # The knob and hand are drawn at the pad's distance; scale them with the block as it moves.
    k=np.linalg.norm(SIDE.pos-block_world(-90))/np.linalg.norm(SIDE.pos-base)
    a=Scaled(b.image,kx,ky,k)
    a.oval(20,-44,43,47,74)
    a.box(18,-26,6,27,58)
    a.box(21,12,9,23,55)
    a.oval(18,-51,-24,52,41)
    a.oval(20,-48,-22,49,34)
    a.oval(22,-33,-21,45,20)
    a.oval(23,-9,-17,33,-6)
    # Lift the hand by what the rig's wrist rise looks like from this camera, so the cuff stays on the wrist.
    lift=round(SIDE.project(wrist-[0,wrist_rise(t),0])[1]-SIDE.project(wrist)[1])
    hand=a.move(0,-lift/k)
    wx,wy=SIDE.project(wrist)
    wx,wy=round((wx-kx)/k),round((wy-ky+lift)/k)
    # The forearm continues toward the projected elbow. Lift fades at the cuff.
    ex,ey=SIDE.project(el)
    for col,width in [(39,84),(82,76)]:
        hand.line(col,wx,wy-14,(ex-kx)/k,(ey-ky+lift)/k,w=width)
    hand.poly(48,-74,-19,-42,-46,4,-56,wx+23,wy-60,wx+2,wy+17,38,20,-3,-9,-48,5)
    hand.poly(57,-70,-18,-40,-42,4,-52,wx+17,wy-57,wx-1,wy+12,37,14,-3,-14,-47,1)
    hand.poly(59,-42,-42,3,-52,wx+17,wy-57,wx+11,wy-39,10,-34)
    hand.line(40,wx+28,wy+21,wx+100,wy+14,w=3)
    hand.line(84,wx+20,wy-56,wx+1,wy+19,w=7)
    hand.line(107,wx+32,wy-54,wx+14,wy+19,w=5)
    for i,curl in enumerate(finger_curls(t)):
        # The front pads fold beneath the left lip of the knob.
        x=-74+17*i
        y=-12-i*5
        end=x-23+round(28*curl)
        tip=round(26+20*curl-i*4)
        for c,r in ((48,13),(57,11)):
            hand.line(c,x,y,x-11,14-i*4,end,tip,w=2*r)
            for u,v in [(x,y),(x-11,14-i*4),(end,tip)]:
                hand.oval(c,u-r,v-r,u+r,v+r)
        hand.line(59,x-6,y-6,x+1,y-9,x+5,y-7,w=3)
        hand.line(56,x-19,14-i*4,x-12,17-i*4,x-5,16-i*4,w=2)
        hand.oval(60,end-7,tip-7,end+5,tip+6)
        hand.line(69,end-4,tip-4,end,tip-5,w=2)
    # Oppose from the right. Stop at contact, then flatten the pad.
    u=round(79-34*g)
    v=round(8+19*g)
    for c,r in ((48,19),(57,16)):
        hand.line(c,77,-8,69,10,u,v,w=r*2)
        hand.oval(c,u-r,v-r,u+r,v+r)
    hand.line(59,81,-10,74,6,u+4,v-9,w=6)
    hand.line(56,62,4,69,9,75,10,w=2)
    hand.oval(60,u-11,v-10,u+5,v+6)
    hand.line(69,u-8,v-6,u-3,v-8,w=2)


def paint(plan,s,coords,rough):
    b=Brush(Image.new('L',(480,270)))
    t=drawing_time(s.dt,plan)
    if -140<=s.dt<-110:
        wide(b,t,s.n)
    elif -110<=s.dt<-78:
        side(b,t)
    elif -78<=s.dt<87:
        insert(b,t)
    else:
        studio(b,s.n)
        portrait(b,t)
    return b.image


def sound(stems,t,x,k,rng):
    # Quiet rain, dry wood and a delayed pair of plucked notes.
    stems['music'][:]=0
    stems['foley'][:]=0
    stems['ambience']+=.003*rng.normal(size=(len(t),2))
    for offset,hz,amp,decay,noise in [(-86,238,.052,29,.34),(-76,350,.04,24,.4),
            (0,132,.26,27,.32),(2,91,.085,19,.16),(37,403,.05,33,.65),
            (41,570,.028,19,.76)]:
        start=k+offset*1600
        v=t[:19200]
        pulse=amp*np.exp(-decay*v)*(np.sin(2*np.pi*hz*v)+noise*rng.normal(size=len(v)))
        stems['foley'][start:start+len(v)]+=pulse[:,None]*[1,.9]
    for offset,hz in [(-154,220),(-141,329.63),(-113,246.94),(58,293.66),(74,440),(113,369.99),(125,554.37)]:
        start=k+offset*1600
        v=t[:len(t)-start]
        a=.045*(1-np.exp(-70*v))*np.exp(-1.7*v)
        stems['music'][start:]+=(a*(np.sin(2*np.pi*hz*v)+.25*np.sin(4.01*np.pi*hz*v)))[:,None]*[.8,1]

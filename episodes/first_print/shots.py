"""First Print. All coordinates are native pixels. Draw back to front."""
import math
import random
import numpy as np
from PIL import Image, ImageDraw
from pbs.acting import blink, exposure, track
from pbs.grip import BLOCK, far, near, finger_curls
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


def portrait(b, t, quarter=True):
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
    if quarter and t>0:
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
    if quarter and t>0:
        quarter_features(h,p,shape,ink,asym)
        return
    for x,w,inner,extra in [(-19,16,1,0),(36,12,-1,asym)]:
        e=h.move(x,2)
        e.oval(58,-w,14,w,19)
        eye(e,w,dict(p,**{'raise':p['raise']+extra}),inner,ink)
        for dx in (-7,-1,5):
            e.box(49,dx,20+dx%3,dx+1,20+dx%3)
    h.poly(56,13,3,23,23,10,26)
    h.line(48,11,25,18,26,23,23,w=2)
    h.line(60,18,14,21,20,w=2)
    mouth(h,shape,dict(line=24,lip=60,inside=46,teeth=69,tongue=59,crease=59))
    if t < -85:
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
    shade=round((211-y)*.53)
    # Cast onto paper only. Keep ink on top of the penumbra.
    if x>205:
        b.oval(16 if shade else 15,max(139,x-77-shade),185,min(437,x+69),212)
    if t>=0:
        b.poly(27,211,182,266,189,315,164,297,188,347,179,304,201,277,205,227,208,254,200)
        b.poly(28,217,184,268,190,302,174,276,196)
        b.line(69,264,199,297,189)
        b.box(69,301,191,304,192)
        for _ in range(42):
            px,py=r.randrange(234,325),r.randrange(179,210)
            if b.image.getpixel((px,py)) in [27,28]:
                b.box(16,px,py,px+1,py)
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
    near(rim,BLOCK,finger_curls(t),f,taps)


def paint(plan,s,coords,rough):
    b=Brush(Image.new('L',(480,270)))
    t=exposure(s.dt,plan['drawing_hz'])
    if -111<=s.dt<87:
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

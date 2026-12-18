"""Folded note. One hand pins the paper, the other lifts the flap; a glance up before it falls open."""
import math
import numpy as np
from PIL import Image, ImageDraw
from pbs.acting import blink, drawing_time, track
from pbs.face import eye


class Pen:
    def __init__(self, image):
        self.image, self.d = image, ImageDraw.Draw(image)

    def pts(self, xy):
        return [(round(x), round(y)) for x,y in zip(xy[::2],xy[1::2])]

    def line(self, c, *xy, w=1):
        self.d.line(self.pts(xy), c, width=w, joint='curve')

    def poly(self, c, *xy):
        self.d.polygon(self.pts(xy), c)

    def oval(self, c, *xy):
        self.d.ellipse(self.pts(xy), c)

    def box(self, c, *xy):
        self.d.rectangle(self.pts(xy), c)

    def dot(self, c, x, y, r):
        self.d.ellipse([round(x-r),round(y-r),round(x+r),round(y+r)], c)


class Brush:
    """Offset view of a Pen, as pbs.face.eye expects."""
    def __init__(self, pen, x, y):
        self.p, self.x, self.y = pen, x, y

    def move(self, x, y):
        return Brush(self.p, self.x+x, self.y+y)

    def _xy(self, xy):
        return [v+(self.x if i%2==0 else self.y) for i,v in enumerate(xy)]

    def line(self, c, *xy, w=1):
        self.p.line(c, *self._xy(xy), w=w)

    def oval(self, c, *xy):
        # Save the projected sclera outline, including in the detail camera.
        # The shared eye can paint past the lid on a deep downward glance.
        bounds=self.p.pts(self._xy(xy))
        if c==69:
            (x,y),(r,b)=bounds
            self.bounds=(x,y,r+1,b+1)
            self.aperture=Image.new('1',(r-x+1,b-y+1))
            ImageDraw.Draw(self.aperture).ellipse((0,0,r-x,b-y),1)
            self.p.oval(c,*self._xy(xy))
        elif c in (6,36,45):
            patch=self.p.image.crop(self.bounds)
            x,y=self.bounds[:2]
            ImageDraw.Draw(patch).ellipse([(u-x,v-y) for u,v in bounds],c)
            self.p.image.paste(patch,(x,y),self.aperture)
        else:
            self.p.oval(c,*self._xy(xy))

    def box(self, c, *xy):
        self.p.box(c, *self._xy(xy))


# Contact clock: the flap lands open at 0.
PRESS, PINCH, PEEK, GLANCE_END, RELEASE = -120, -60, -40, -16, 8
HEART_SEEN, SCAN_END = 12, 30          # her eyes reach the heart, and finish reading
FOLD, BOTTOM, FLAP = .62, .30, .22     # table depth of the fold, bottom-half depth, flap depth
EDGE_X = 50                             # where the opening hand holds the flap edge
CAMERA = 30                             # camera elevation (atan 85/150), degrees: outer face shows below 180-CAMERA
SKIN = [48,56,57,59,60,61]
SLEEVE = [39,82,84,107]


def block(plan, s):
    return dict(height=.9, distance=2, yaw=0, points=[[0,.9,0]])


def pt(x, z, h=0.0):
    """Table point: x across (note units), z depth from her far edge (0) to the near edge (1), h height."""
    s=.85+.3*z
    return 240+x*s, 152+85*z-150*h*s


def angle(t):
    """Flap angle about the near fold: 0 folded, 180 open toward camera. A peek, a hold through the glance,
    then the fall past upright gathers speed and lands."""
    if t<PINCH:
        return 0.0
    if t<GLANCE_END:
        return track(t,(PINCH,0),(PEEK,62),(GLANCE_END,62))
    if t<0:
        u=(t-GLANCE_END)/-GLANCE_END
        return 62+118*u*u
    return 180.0


def grip_point(t):
    a=math.radians(angle(t))
    return pt(EDGE_X, FOLD-FLAP*math.cos(a), FLAP*math.sin(a))


def room(b):
    b.box(80,0,0,479,152)
    b.box(79,0,0,479,6)
    b.box(36,22,14,128,112)
    b.box(115,28,20,122,106)
    b.box(116,28,20,122,40)
    b.line(36,75,20,75,106,w=4)
    b.line(36,28,63,122,63,w=4)
    for x,y in [(44,30),(98,48),(60,86),(110,92)]:
        b.dot(121,x,y,1)
    b.oval(52,388,18,436,66)
    b.oval(61,398,28,426,56)
    b.oval(92,404,34,420,50)


def face_params(t):
    if t<-150:
        look,down=track(t,(-180,3),(-160,0)),track(t,(-180,1),(-160,4))
    elif t<PEEK:
        look,down=track(t,(-150,-3),(-128,-4),(-104,3),(-64,4)),4
    elif t<GLANCE_END:
        look=track(t,(PEEK,4),(-36,0),(-20,0),(GLANCE_END,2))
        down=track(t,(PEEK,4),(-36,-3),(-20,-3),(GLANCE_END,4))
    elif t<SCAN_END:
        # She reads before she reacts: short saccades with holds, from the jar to the heart to the writing.
        look=track(t,(GLANCE_END,2),(-2,-2),(9,-2),(12,3),(22,3),(25,-4),(SCAN_END,-4))
        down=track(t,(GLANCE_END,4),(-2,4),(22,4),(25,5),(SCAN_END,5))
    else:
        # Then she looks up from the note, smiling.
        look,down=track(t,(SCAN_END,-4),(48,0),(90,-1)),track(t,(SCAN_END,5),(48,1),(90,0))
    react=track(t,(0,0),(4,1),(40,.6))
    lift=track(t,(PEEK,0),(-36,-4),(-20,-4),(GLANCE_END,0))
    # The smile waits until her eyes reach the heart.
    smile=track(t,(HEART_SEEN,0),(32,1))
    # One brow climbs higher, and settles as the smile arrives.
    brows=(4.5*react*(1-.5*smile),1.5*react)
    # Held breath through the peek and glance; the shoulders let go after the landing.
    shoulders=track(t,(PEEK,0),(-30,-2),(0,-2),(14,2),(40,1.5))
    # The eyes arrive first. The nose travels farther than the skull and
    # the ears counter-rotate. Hold the last turn before looking back up.
    turn=track(t,(0,0),(8,-2),(12,-2),(20,3),(26,3),(36,-3),(38,-3),(54,0))
    # Blink during the turn back, then hold eye contact through the smile.
    shut=blink(t,-170,-34,36,96)
    return dict(turn=turn,look=look,down=down,react=react,lift=lift,smile=smile,shut=shut,brows=brows,shoulders=shoulders)


EYE_Y = 70


def girl(b,t):
    f=face_params(t)
    yaw=round(f['turn'])
    drift=round(f['turn']/3)
    hx,hy=240+drift,74+round(f['lift'])+round(2*f['down']/4)
    # Torso and neck, cut by the table's far edge.
    d=f['shoulders']
    b.poly(39,150,152,164,112+d,204,100+d,276,100+d,316,112+d,330,152)
    b.poly(82,154,152,167,115+d,206,104+d,274,104+d,313,115+d,326,152)
    b.line(84,206,104+d,240,118+d,274,104+d,w=3)
    b.box(48,227,hy+30,253,108)
    b.box(57,230,hy+30,250,108)
    # Hair behind, head, ears.
    b.oval(36,hx-50,hy-56,hx+50,hy+34)
    b.oval(48,hx-44,hy-44,hx+44,hy+50)
    b.oval(57,hx-42,hy-42,hx+42,hy+48)
    for x in (-45-drift,45-drift):
        b.oval(48,hx+x-7,hy-6,hx+x+7,hy+14)
        b.oval(57,hx+x-5,hy-4,hx+x+5,hy+12)
    # Fringe and curls.
    b.poly(36,hx-46,hy-10,hx-40,hy-44,hx,hy-56,hx+40,hy-44,hx+46,hy-10,hx+28,hy-30,hx+yaw,hy-34,hx-30,hy-28)
    for x,y,r in [(-44,-30,14),(-22,-50,16),(4,-54,17),(28,-46,15),(46,-24,13)]:
        b.dot(36,hx+x,hy+y,r)
        b.line(30,hx+x-r+5,hy+y+2,hx+x-r+10,hy+y+r-5,w=2)
    # Rotate the features around the head centre, leaving the neck planted.
    hx+=yaw
    # Eyes: the shared eye drawing.
    for (x,inner),brow in zip([(-22,1),(22,-1)],f['brows']):
        e=Brush(b,hx+x,hy+EYE_Y-74)
        p=dict(open=(1.0+.25*f['react'])*(1-f['shut']),squint=.1+.35*f['smile'],look=f['look'],look_y=f['down'],
               worry=0,**{'raise':brow})
        eye(e,13,p,inner,dict(line=24,white=69,iris=6,pupil=36,shine=45,brow=18,skin=57,crease=59))
    # Nose, cheeks, mouth.
    tip=round(1.5*f['turn'])-yaw-drift
    b.line(48,hx+1,hy+8,hx-3+tip,hy+20,hx+3+tip,hy+21,w=2)
    for x in (-27,27):
        b.oval(59,hx+x-6,hy+20,hx+x+6,hy+26)
    s=f['smile']
    b.line(48,hx-11-2*s,hy+29-3*s,hx,hy+31+s,hx+11+2*s,hy+29-3*s,w=2)
    if s>.5:
        b.line(60,hx-7,hy+31,hx+7,hy+31,w=1)


def table(b):
    b.box(88,0,152,479,269)
    for y in (168,190,218,250):
        b.line(87,0,y,479,y)
    for x,y in [(30,175),(380,200),(140,238),(420,256)]:
        b.line(89,x,y,x+40,y)
    b.box(52,0,262,479,269)
    b.line(51,0,152,479,152,w=2)


def quad(b,c,x0,x1,z0,h0,z1,h1):
    b.poly(c,*pt(x0,z0,h0),*pt(x1,z0,h0),*pt(x1,z1,h1),*pt(x0,z1,h1))


def note_bottom(b):
    near=FOLD
    far=FOLD-BOTTOM
    b.poly(64,*pt(-60,far),*pt(64,far),*pt(64,near+.01),*pt(-60,near+.01))
    quad(b,70,-62,62,far,0,near,0)
    # The drawing inside: a jar with a firefly and a heart, in ink.
    ink=115
    # Leave clearance for the full ink stroke under the folded edge at insert scale.
    jx,jz=-12,FOLD-.125
    b.line(ink,*pt(jx-12,jz-.07),*pt(jx-12,jz+.07),*pt(jx+12,jz+.07),*pt(jx+12,jz-.07),w=2)
    b.line(ink,*pt(jx-14,jz-.08),*pt(jx+14,jz-.08),w=2)
    b.dot(93,*pt(jx,jz),3)
    b.dot(92,*pt(jx,jz),1)
    hx,hz=26,FOLD-.13
    x,y=pt(hx,hz)
    b.dot(99,x-4,y-2,4)
    b.dot(99,x+4,y-2,4)
    b.poly(99,x-8,y-1,x+8,y-1,x,y+8)
    for i in range(2):
        b.line(1,*pt(-44,FOLD-.05+.02*i),*pt(-4+8*i,FOLD-.05+.02*i))


def flap(b,t):
    a=math.radians(angle(t))
    edge_z,edge_h=FOLD-FLAP*math.cos(a),FLAP*math.sin(a)
    outer=angle(t)<180-CAMERA
    # Its shadow on the bottom half, shorter as it stands up, and the outer face darkening as it turns
    # away from the lamp.
    if 0<angle(t)<180:
        quad(b,64,-62,62,FOLD,0,FOLD-FLAP*abs(math.cos(a))*.9,0) if angle(t)<90 else None
    quad(b,(17 if angle(t)<20 else 65 if angle(t)<45 else 64) if outer else 70,-62,62,FOLD,0,edge_z,edge_h)
    x0,y0=pt(-62,edge_z,edge_h)
    x1,y1=pt(62,edge_z,edge_h)
    b.line(65 if outer else 64,x0,y0,x1,y1,w=1)
    if outer:
        # The two diagonal creases travel with the paper, including the close view.
        def surface(x,r):
            return pt(x,FOLD-r*FLAP*math.cos(a),r*FLAP*math.sin(a))
        b.line(16,*surface(-60,.94),*surface(0,.23),*surface(60,.94))
        b.line(70,*surface(-60,.9),*surface(0,.19),*surface(60,.9))
    if not outer:
        for i in range(3):
            d=FLAP*(.3+.2*i)
            z,h=FOLD-d*math.cos(a),d*math.sin(a)
            b.line(1,*pt(-40,z,h),*pt(30-10*i,z,h))
    if angle(t)>0:
        b.line(64,*pt(-62,FOLD),*pt(62,FOLD),w=1)


def elbow_point(shoulder,side,wrist):
    """Solve in depth with a fixed outward bend. A folded arm foreshortens on screen."""
    s=np.array([*shoulder,0.])
    w=np.array([*wrist,52.])
    d=w-s
    length=np.linalg.norm(d)
    u=d/length
    along=(56**2-64**2+length**2)/(2*length)
    pole=np.array([side,.74,-.25])
    normal=pole-u*np.dot(pole,u)
    return s+along*u+math.sqrt(56**2-along**2)*normal/np.linalg.norm(normal)


def arm(b,shoulder,side,wrist):
    elbow=elbow_point(shoulder,side,wrist)[:2]
    b.line(39,*shoulder,*elbow,*wrist,w=19)
    b.line(82,*shoulder,*elbow,*wrist,w=15)
    b.dot(82,*elbow,7)
    b.line(84,shoulder[0],shoulder[1]-5,elbow[0],elbow[1]-5,w=2)
    w=np.array(wrist,float); e=np.array(elbow,float)
    d=(w-e)/np.linalg.norm(w-e); n=np.array([-d[1],d[0]])
    b.line(107,*(w-d*3+n*8),*(w-d*3-n*8),w=3)


def steady(t):
    """Wrist and fingertip pads of the steadying hand. It slides in, then presses at PRESS."""
    slide=track(t,(-150,1),(PRESS-2,0))
    x=-64-38*slide
    z=FOLD-BOTTOM+.05-.06*slide
    pressed=t>=PRESS
    lift=0 if pressed else .015
    # Bearing down past the resting press drops and leans the palm toward the pads, which flattens the
    # fingers; the light touch after the release lifts it slightly. The resting press keeps its old pose.
    # Prepare the wrist during the approach instead of jumping up on contact.
    dp=pressure(t)-pressure(PRESS+4)*track(t,(PRESS-10,0),(PRESS-2,1))
    wrist=pt(x,z-.12)
    wrist=(wrist[0]+3*dp,wrist[1]+4.5*dp)
    tips=[pt(x-16+11*i,z+.02-.008*abs(i-1.5),lift) for i in range(4)]
    thumb=pt(x+24,z-.05,lift)
    return wrist,tips,thumb,pressed


def pressure(t):
    """How hard the steadying hand bears down: 0 lifted, .35 resting on the note. It braces as the other hand
    takes the edge and pulls the flap up, holds through the peek and glance, eases while the flap falls, takes
    the small jolt of the landing, then lets go to a light touch. The pads never move."""
    return track(t,(PRESS,0),(PRESS+4,.35),(PINCH-2,.35),(PINCH+6,1),(GLANCE_END,1),(-2,.7),(2,1),
                 (RELEASE+12,.15))


def steady_hand(b,t):
    wrist,tips,thumb,pressed=steady(t)
    # The pads spread and the nail beds blanch under pressure.
    p=pressure(t)
    if pressed:
        # Tight contact shadows stay under the pads as the palm relaxes.
        for x,y in tips:
            b.oval(52,x-3,y+1,x+4+2*p,y+4+1.5*max(p-pressure(PRESS+4),0))
    arm(b,(176,124+round(face_params(t)['shoulders'])),-1,(wrist[0]-2,wrist[1]-6))
    b.oval(48,wrist[0]-16,wrist[1]-6,wrist[0]+18,wrist[1]+10)
    b.oval(57,wrist[0]-14,wrist[1]-4,wrist[0]+16,wrist[1]+8)
    b.line(48,wrist[0]+10,wrist[1]+4,*thumb,w=8)
    b.line(57,wrist[0]+10,wrist[1]+4,*thumb,w=5)
    for tip in tips:
        x,y=tip
        root=(wrist[0]+(x-wrist[0])*.3,wrist[1]+5)
        joint=(x+.22*(wrist[0]-x),y-6+2*p)
        for colour,width in ((48,8),(57,5)):
            b.line(colour,*root,*joint,x,y,w=width)
            b.dot(colour,*joint,width//2)
        if pressed:
            # Spread right and down only, so the outer pad keeps its edge in the insert frame.
            dp=p-pressure(PRESS+4)
            b.oval(60,tip[0]-3,tip[1]-1,tip[0]+3+3*max(dp,0),tip[1]+3+1.5*max(dp,0))
        # Follow the distal bone even as the palm flattens.
        nx,ny=joint
        b.line(60 if p>.6 else 56,nx-1,ny,nx+1,ny)


def opener(t):
    """Wrist, index tip and thumb tip of the opening hand. It reaches to the flap edge, holds it through the
    lift and lets go after the paper lands."""
    gx,gy=grip_point(t)
    reach=track(t,(-112,1),(PINCH-2,0))
    away=track(t,(RELEASE,0),(RELEASE+24,1))
    rx,ry=pt(96,.24)
    ox,oy=rx*reach+gx*(1-reach),ry*reach+gy*(1-reach)
    if t>=RELEASE:
        lx,ly=pt(96,.5)
        ox,oy=gx*(1-away)+lx*away,gy*(1-away)+ly*away
    a=math.radians(angle(t))
    # Along the flap toward the fold, on screen: the index pad sits just inside the paper.
    ix,iy=np.array(pt(EDGE_X,FOLD-(FLAP-.05)*math.cos(a),(FLAP-.05)*math.sin(a)))-np.array([gx,gy])
    holding=PINCH<=t<RELEASE
    index=(ox+ix,oy+iy) if holding else (ox-2,oy+4)
    thumb=(ox+ix*.9+3,oy+iy*.9) if holding else (ox+8,oy+2)
    # Relax the wrist out and down as the paper rises. Keep both pads pinned to the edge.
    relax=track(t,(PINCH,0),(PEEK,1),(GLANCE_END,1),(-3,0))
    wrist=(ox+22+7*relax,oy-16+12*relax)
    return wrist,index,thumb,holding


FINGER_LAG = 2   # frames between the middle, ring and little finger


def finger_curl(t,i):
    """Curl of free finger i (0 middle, 1 ring, 2 little): -1 spread, 0 resting, 1 tucked. The fingers open a
    little as the hand arrives, then fold one after another from the moment the thumb takes the edge, each
    overshooting before it settles; after the landing they open in the same order as the hand lets go."""
    d=FINGER_LAG*i
    return track(t,(PINCH-14,0),(PINCH-4,-.35),(PINCH+d,-.35),(PINCH+d+5,1.15),(PINCH+d+9,1),(RELEASE+d,1),
                 (RELEASE+d+6,-.25),(RELEASE+d+14,0))


def free_finger(wrist,i,curl):
    """Root, middle joint and tip of free finger i. Curling lifts the middle joint and folds the tip in
    toward the palm, so a tucked finger clears the paper under the hand."""
    x,y=wrist
    root=(x-4+i*6,y+9)
    joint=(x-2+7*i-curl,y+18-i*2-4*curl)
    tip=(joint[0]+1-5*curl,joint[1]+8-i-7*curl)
    return root,joint,tip


def opening_hand(b,t,part):
    wrist,index,thumb,holding=opener(t)
    if part in ('all','body'):
        arm(b,(304,124+round(face_params(t)['shoulders'])),1,(wrist[0]+2,wrist[1]-6))
        b.oval(48,wrist[0]-15,wrist[1]-6,wrist[0]+13,wrist[1]+18)
        b.oval(57,wrist[0]-13,wrist[1]-4,wrist[0]+11,wrist[1]+16)
        # Three resting fingers curl in sequence while the thumb and index take the weight.
        x,y=wrist
        b.line(59,x-10,y-1,x-5,y-3,x+4,y-3,w=2)
        for i in (2,1,0):
            curl=finger_curl(t,i)
            root,joint,tip=free_finger(wrist,i,curl)
            for col,r in ((48,4),(57,3)):
                b.line(col,*root,*joint,*tip,w=2*r)
                b.dot(col,*joint,r)
                b.dot(col,*tip,r-1)
            b.line(59,joint[0]-2,joint[1]-1,joint[0]+1,joint[1]-1)
            # The nail turns away as the fingertip wraps under the joint.
            visible=1-track(curl,(.15,0),(.85,1))
            if visible>.15:
                b.oval(58,tip[0]-1.6,tip[1]-3*visible,tip[0]+1.5,tip[1])
    if part in ('all','index'):
        b.line(48,wrist[0]-6,wrist[1]+10,*index,w=8)
        b.line(57,wrist[0]-6,wrist[1]+10,*index,w=5)
        b.oval(61,index[0]-3,index[1]-2,index[0]+3,index[1]+3)
    if part in ('all','thumb'):
        base=(wrist[0]-10,wrist[1]+2)
        joint=((base[0]+thumb[0])/2-2,(base[1]+thumb[1])/2-2)
        for col,r in ((48,5),(57,4)):
            b.line(col,*base,*joint,*thumb,w=2*r)
            b.dot(col,*joint,r)
            b.dot(col,*thumb,r-1)
        b.line(59,joint[0]-1,joint[1]-2,joint[0]+2,joint[1])
        if holding:
            b.oval(60,thumb[0]-3,thumb[1]-2,thumb[0]+3,thumb[1]+3)
            if isinstance(b,DetailPen):
                b.line(61,thumb[0]-2,thumb[1],thumb[0],thumb[1]-1,w=.7)


def scene(b,t):
    room(b)
    girl(b,t)
    table(b)
    note_bottom(b)
    steady_hand(b,t)
    # Occlusion: the thumb is on the flap's outer face and the index on its inner face. The camera sees the
    # outer face until the flap passes 180-CAMERA degrees, so the index (and the hand behind it) go under the
    # paper until then and over it after.
    outer=angle(t)<180-CAMERA
    holding=opener(t)[3]
    if holding and outer:
        opening_hand(b,t,'body'); opening_hand(b,t,'index'); flap(b,t); opening_hand(b,t,'thumb')
    elif holding:
        opening_hand(b,t,'thumb'); flap(b,t); opening_hand(b,t,'body'); opening_hand(b,t,'index')
    else:
        flap(b,t); opening_hand(b,t,'all')


# Leave three frames on the settled grip, then carry the lift across
# the cut. The viewer gets four wide frames before the glance begins.
CATCH_IN, CATCH_OUT = PINCH, PEEK-4


class DetailPen(Pen):
    """Reproject the original drawing commands at the insert scale on the native grid."""
    # Keep the chin above the crop and both hands inside the frame.
    scale=2.6

    def pts(self,xy):
        return [(round(240+(x-247)*self.scale),round(135+(y-182)*self.scale))
                for x,y in zip(xy[::2],xy[1::2])]

    def line(self,c,*xy,w=1):
        super().line(c,*xy,w=round(w*self.scale))

    def dot(self,c,x,y,r):
        self.oval(c,x-r,y-r,x+r,y+r)


def paint(plan,s,coords,rough):
    t=drawing_time(s.dt,plan)
    pen=DetailPen if CATCH_IN<=s.dt<CATCH_OUT else Pen
    b=pen(Image.new('L',(480,270)))
    scene(b,t)
    return b.image


def sound(stems,t,x,k,rng):
    """Fingertips settle on paper, a dry tick as the edge is caught, paper rustle while the flap moves; the
    engine's contact hit is the flap landing."""
    stems['foley']*=.45
    for frame,gain,decay,freq in [(PRESS,.07,55,210),(PINCH,.05,140,2600)]:
        start=k+frame*1600
        u=t[:len(t)-start]
        tap=gain*np.exp(-decay*u)*(np.sin(2*np.pi*freq*u)+.6*rng.normal(size=len(u)))
        stems['foley'][start:]+=tap[:,None]*[1,.8]
    for a,b in [(PINCH+2,PEEK),(GLANCE_END,0)]:
        start,end=k+a*1600,k+b*1600
        n=end-start
        u=np.arange(n)/n
        env=np.sin(np.pi*u)**2*(.5+.5*u if b==0 else 1)
        noise=rng.normal(size=n)
        crinkle=noise-np.concatenate([[0],noise[:-1]])
        stems['foley'][start:end]+=.018*(env*crinkle)[:,None]*[.8,1]

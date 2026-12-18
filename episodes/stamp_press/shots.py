"""Stamp press. A transfer test for Folded Note's planted contact and eye timing.

One hand pins an envelope, the other carries a stamp to its corner and presses it down. The framing is closer
and off-centre: the reader sits on the left third, the action on the right. The acting reuses the shared tools
only (pbs.acting.track/blink/drawing_time, pbs.face.eye/mouth); nothing here changes shared drawing code.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from pbs.acting import blink, drawing_time, track
from pbs.face import aim as screen_aim, eye, mouth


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
    """Offset view of a Pen, as pbs.face expects. Iris, pupil and shine are clipped to the eye white, as in
    Folded Note, so a deep downward look cannot paint onto the cheek."""
    def __init__(self, pen, x, y):
        self.p, self.x, self.y = pen, x, y

    def move(self, x, y):
        return Brush(self.p, self.x+x, self.y+y)

    def _xy(self, xy):
        return [v+(self.x if i%2==0 else self.y) for i,v in enumerate(xy)]

    def line(self, c, *xy, w=1):
        self.p.line(c, *self._xy(xy), w=w)

    def poly(self, c, *xy):
        self.p.poly(c, *self._xy(xy))

    def oval(self, c, *xy):
        bounds=self.p.pts(self._xy(xy))
        if c==69:
            (x,y),(r,b)=bounds
            self.bounds=(x,y,r+1,b+1)
            self.aperture=Image.new('1',(r-x+1,b-y+1))
            ImageDraw.Draw(self.aperture).ellipse((0,0,r-x,b-y),1)
            self.p.oval(c,*self._xy(xy))
        elif c in (6,36,45) and hasattr(self,'bounds'):
            patch=self.p.image.crop(self.bounds)
            x,y=self.bounds[:2]
            ImageDraw.Draw(patch).ellipse([(u-x,v-y) for u,v in bounds],c)
            self.p.image.paste(patch,(x,y),self.aperture)
        else:
            self.p.oval(c,*self._xy(xy))

    def box(self, c, *xy):
        self.p.box(c, *self._xy(xy))


def block(plan, s):
    """Fixed camera; the picture is drawn in native pixels by paint()."""
    c=plan['camera']
    return dict(height=c['height'], distance=c['distance'], yaw=0, points=[[0,c['height'],0]])


# Contact clock: the stamp is pressed down at 0.
PRESS = -110                  # the steadying pads land on the envelope
LIFT, CARRY_END = -86, -34    # the stamp hand lifts off the table and arrives over the corner
DOWN = -8                     # it starts down onto the corner
RUB, RUB_END = 6, 24          # the thumb smooths the stamp
# Thumb offset across the stamp during the rub: left, right, a shorter left, settle. The thumb stops and turns
# at each reversal; the rub sound is keyed to the same frames.
RUB_KEYS = ((RUB,0),(RUB+5,-5),(RUB+11,5),(RUB+16,-3),(RUB_END,0))
REVERSALS = (RUB+5,RUB+11,RUB+16)
INSERT_IN, INSERT_OUT = 0, RUB_END+1   # cut on placement, hold six frames before the rub
AWAY = 28                     # the hand leaves
GLANCE, GLANCE_END = 32, 56   # she looks up at us, then back to the stamp
LINEUP_BLINK = -30             # a blink in the line-up hold, between CARRY_END and DOWN
LEAD = 4                      # the eyes arrive this many frames before the hand

HEAD = (186, 92)              # reader on the left third (Folded Note: centred at 240)
HEAD_R = 58                   # closer framing (Folded Note: 44)
SHOULDERS = {-1: (118,152), 1: (262,152)}
UPPER, FORE, DEPTH = 78, 90, 60
MAX_BEND = 135                # straightest elbow allowed, degrees (180 is a locked arm)
SHOULDER_GIVE = 18            # how far a shoulder may come forward to make up a long reach, px
CORNER = (340, 219)           # where the stamp lands, top right of the envelope
REST = (386, 236)             # the stamp hand's start on the table
SKIN = [48,56,57,59,60,61]
SLEEVE = [39,82,84,107]


def pressure(t):
    """The steadying hand settles at the press, braces as the stamp goes down and through the rub, then lets
    go to a light touch. Same shape as Folded Note's, keyed to this action."""
    return track(t,(PRESS,0),(PRESS+4,.35),(DOWN-2,.35),(0,1),(RUB_END,1),(AWAY+20,.15))


def steady(t):
    """Wrist and pads of the steadying hand (screen left). It slides in and plants at PRESS; the pads never
    move after that. Pressure above rest drops and leans the palm toward the pads."""
    slide=track(t,(-160,1),(PRESS-2,0))
    x0,y0=212-40*slide,214+6*slide
    tips=[(x0-14+10*i,y0+8-abs(i-1.5)) for i in range(4)]
    lift=0 if t>=PRESS else 4
    tips=[(x,y-lift) for x,y in tips]
    dp=pressure(t)-.35 if t>=PRESS else 0
    wrist=(x0-6+3*dp,y0-14+4*dp)
    thumb=(x0+18,y0-2-lift)
    return wrist,tips,thumb,t>=PRESS


def stamp_path(t):
    """Centre of the stamp. Picked up at REST, carried in a rising arc, held over the corner while she lines it
    up, lowered and pressed at 0; from contact on it stays exactly on the corner."""
    if t>=0:
        return CORNER
    u=track(t,(LIFT,0),(CARRY_END,1))
    x=REST[0]+(CORNER[0]+6-REST[0])*u
    y=REST[1]+(CORNER[1]-14-REST[1])*u-26*math.sin(math.pi*u)
    # Line it up: a small correction left and down, then the press.
    x-=track(t,(CARRY_END,0),(-20,4),(-14,6))
    y+=track(t,(-20,0),(-14,2),(DOWN,2),(0,14))
    return (x,y)


def rub_offset(t):
    """Thumb x offset from the stamp centre during the rub, 0 outside it."""
    return track(t,*RUB_KEYS) if RUB<=t<RUB_END else 0


def stamp_hand(t):
    """Wrist, thumb pad and index pad of the stamp hand. It pinches the stamp through the carry, presses with
    the thumb at contact, rubs left-right and leaves to the right."""
    sx,sy=stamp_path(t)
    rub=rub_offset(t)
    away=track(t,(AWAY,0),(AWAY+22,1))
    # The wrist rocks a little with the thumb; the index pad stays put as the brace.
    thumb=(sx+rub,sy-1)
    index=(sx+15,sy+4)
    wrist=(sx+18+.4*rub,sy-18)
    if t>=AWAY:
        ax,ay=400,190
        wrist=(wrist[0]+(ax-wrist[0])*away,wrist[1]+(ay-wrist[1])*away)
        thumb=(thumb[0]+(ax-24-thumb[0])*away,thumb[1]+(ay+14-thumb[1])*away)
        index=(index[0]+(ax-14-index[0])*away,index[1]+(ay+18-index[1])*away)
    return wrist,thumb,index


def gaze_target(t):
    """Where her eyes point on screen. They lead the stamp by LEAD frames while it travels, sit on the corner
    while she lines it up and presses, come up to the lens for the glance, and go back to the stamp."""
    if t<LIFT-6:
        return steady(t)[1][1] if t<PRESS+10 else REST
    if t<GLANCE:
        return stamp_path(min(t+LEAD,0))
    return None


def aim(target):
    """Iris offset for a point on the table. Her eyes sit well above the table, so the useful range is the
    table's right half; anything further left pins the eyes left."""
    return screen_aim(target, origin=(330,188), pixels_per_step=(10,6),
                      x_limits=(-5,5), y_limits=(0,5))


def face_params(t):
    # Acquire the stamp across three exposures before the wrist lifts.
    if PRESS+6<=t<PRESS+12:
        start=aim(steady(PRESS+6)[1][1])
        end=aim(REST)
        look,down=(track(t,(PRESS+6,a),(PRESS+12,b)) for a,b in zip(start,end))
    elif t<GLANCE:
        look,down=aim(gaze_target(t))
    else:
        x,y=aim(CORNER)
        look=track(t,(GLANCE,x),(GLANCE+5,0),(GLANCE_END-6,0),(GLANCE_END,x))
        down=track(t,(GLANCE,y),(GLANCE+5,-1),(GLANCE_END-6,-1),(GLANCE_END,y))
    # Concentration lets go in two stages: half as the rub ends, the rest as she looks up. Her left side (screen
    # right) lets go and smiles first; the other side follows three to five frames later, so the face changes
    # across about a dozen frames instead of switching drawings on one.
    focus=track(t,(CARRY_END,0),(-20,1),(0,1),(RUB_END,.5),(GLANCE+2,0))
    focus_lag=track(t,(CARRY_END,0),(-20,1),(0,1),(RUB_END,.5),(GLANCE+5,0))
    lift=track(t,(GLANCE,0),(GLANCE+5,-3),(GLANCE_END-6,-3),(GLANCE_END,0))
    smile_lead=track(t,(GLANCE+1,0),(GLANCE+9,1))
    smile=track(t,(GLANCE+4,0),(GLANCE+14,1))
    # Blinks: one in the line-up hold, after the stamp has arrived over the corner and before it starts down;
    # one on the turn back down; never while she is looking up.
    shut=blink(t,-136,LINEUP_BLINK,GLANCE_END-2)
    return dict(look=look,down=down,focus=focus,focus_lag=focus_lag,lift=lift,smile=smile,smile_lead=smile_lead,
                shut=shut)


MOUTH_FLAT = (-4,41,7,39,18,39,29,42)
MOUTH_PRESS = (0,43,6,41,19,41,25,43)
MOUTH_SMILE = (-4,36,7,43,18,43,29,35)


def mouth_line(f):
    """Mouth line in face-local pixels, blended per corner: each half moves from flat toward pressed with that
    side's focus and toward the smile with that side's smile, so the screen-right corner turns up first."""
    out=[]
    for i,(a,b,c) in enumerate(zip(MOUTH_FLAT,MOUTH_PRESS,MOUTH_SMILE)):
        right=i>=4
        focus=f['focus'] if right else f['focus_lag']
        smile=f['smile_lead'] if right else f['smile']
        v=a+(b-a)*focus
        out.append(round(v+(c-v)*smile))
    return out


def room(b):
    b.box(80,0,0,479,168)
    b.box(79,0,0,479,6)
    # A picture frame on the right of the wall, a shelf edge on the left.
    b.box(52,330,26,452,112)
    b.box(36,338,34,444,104)
    b.line(121,350,90,380,60,410,80,432,52,w=2)
    b.box(52,0,40,70,46)


def table(b):
    b.box(88,0,168,479,269)
    for y in (186,212,244):
        b.line(87,0,y,479,y)
    b.line(51,0,168,479,168,w=2)


def envelope(b):
    b.poly(64,196,200,366,200,380,252,182,252)
    b.poly(70,198,202,364,202,377,250,185,250)
    # Flap seam and address lines.
    b.line(17,198,202,280,226,364,202)
    for y,x0,x1 in [(232,236,306),(238,236,296),(244,236,286)]:
        b.line(115,x0,y,x1,y)


def stamp(b,t):
    x,y=stamp_path(t)
    pressed=t>=0
    b.box(70,x-12,y-14,x+12,y+14)
    for i in range(-10,11,5):
        b.dot(88,x+i,y-14,1); b.dot(88,x+i,y+14,1)
    b.box(99,x-8,y-10,x+8,y+10)
    b.line(115,x-8,y-10,x+8,y-10,x+8,y+10,x-8,y+10,x-8,y-10)
    b.oval(69,x-4,y-5,x+4,y+3)
    if not pressed:
        # A shadow under the stamp while it is in the air, shrinking as it comes down.
        h=max(0,CORNER[1]-y)
        if 0<h<60:
            b.oval(87,x-8+h/10,CORNER[1]+8,x+8-h/10,CORNER[1]+11)


def reach_limit():
    """Shoulder-to-wrist length at which the elbow opens to MAX_BEND."""
    return math.sqrt(UPPER**2+FORE**2-2*UPPER*FORE*math.cos(math.radians(MAX_BEND)))


def shoulder(side,wrist):
    """The shoulder comes forward toward a long reach, up to SHOULDER_GIVE, so the elbow keeps its bend."""
    s=np.array(SHOULDERS[side],float)
    d=np.array(wrist,float)-s
    flat=np.linalg.norm(d)
    excess=math.hypot(flat,DEPTH)-reach_limit()
    if excess<=0:
        return tuple(s)
    # Moving the shoulder in the picture plane shortens the 3D reach by about flat/length per pixel.
    shift=min(SHOULDER_GIVE,excess*math.hypot(flat,DEPTH)/flat)
    return tuple(s+d/flat*shift)


def bend(side,wrist):
    """Elbow angle in degrees for this wrist, after the shoulder has come forward."""
    s=np.array([*shoulder(side,wrist),0.])
    length=np.linalg.norm(np.array([*wrist,float(DEPTH)])-s)
    c=(UPPER**2+FORE**2-length**2)/(2*UPPER*FORE)
    return math.degrees(math.acos(max(-1,min(1,c))))


def elbow_point(shoulder,side,wrist):
    s=np.array([*shoulder,0.])
    w=np.array([*wrist,float(DEPTH)])
    d=w-s
    length=min(np.linalg.norm(d),UPPER+FORE-.5)
    u=d/np.linalg.norm(d)
    along=(UPPER**2-FORE**2+length**2)/(2*length)
    pole=np.array([side,.74,-.25])
    normal=pole-u*np.dot(pole,u)
    return s+along*u+math.sqrt(max(0,UPPER**2-along**2))*normal/np.linalg.norm(normal)


def arm(b,side,wrist,t):
    top=shoulder(side,wrist)
    elbow=elbow_point(top,side,wrist)[:2]
    b.line(39,*top,*elbow,*wrist,w=23)
    b.line(82,*top,*elbow,*wrist,w=19)
    b.dot(82,*elbow,9)
    if side==1:
        # A rounded deltoid rolls over the fixed shirt. Cover the square
        # line start and carry the sleeve seam with the moving shoulder.
        x,y=top
        # Bridge from the collar to the tangent of the upper sleeve.
        direction=elbow-np.array(top)
        u=direction/np.linalg.norm(direction)
        n=np.array([u[1],-u[0]])
        end=np.array(top)+u*17
        b.poly(39,234,134,x-3,y-13,*(end+11*n),*(end-11*n),x-8,y+9,234,154)
        b.poly(82,234,138,x-3,y-11,*(end+9*n),*(end-9*n),x-8,y+7,234,152)
        b.line(82,x-12,y-1,*end,w=14)
        b.line(82,*top,*(end+5*u),w=16)
        b.line(84,x-7,y-7,x-2,y-8,x+5,y-5,w=2)
        b.line(39,x-6,y+5,x,y+9,x+3,y+10,w=2)
    w=np.array(wrist,float); e=np.array(elbow,float)
    d=(w-e)/np.linalg.norm(w-e); n=np.array([-d[1],d[0]])
    b.line(107,*(w-d*3+n*10),*(w-d*3-n*10),w=3)


def girl(b,t):
    f=face_params(t)
    hx,hy=HEAD[0],HEAD[1]+round(f['lift'])+round(f['down']/2)
    b.poly(39,70,200,92,152,140,134,236,134,260,145,282,200)
    b.poly(82,74,200,95,155,142,138,234,138,257,148,278,200)
    b.box(48,hx-16,hy+40,hx+16,140)
    b.box(57,hx-13,hy+40,hx+13,140)
    b.oval(36,hx-HEAD_R-8,hy-HEAD_R-10,hx+HEAD_R+8,hy+HEAD_R-14)
    b.oval(48,hx-HEAD_R,hy-HEAD_R,hx+HEAD_R,hy+HEAD_R+4)
    b.oval(57,hx-HEAD_R+2,hy-HEAD_R+2,hx+HEAD_R-2,hy+HEAD_R+2)
    for x in (-HEAD_R-2,HEAD_R+2):
        b.oval(48,hx+x-8,hy-6,hx+x+8,hy+16)
        b.oval(57,hx+x-6,hy-4,hx+x+6,hy+14)
    # Hair: a low bun line and a side part.
    b.poly(36,hx-HEAD_R-4,hy-4,hx-HEAD_R+4,hy-40,hx-20,hy-HEAD_R-8,hx+30,hy-HEAD_R-6,hx+HEAD_R+2,hy-30,
           hx+HEAD_R+4,hy-2,hx+40,hy-30,hx+6,hy-38,hx-30,hy-32)
    b.dot(36,hx+34,hy-HEAD_R-6,16)
    b.line(30,hx-10,hy-46,hx+20,hy-52,w=2)
    for x,inner in [(-26,1),(26,-1)]:
        e=Brush(b,hx+x,hy-4)
        # inner=-1 is the screen-right eye, the side that leads; its brow also lifts higher.
        lead=inner<0
        smile=f['smile_lead'] if lead else f['smile']
        p=dict(open=1.05*(1-f['shut']),squint=.1+.4*smile*track(t,(GLANCE_END-4,1),(GLANCE_END+6,.15)),look=f['look'],look_y=f['down'],
               worry=-2*(f['focus'] if lead else f['focus_lag']),**{'raise':(3 if lead else 1.5)*smile})
        eye(e,16,p,inner,dict(line=24,white=69,iris=6,pupil=36,shine=45,brow=18,skin=57,crease=59))
    b.line(48,hx+2,hy+8,hx-3,hy+24,hx+4,hy+25,w=2)
    for x in (-33,33):
        b.oval(59,hx+x-8,hy+22,hx+x+8,hy+30)
    m=Brush(b,hx-12,hy-4)
    m.line(48,*mouth_line(f),w=3)
    lip=round(46+(f['smile']+f['smile_lead'])/2)
    m.line(59,8,lip,17,lip)
    if min(f['focus'],f['focus_lag'])>.5:
        m.line(59,11,50,14,50)


def steady_hand(b,t):
    wrist,tips,thumb,pressed=steady(t)
    p=pressure(t)
    arm(b,-1,(wrist[0]-4,wrist[1]-6),t)
    b.oval(48,wrist[0]-18,wrist[1]-8,wrist[0]+20,wrist[1]+14)
    b.oval(57,wrist[0]-16,wrist[1]-6,wrist[0]+18,wrist[1]+12)
    b.line(48,wrist[0]+12,wrist[1]+4,*thumb,w=9)
    b.line(57,wrist[0]+12,wrist[1]+4,*thumb,w=6)
    dp=max(0,p-.35)
    for x,y in tips:
        b.line(48,wrist[0]+(x-wrist[0])*.3,wrist[1]+8,x,y,w=9)
        b.line(57,wrist[0]+(x-wrist[0])*.3,wrist[1]+8,x,y,w=6)
        if pressed:
            b.oval(59,x-4,y+2,x+4+2*dp,y+5)
            b.oval(60,x-3,y-1,x+3+3*dp,y+3+1.5*dp)
        b.line(60 if p>.6 else 56,x-2,y-6,x+2,y-6)


def grip_pressure(t):
    """How hard the stamp hand bears down: the press and the rub, then it lets go."""
    return track(t,(DOWN,0),(0,1),(RUB_END,1),(AWAY,0))


def grip_fingers(t):
    """Index, then middle, ring and little finger: (root, joint, tip, planted). The index pad holds the stamp's
    far edge as the brace. The curled fingers sit lower in a fist as the hand presses and rock against the thumb
    during the rub: when the thumb pushes left their tips go right, then back."""
    wrist,thumb,index=stamp_hand(t)
    p=grip_pressure(t)
    rub=thumb[0]-stamp_path(t)[0] if t<AWAY else 0
    fingers=[]
    root=(wrist[0]-8,wrist[1]+10)
    mid=((root[0]+index[0])/2,(root[1]+index[1])/2)
    dx,dy=index[0]-root[0],index[1]-root[1]
    n=math.hypot(dx,dy) or 1
    # The index knuckle rises off the paper as the pad bears down.
    joint=(mid[0]+dy/n*(2+3*p),mid[1]-dx/n*(2+3*p))
    fingers.append((root,joint,index,p>.2))
    for i in range(3):
        # The short outer digit folds higher. Bring the knuckles together
        # under pressure and rotate the distal segments back into the palm.
        r=(wrist[0]+1+5*i,wrist[1]+10-i)
        j=(r[0]+1-.25*rub-i*p*.5,r[1]+7-i+2*p)
        tip=(j[0]-2-.45*rub,j[1]+4-4*p-i*.5)
        fingers.append((r,j,tip,False))
    return fingers


def stamp_hand_draw(b,t,part):
    wrist,thumb,index=stamp_hand(t)
    if part=='under':
        arm(b,1,(wrist[0]+4,wrist[1]-6),t)
        b.oval(48,wrist[0]-16,wrist[1]-8,wrist[0]+18,wrist[1]+16)
        b.oval(57,wrist[0]-14,wrist[1]-6,wrist[0]+16,wrist[1]+14)
        index_finger,*curled=grip_fingers(t)
        # Outline the fist as a group. Only short creases separate the
        # overlapping knuckles, leaving the index free to brace the stamp.
        for colour,radius in ((48,5),(57,4)):
            for root,joint,tip,_ in reversed(curled):
                b.line(colour,*root,*joint,*tip,w=2*radius)
                b.dot(colour,*joint,radius)
                b.dot(colour,*tip,radius-1)
        for _,(x,y),_,_ in curled[1:]:
            b.line(48,x-2,y+3,x-3,y,x-2,y-2)
        for _,(x,y),_,_ in curled:
            b.line(59,x-1,y-3,x+1,y-3)
        root,joint,tip,planted=index_finger
        for colour,width in ((48,8),(57,5)):
            b.line(colour,*root,*joint,*tip,w=width)
            b.dot(colour,*joint,width//2)
            b.dot(colour,*tip,width//2)
        if planted:
            b.oval(60,tip[0]-3,tip[1]-1,tip[0]+3,tip[1]+3)
    else:
        base=(wrist[0]-12,wrist[1]+2)
        for colour,width in ((48,10),(57,7)):
            b.line(colour,*base,*thumb,w=width)
            b.dot(colour,*thumb,width/2)
        # Contact flattens the pad. The crease follows the turning thumb.
        load=grip_pressure(t)
        x,y=thumb
        b.oval(60,x-3-load,y-3,x+3+load,y+3)
        if isinstance(b,DetailPen):
            dx,dy=base[0]-x,base[1]-y
            cx,cy=x+.45*dx,y+.45*dy
            b.line(59,cx-2,cy-dx/8,cx,cy+1,cx+2,cy+dx/8,w=.65)
            b.line(56,x-1.5,y-1,x+.5,y-1.5,w=.6)


def scene(b,t):
    room(b)
    girl(b,t)
    table(b)
    envelope(b)
    steady_hand(b,t)
    stamp_hand_draw(b,t,'under')
    stamp(b,t)
    stamp_hand_draw(b,t,'thumb')


class DetailPen(Pen):
    """Close insert on the stamp: the same drawing commands reprojected at 3x around the corner, on the
    native grid, so the thumb, index brace and fingers are drawn, not scaled pixels."""
    scale=3
    centre=(CORNER[0]+12,CORNER[1]-4)

    def pts(self,xy):
        cx,cy=self.centre
        return [(round(240+(x-cx)*self.scale),round(135+(y-cy)*self.scale))
                for x,y in zip(xy[::2],xy[1::2])]

    def line(self,c,*xy,w=1):
        super().line(c,*xy,w=round(w*self.scale))

    def dot(self,c,x,y,r):
        self.oval(c,x-r,y-r,x+r,y+r)


def paint(plan,s,coords,rough):
    t=drawing_time(s.dt,plan)
    pen=DetailPen if INSERT_IN<=s.dt<INSERT_OUT else Pen
    b=pen(Image.new('L',(480,270)))
    scene(b,t)
    return b.image


def sound(stems,t,x,k,rng):
    """Fingertips settle on paper; the engine's contact hit is the stamp going down; a dry rub as the thumb
    smooths it."""
    stems['foley']*=.45
    start=k+PRESS*1600
    u=t[:len(t)-start]
    tap=.07*np.exp(-55*u)*(np.sin(2*np.pi*210*u)+.6*rng.normal(size=len(u)))
    stems['foley'][start:]+=tap[:,None]*[1,.8]
    friction,ticks=rub_texture(rng)
    start=k+RUB*1600
    stems['foley'][start:start+len(friction)]+=(friction+ticks)[:,None]*[.8,1]


def rub_texture(rng,rate=48000,fps=30):
    """Thumb on paper from RUB to RUB_END, as two parts. Friction: high-passed noise whose level follows the
    thumb's speed, so it swells mid-stroke and dies where the thumb stops. Ticks: a short dry catch as the skin
    grips and turns at each reversal."""
    n=(RUB_END-RUB)*rate//fps
    frame=RUB+np.arange(n)*fps/rate
    x=np.array([rub_offset(f) for f in frame])
    speed=np.abs(np.gradient(x))*rate/fps
    noise=rng.normal(size=n)
    friction=.02*speed/speed.max()*(noise-np.concatenate([[0],noise[:-1]]))
    ticks=np.zeros(n)
    # A short band of paper noise takes over as the thumb changes
    # direction. Vary its grain without introducing a repeated pitch.
    for r,width,gain in zip(REVERSALS,(7,9,8),(.019,.021,.014)):
        i=(r-RUB)*rate//fps
        size=min(n-i,round(.028*rate))
        u=(np.arange(size)+1)/rate
        grain=rng.normal(size=size)
        def smooth(window):
            return np.convolve(grain,np.ones(window)/window,mode='same')
        paper=smooth(width)-smooth(width*4)
        attack=1-np.exp(-u/.0015)
        envelope=attack*np.exp(-u/.006)*np.minimum(1,(size/rate-u)/.004)
        ticks[i:i+size]=gain*envelope*paper/np.std(paper)
    return friction,ticks

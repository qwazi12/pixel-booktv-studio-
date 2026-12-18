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
    squash=min(4,round(pressure))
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
    # Merge the pad into the shaft, preserving a dark crease at the brass lip.
    t.line(57,tip-2,reach-12,tip,reach-3,w=14)
    t.line(48,left+2,reach-4,left,reach,left+3,reach+4,w=2)
    t.oval(60,tip-4,reach-8,tip+5,reach+1)
    if squash>=4:
        t.poly(61,tip-4,reach-5,tip+1,reach-7,tip+4,reach-4,
               tip+3,reach-1,tip-3,reach,tip-5,reach-2)
    t.line(60,78,-12,78,-4,w=2)


# Side view of the reach (Stage 1 study). She stands right of the jar facing left, the same side the
# insert's sleeve enters from. One clock with the insert: palm and finger curl come from pose(t), and the
# cut to the insert falls as the hand settles on the lid.
SIDE_START, SIDE_END = -110, -72
UPPER, FORE = 100, 92             # upper arm and forearm, native px
LID_X, LID_Y, LID_W = 136, 142, 21  # side-view lid centre top and half-width
JAR_W, JAR_TOP, JAR_FOOT = 24, 150, 208  # lid to jar width as in the insert (74:83)


def side_rig(t):
    """Shoulder, elbow and wrist for the side view. Two-bone solve with the elbow always on the same side
    of the shoulder-wrist line (behind her at rest, below the arm in the reach), so the bend cannot flip."""
    sh=np.array([track(t,(-110,372),(-80,324)),track(t,(-110,170),(-80,160))])
    # The wrist swings on an arc about the shoulder at nearly constant reach, from hanging at her side to
    # just above the lid, then settles onto it. Keeping the reach steady keeps the elbow turning with the
    # arm instead of swinging through the bend.
    ang=math.radians(track(t,(-110,108),(-84,194),(-80,196),(-72,190.6)))
    reach=track(t,(-110,142),(-95,119),(-82,158),(-72,163))
    wr=sh+reach*np.array([math.cos(ang),math.sin(ang)])
    d=wr-sh
    dist=min(np.linalg.norm(d),UPPER+FORE-1)
    u=d/np.linalg.norm(d)
    wr=sh+u*dist
    a=(UPPER**2-FORE**2+dist**2)/(2*dist)
    h=math.sqrt(max(UPPER**2-a*a,0))
    el=sh+u*a+np.array([u[1],-u[0]])*h
    return sh,el,wr


def side_head(t,sh):
    """Head centre and forward tilt: she leans into the reach and drops her chin to the jar."""
    tilt=track(t,(-104,0),(-86,.2),(-72,.24))
    return sh+np.array([8,-80+12*tilt]),tilt


def side_gaze(t):
    """Where she looks: the lid. The iris leads the head, so it is clamped to the eye."""
    return np.array([LID_X,LID_Y])


def limb(b,pts,c_edge,c_fill):
    """Tapered sleeve along (point, half-width) pairs with rounded joints."""
    for c,grow in ((c_edge,2),(c_fill,0)):
        for (p,r),(q,s) in zip(pts,pts[1:]):
            d=q-p
            n=np.array([-d[1],d[0]])/np.linalg.norm(d)
            quad=[p+n*(r+grow),q+n*(s+grow),q-n*(s+grow),p-n*(r+grow)]
            b.poly(c,*[v for xy in quad for v in xy])
        for p,r in pts[1:-1]:
            b.oval(c,p[0]-r-grow,p[1]-r-grow,p[0]+r+grow,p[1]+r+grow)


def side_jar(b,t):
    b.oval(18,LID_X-46,JAR_FOOT-5,LID_X+50,JAR_FOOT+7)
    j=b.move(LID_X,0)
    for w,c in [(JAR_W+3,36),(JAR_W+1,41),(JAR_W-2,105),(JAR_W-6,0)]:
        j.box(c,-w,JAR_TOP+10,w,JAR_FOOT-6)
        j.oval(c,-w,JAR_FOOT-14,w,JAR_FOOT+1)
        j.oval(c,-w,JAR_TOP+4,w,JAR_TOP+18)
        j.box(c,-(LID_W-JAR_W+w),JAR_TOP-2,LID_W-JAR_W+w,JAR_TOP+8)
    j.line(4,-JAR_W,JAR_TOP+14,-JAR_W,JAR_FOOT-8,w=2)
    j.line(43,-JAR_W+5,JAR_TOP+16,-JAR_W+5,JAR_TOP+34,w=2)
    j.line(3,JAR_W,JAR_TOP+16,JAR_W,JAR_FOOT-9,w=2)
    # The firefly is the insert's, mapped into the smaller side-view glass.
    fx,fy=fly_insert(t)
    glow(b,LID_X+(fx-148)*.29,JAR_TOP+12+(fy-139)*.5,t)
    # Brass lid: rolled side and top, seen level.
    l=b.move(LID_X,LID_Y)
    l.box(20,-LID_W,2,LID_W,9)
    l.oval(23,-LID_W,-3,LID_W,5)
    l.line(54,-LID_W+4,-1,LID_W-6,-1)
    for i in range(-LID_W+3,LID_W,4):
        l.line(23,i,4,i,8)


def side_hand(b,wrist,fore_dir,palm,curls):
    """Profile hand at the wrist: palm along the forearm until it turns flat over the lid, fingers curling
    over the lid's far (left) edge and the thumb pressing its near (right) edge: the opposing grip."""
    flat=np.array([-1.0,0.0])
    f=fore_dir*(1-palm)+flat*palm
    f=f/np.linalg.norm(f)
    n=np.array([f[1],-f[0]]) if f[0]<0 else np.array([-f[1],f[0]])
    # Pre-shape for the grip while the hand travels: it fades out as the palm settles on the lid, so the
    # settled grip is drawn exactly as before.
    pre=track(palm,(0,1),(.85,0))
    # The wrist cocks back, so hand and forearm no longer make one straight wedge.
    cock=.42*pre
    f=f*math.cos(cock)-n*math.sin(cock)
    n=np.array([f[1],-f[0]]) if f[0]<0 else np.array([-f[1],f[0]])
    def at(x,y):
        return wrist+f*x+n*y
    def flat_pts(*xy):
        return [v for a,c in zip(xy[::2],xy[1::2]) for v in at(a,c)]
    # Thumb first, so the palm overlaps its root. On the approach it opens forward and down, away from
    # the fingers, so the hand reads as a C ready to take the lid between thumb and fingers.
    thumb_in=track(palm,(0,0),(.7,1))
    tip=at(4+2*thumb_in+20*pre,10+12*thumb_in+8*pre)
    root=at(10,4)
    b.line(48,*root,*tip,w=11)
    b.line(57,*root,*tip,w=8)
    b.oval(60,tip[0]-3,tip[1]-2,tip[0]+3,tip[1]+3)
    b.poly(48,*flat_pts(-2,-9,30,-9,36,-5,36,7,26,10,-2,9))
    b.poly(57,*flat_pts(0,-7,29,-7,34,-4,34,5,25,8,0,7))
    b.line(59,*at(4,-6),*at(28,-6),w=2)
    # Fingers far to near. On the approach the knuckles step back and down and each finger fans a little
    # further and bends softly at both joints, so three fingers read instead of one; settled, the third
    # finger lies exactly on the second.
    # Keep the fan through the wrist turn. Close the far pair first, then
    # overlap the two nearest fingers as their pads reach the same lip.
    fan=track(palm,(.16,1),(.4,.93),(.86,0))
    fingers=[]
    for i,c in enumerate(curls[:3]):
        j=min(i,1)
        k=at(32-3*j-5*fan*(i==2),-1+3*j+4*fan*(i==2))
        spread=.12*fan*i
        base=f*math.cos(spread)+n*math.sin(spread)
        soft=.32*fan*(1+.3*i)
        bend=c*1.55+soft
        mid=k+(base*math.cos(soft)+n*math.sin(soft))*17
        d=base*math.cos(bend)+n*math.sin(bend)
        tip=mid+d/np.linalg.norm(d)*(17-2*fan*(i==2))
        if fingers:
            # Native pad diameter is seven pixels. Ease the spacing into
            # deliberate overlap, without changing the settled grip.
            end=.77 if i==1 else .86
            spacing=track(palm,(.16,0),(.21,8),(.5 if i==1 else .69,8),(end,0))
            delta=max(0,fingers[-1][2][1]+spacing-tip[1])
            # Drop the knuckle with the curl so the distal segment does not stretch.
            k[1]+=delta*.65
            mid[1]+=delta
            tip[1]+=delta
        fingers.append((k,mid,tip))
    for i,(k,mid,tip) in enumerate(fingers):
        for col,w in ((48,10),(57,7)):
            b.line(col,*k,*mid,*tip,w=w)
        # Suppress slivers of highlight behind the nearer finger.
        covered=any(math.dist(tip,q)<7 for _,_,q in fingers[i+1:])
        if not covered or palm>=.85:
            b.oval(60,tip[0]-3,tip[1]-3,tip[0]+3,tip[1]+3)
    return at


def side(b,t):
    """The reach from the side, face, elbow and hand together."""
    x,y,palm,load,curls=pose(t)
    sh,el,wr=side_rig(t)
    side_jar(b,t)
    hc,tilt=side_head(t,sh)
    # Torso and shoulder, cut by the frame bottom.
    # A rounded shoulder and back, the chest a little forward of the shoulder joint.
    torso=[(-30,-4),(-22,-16),(0,-22),(24,-16),(40,0),(50,60),(56,140),(-46,140),(-40,60),(-34,20)]
    b.poly(39,*[v for a,c in torso for v in sh+[a,c]])
    b.poly(82,*[v for a,c in torso for v in sh+[a*.94,c+2]])
    b.line(107,*sh+[-34,30],*sh+[-38,130],w=4)
    # Neck and head, rotated forward by the tilt about the neck.
    neck=sh+np.array([-4,-18])
    c,s_=math.cos(-tilt),math.sin(-tilt)
    def r(px,py):
        return [neck[0]+(px*c-py*s_), neck[1]+(px*s_+py*c)]
    def hp(*xy):
        rel=hc-neck
        return [v for a,q in zip(xy[::2],xy[1::2]) for v in r(rel[0]+a,rel[1]+q)]
    b.poly(48,*r(-14,6),*r(14,4),*r(15,-22),*r(-11,-22))
    b.poly(57,*r(-12,6),*r(12,4),*r(13,-22),*r(-9,-22))
    # Hair mass behind, then the face profile looking left.
    for hx,hy,rr in [(10,-30,32),(24,-6,30),(-4,-44,24),(30,-36,20),(36,14,16)]:
        q=r(*(hc-neck+[hx,hy]))
        b.oval(36,q[0]-rr,q[1]-rr,q[0]+rr,q[1]+rr)
        b.oval(30,q[0]-rr+4,q[1]-rr+3,q[0]+rr-5,q[1]+rr-7)
    b.poly(48,*hp(-24,-34,-30,-14,-40,2,-38,6,-31,8,-33,14,-30,19,-32,22,-28,30,-12,38,14,30,16,-20,-6,-38))
    b.poly(57,*hp(-22,-32,-28,-14,-38,2,-36,5,-30,7,-31,14,-28,19,-30,22,-26,28,-12,36,12,28,14,-20,-6,-36))
    b.poly(58,*hp(-6,-36,14,-20,12,28,-2,32,2,0))
    b.line(48,*hp(-31,17,-24,18),w=2)
    b.oval(49,*hp(-20,4),*hp(-10,12))
    ear=hp(6,-4)
    b.oval(48,ear[0]-5,ear[1]-7,ear[0]+5,ear[1]+7)
    b.oval(57,ear[0]-3,ear[1]-5,ear[0]+3,ear[1]+5)
    b.poly(36,*hp(-24,-34,-6,-40,16,-26,14,-14,-4,-22,-20,-20,-26,-26))
    # Profile eye: almond with the iris at its front, turned down toward the lid.
    eye_at=np.array(hp(-21,-11))
    g=side_gaze(t)-eye_at
    g=g/np.linalg.norm(g)
    blinkk=blink(t,-96)
    if blinkk>.5:
        b.line(24,*hp(-27,-11,-15,-10),w=2)
    else:
        b.poly(69,*hp(-27,-11,-21,-16,-14,-12,-16,-7,-24,-7))
        ix,iy=eye_at+np.clip(g*[3,4],[-3,-1],[0,3])
        b.oval(6,ix-3,iy-3,ix+2,iy+3)
        b.oval(36,ix-2,iy-1,ix+1,iy+2)
        b.line(24,*hp(-28,-11,-21,-17,-13,-12),w=2)
    b.line(18,*hp(-30,-20,-22,-23,-12,-21),w=3)
    # The arm last, in front of her: sleeve to the cuff at the wrist, then the hand.
    limb(b,[(sh+[0,4],19),(el,14),(wr,10)],39,82)
    b.line(84,*(sh+[0,4]),*el,w=3)
    fd=(wr-el)/np.linalg.norm(wr-el)
    side_hand(b,wr,fd,palm,curls)
    cuff=np.array([fd[1],-fd[0]])
    b.line(107,*(wr-fd*4+cuff*10),*(wr-fd*4-cuff*10),w=3)


def paint(plan,s,coords,rough):
    t=drawing_time(s.dt,plan)
    b=Pen(Image.new('L',(480,270)))
    garden(b,t)
    if SIDE_START<=s.dt<SIDE_END:
        side(b,t)
    elif -100<=s.dt<74:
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

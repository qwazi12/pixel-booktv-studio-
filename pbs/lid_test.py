"""Run python3 -m pbs.lid_test. Check grip, glass separation and landing after AAC mux."""
import json
import subprocess as sp
from pathlib import Path
import numpy as np
import soundfile as sf
from PIL import Image
from scipy.signal import correlate
from episodes.jar_lift import shots
from episodes.jar_lift.shots import Pen, pickup, pose, fly_insert, fly_return, eyeline, head, glance, EYE_Y
from pbs.acting import drawing_time
from pbs.grip import joints, LID
from pbs.shot_test import build
from pbs.shot_audio import levels


def pads():
    for t in range(-70,9):
        x,y,palm,load,curls=pose(t)
        assert palm==1 and min(curls)==1
        b=Pen(Image.new('L',(480,270)))
        pickup(b,t)
        for i,c in enumerate(curls):
            dx,dy=joints(LID,i,c,load,palm=palm)[2]
            expected=61 if load>=4 and i<2 else 60
            assert b.image.getpixel((x+dx,y+dy))==expected,(t,i)
        assert b.image.getpixel((x+78,y+load-7))==60,t
    assert pose(-55)[1]==123 and pose(-54)[1]==122
    assert pose(-1)[1]<213 and pose(0)[1]==213
    released=Pen(Image.new('L',(480,270)))
    pickup(released,36)
    assert not np.isin(np.asarray(released.image)[203:243,272:419],[57,60,61]).any()
    assert pose(36)[:3]==(345,213,0) and max(pose(36)[4])==0


def thumb():
    """The opposing pad shows on the lid's right edge, wider once loaded and larger as the lid rises."""
    sizes={}
    for t in (-66,-40):
        x,y,palm,load,curls=pose(t)
        b=Pen(Image.new('L',(480,270)))
        pickup(b,t)
        a=np.asarray(b.image)
        # Skin to the right of the lid's rim, at and below the rim's height.
        region=a[y-4:y+40,x+72:x+102]
        sizes[t]=int(np.isin(region,[57,60]).sum())
        assert sizes[t]>=120,(t,sizes[t])
    assert sizes[-40]>sizes[-66],sizes
    return sizes


def pressure_test():
    """Measure the exposed pad, not the authored pressure curve."""
    widths={}
    for t in (-66,-54,-51,-40,3,10):
        x,y,*_=pose(t)
        b=Pen(Image.new('L',(480,270)))
        pickup(b,t)
        pad=np.asarray(b.image)[y-5:y+39,x+73:x+110]
        widths[t]=int(np.where(np.isin(pad,[48,57,60,61]))[1].max()+1)
        assert ((pad==61).sum()>=40)==(t in (-54,-51,3)),t
        if t in (-54,-51,3):
            height,width=np.ptp(np.argwhere(pad==61),axis=0)+1
            assert width<=1.5*height,(t,width,height)
            assert (np.asarray(b.image)[y:y+22,x+66:x+73]==48).any(),t
    assert widths[-54]==widths[-51]>widths[-66]
    assert widths[-40]<widths[-54] and widths[3]>widths[10]


def firefly():
    """One flight across the return cut: it leaves the insert through the top, still climbing left,
    and enters her close-up from the bottom on the same heading. Her eyes follow it a few frames late."""
    plan=json.loads(Path(__file__).parent.parent.joinpath('episodes/jar_lift/episode.json').read_text())
    times=sorted({drawing_time(t,plan) for t in range(-100,74)})
    out=[t for t in times if fly_insert(t)[1]<-8]
    assert out and out[0]<=times[-1],'firefly must leave the insert before the cut'
    (x0,y0),(x1,y1)=fly_insert(56),fly_insert(66)
    (u0,v0),(u1,v1)=fly_return(74),fly_return(84)
    assert v0>270 and 250>v1, 'it enters from below'
    assert (x1-x0)<0 and (y1-y0)<0 and (u1-u0)<0 and (v1-v0)<0, 'same heading on both sides of the cut'
    for t in range(80,136,4):
        look,down=eyeline(t)
        fx,fy=fly_return(t-3)
        hx,hy=head(t)
        assert (fx<hx-32)==(look<0),(t,look)
        if 111<=t<120:  # blink covers the highlight
            continue
        b=Pen(Image.new('L',(480,270)))
        glance(b,t)
        for offset in (-88,24):
            x,y=round(hx)+offset,round(hy)+EYE_Y
            socket=np.asarray(b.image)[y-15:y+16,x-25:x+26]
            # Highlight centre sits 2.5 px right and 1.5 px above the gaze point.
            dots=np.argwhere(socket==45)
            assert len(dots)>0,t
            dy,dx=dots.mean(axis=0)-[13.5,27.5]
            assert abs(dy-np.clip((fy-y)/15,-3,4))<.6,(t,dy)
            assert abs(dx-np.clip((fx-hx+32)/20,-8,4))<.6,(t,dx)


def check(shift):
    path=build('jar_lift','flat',shift)
    def decode(*args):
        return sp.check_output(['ffmpeg','-v','error','-i',path,*args,'-'])
    frames=np.frombuffer(decode('-vf','scale=480:270:flags=area,format=gray','-f','rawvideo'),
                         np.uint8).reshape(300,270,480)
    contact=165+shift
    lift=contact-54
    # Glass appears beneath the trailing rim. The brass edge settles on the bench.
    assert frames[lift-1,152,148]<70 and frames[lift,152,148]>120
    assert frames[contact-1,241,345]<60 and frames[contact,241,345]>70
    audio=np.frombuffer(decode('-ac','1','-ar','48000','-f','f32le'),np.float32)
    wave,rate=sf.read(path.parent/'foley.wav')
    assert rate==48000 and np.flatnonzero(wave[:,0])[0]==lift*1600
    assert abs(len(audio)-480000)<1600
    for frame in (lift,contact):
        k=frame*1600
        lag=correlate(audio[k-800:k+4800],wave[k:k+4000].mean(axis=1),mode='valid').argmax()-800
        assert abs(lag)<48,(frame,lag)
        print(path.name,frame,'lag samples',lag)
    loud,peak=levels(path)
    print(path,loud,peak)
    assert abs(loud+14)<=.1 and peak<=-1.5
    return frames[lift-16:contact+38].astype(float)


SLEEVE=[39,82,84,107]
SKIN=[48,56,57,59,60,61]


def side_view():
    """The side view of the reach shares the insert's contact clock. On every exposed side drawing at
    0 and +6: the bones keep their lengths, the elbow never outruns the wrist, the cuff ends at the rig
    wrist, and her iris looks toward the lid. On the last side drawing the hand already holds the lid
    from both edges (fingertips over the far rim, thumb on the near rim), as the insert shows next."""
    plan=json.loads(Path(shots.__file__).with_name('episode.json').read_text())
    times=sorted({drawing_time(t,plan) for t in range(shots.SIDE_START,shots.SIDE_END)})
    assert drawing_time(shots.SIDE_END,plan)>=times[-1] and pose(shots.SIDE_END)[2]>.9
    assert times==list(range(shots.SIDE_START,shots.SIDE_END))
    last=None; worst=0
    max_step=0
    for t in times:
        sh,el,wr=shots.side_rig(t)
        assert abs(np.linalg.norm(el-sh)-shots.UPPER)<.5 and abs(np.linalg.norm(wr-el)-shots.FORE)<.5,t
        if last is not None:
            de,dw=np.linalg.norm(el-last[0]),np.linalg.norm(wr-last[1])
            assert de<=dw+1,(t,de,dw)
            max_step=max(max_step,dw)
            assert dw<=14,(t,dw)
            worst=max(worst,de-dw)
        last=(el,wr)
        b=Pen(Image.new('L',(480,270)))
        shots.side(b,t)
        a=np.asarray(b.image)
        if t<-78:
            # Fingertips must clear the glass before descending onto the brass lip.
            x,w=shots.LID_X,shots.JAR_W
            glass=a[shots.JAR_TOP+2:shots.JAR_FOOT,x-w:x+w+1]
            assert not np.isin(glass,SKIN).any(),t
        fd=(wr-el)/np.linalg.norm(wr-el)
        def px(p):
            x,y=np.round(p).astype(int)
            return a[y,x] if 0<=x<480 and 0<=y<270 else None
        behind,ahead=px(wr-fd*9),px(wr+fd*5)
        if behind is not None and ahead is not None:
            assert behind in SLEEVE and ahead in SKIN,(t,behind,ahead)
        iris=np.argwhere(a==6); white=np.argwhere(a==69)
        if len(iris):
            eye=white.mean(0) if len(white) else iris.mean(0)
            look=iris.mean(0)-eye
            to_lid=np.array([shots.LID_Y,shots.LID_X])-eye
            assert look[1]<0 and np.sign(look[0])==np.sign(to_lid[0]) or abs(look[0])<.5,(t,look)
    b=Pen(Image.new('L',(480,270)))
    shots.side(b,times[-1])
    a=np.asarray(b.image)
    row=a[shots.LID_Y:shots.LID_Y+8]
    far=row[:,shots.LID_X-shots.LID_W-3:shots.LID_X-shots.LID_W+3]
    near=row[:,shots.LID_X+shots.LID_W-3:shots.LID_X+shots.LID_W+5]
    assert np.isin(far,SKIN).sum()>=8 and np.isin(near,SKIN).sum()>=8,'opposing grip'
    rest=a[shots.LID_Y-6:shots.LID_Y-2,shots.LID_X-shots.LID_W:shots.LID_X+shots.LID_W]
    assert np.isin(rest,SKIN).sum()>=20,'palm on the lid at the cut'
    print('Peak wrist step',round(max_step,2),'px, glass clear on approach')
    return len(times),worst


def approach_shape():
    """While the hand travels to the lid (palm under 0.2, hand in frame) it is pre-shaped for the grip:
    three fanned fingertips and an open thumb, four separate pads. The control drew one straight wedge
    with at most two pads."""
    from scipy import ndimage
    plan=json.loads(Path(shots.__file__).with_name('episode.json').read_text())
    seen=0
    for t in sorted({drawing_time(t,plan) for t in range(shots.SIDE_START,shots.SIDE_END)}):
        sh,el,wr=shots.side_rig(t)
        x,y=np.round(wr).astype(int)
        if pose(t)[2]>=.2 or y>=262:
            continue
        b=Pen(Image.new('L',(480,270)))
        shots.side(b,t)
        region=np.asarray(b.image)[max(0,y-60):y+40,max(0,x-70):x+20]
        pads=ndimage.label(region==60)[1]
        assert pads==4,(t,pads)
        seen+=1
    assert seen>=10,seen
    return seen


def closing_shape():
    """Count readable pads through the turn, ignoring tiny partially hidden highlights."""
    from scipy.ndimage import label
    from types import SimpleNamespace
    plan=json.loads(Path(shots.__file__).parent.joinpath('episode.json').read_text())
    for t in range(-88,-72):
        expected=4 if t<=-81 else 3 if t<=-79 else 2
        for contact in (165,171):
            sample=SimpleNamespace(dt=t,n=t+contact)
            image=np.asarray(shots.paint(plan,sample,None,False))
            _,_,wrist=shots.side_rig(t)
            x,y=np.rint(wrist).astype(int)
            patch=image[y-65:y+50,x-80:x+18]
            groups=label(patch==60)[0]
            sizes=np.bincount(groups.ravel())[1:]
            assert (sizes>=12).sum()==expected,(sample.n,sizes)
            # The thumb must remain an independent pad on the wrist side.
            assert (patch[:, -52:]==60).sum()>=24,(sample.n,'thumb')
    print('PASS closure: four to three to two visible pads at both timings')


if __name__=='__main__':
    pads()
    closing_shape()
    sizes=thumb()
    pressure_test()
    firefly()
    drawings,elbow=side_view()
    shaped=approach_shape()
    error=np.abs(check(0)-check(6)).mean()
    assert error<1,error
    print('PASS four pads, thumb, compression, release, two sync points; opposing pad',sizes,'px; firefly one flight across the return cut with her eyes on it; side reach',drawings,'drawings hold bone lengths, cuff, eyeline and the opposing grip at the cut, elbow lead',round(elbow,1),'px; approach hand pre-shaped in',shaped,'drawings. Aligned error',error)

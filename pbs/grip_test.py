"""Render an original lid study and verify near/far ordering on both props."""
from pathlib import Path
import numpy as np
from PIL import Image
from pbs.engine.palette_candidate import CANDIDATE
from pbs.grip import BLOCK, LID, far, near, joints, finger_curls
from pbs.acting import track
from episodes.first_print.shots import Brush, insert, pose


def lid(t):
    b=Brush(Image.new('L',(320,240),5))
    b.box(15,0,190,319,239)
    b.oval(13,50,196,221,218)
    jar=b.move(130,125)
    jar.oval(39,-64,-7,64,87)
    jar.box(39,-63,21,63,67)
    jar.box(82,-60,16,60,69)
    jar.oval(82,-60,49,60,83)
    jar.oval(113,-59,-6,59,20)
    jar.oval(39,-50,-2,50,15)
    jar.line(84,-54,22,-54,64,w=4)
    jar.box(69,-40,25,41,65)
    jar.poly(27,-22,37,0,42,23,32,6,48,-7,58,-3,46)
    lift=track(t,(0,0),(20,51))
    rim=jar.move(0,-18-lift)
    g=track(t,(-110,0),(-87,1))
    far(rim,LID,g,0)
    rim.box(18,-73,-9,73,15)
    rim.oval(18,-73,1,73,24)
    rim.oval(22,-71,0,71,21)
    rim.box(22,-71,-7,71,11)
    rim.oval(23,-72,-20,72,5)
    for x in range(-68,70,6):
        rim.line(20,x,3,x,12)
    near(rim,LID,finger_curls(t),0,palm=g)
    return b,rim


def segments():
    """Proximal/distal length ratio for every finger, open and planted, light and full load.

    The guard is against long straight bars (distal much longer than proximal, as at 02ac166, about 0.45).
    No ceiling: mid-curl and the lid's curl over the rim foreshorten the distal segment on purpose.
    """
    for style in (BLOCK,LID):
        for i in range(4):
            for close in (0,.5,1):
                for load in (0,5,7):
                    (x,y),(u,v),(p,q)=joints(style,i,close,load,palm=close)
                    r=np.hypot(u-x,v-y)/np.hypot(p-u,q-v)
                    assert r>=.7,(style,i,close,load,round(r,2))


def approach():
    # A neighbouring finger can keep the mask connected even when the
    # tabletop shows through the index base. Check each bridge locally.
    for t in range(-112,-85):
        block=Brush(Image.new('L',(480,270)))
        insert(block,t)
        x,y,g,_=pose(t)
        jar,rim=lid(t)
        for style,b,u,v,palm in [(BLOCK,block,x,y-50,g),
                                  (LID,jar,rim.x,rim.y,track(t,(-110,0),(-87,1)))]:
            for i,curl in enumerate(finger_curls(t)):
                a,_mid,_pad=joints(style,i,curl,0,palm=palm)
                assert a==joints(style,i,0,0,palm=palm)[0]
                px=u+a[0]
                start=max(0,v-55-round(54*(1-palm)))
                stop=v+a[1]
                col=np.asarray(b.image)[start:stop+1,px]
                assert len(col)>0 and np.isin(col,[18,22,48,56,57,59,60,61,69]).all(),(t,i,col)


def main():
    approach()
    assert joints(BLOCK,0,1,0,palm=1)!=joints(LID,0,1,0,palm=1)
    segments()
    for t in range(-86,35):
        b=Brush(Image.new('L',(480,270)))
        insert(b,t)
        x,y,_,load=pose(t)
        jar,rim=lid(t)
        for style,image,u,v,force in [(BLOCK,b.image,x,y-50,load),
                                      (LID,jar.image,rim.x,rim.y,0)]:
            for i in range(4):
                px,py=joints(style,i,1,force,palm=1)[2]
                # Exclude the two taps from the planted-pad check.
                if style==BLOCK and i==2 and -28<t<-16:
                    continue
                assert image.getpixel((u+px,v+py)) in (60,61),(style,t,i)
            # Prop hides the far thumb, outside the near finger silhouettes.
            assert image.getpixel((u+67,v+6)) in (20,21,22)
    sheet=Image.new('RGB',(960,480))
    for j,t in enumerate([-110,-86,20]):
        b=Brush(Image.new('L',(480,270)))
        insert(b,t)
        x,y,*_=pose(t)
        crop=b.image.crop((x-135,0,x+185,240))
        for row,a in enumerate([crop,lid(t)[0].image]):
            sheet.paste(Image.fromarray(np.array(CANDIDATE,dtype=np.uint8)[np.asarray(a)]),(320*j,240*row))
    Path('build').mkdir(exist_ok=True)
    sheet.save('build/grip-proof.png')
    print('PASS: four visible pads, far thumb occlusion and finger segment ratios on block and lid')


if __name__=='__main__':
    main()

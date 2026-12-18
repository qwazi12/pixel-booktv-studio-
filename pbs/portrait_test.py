"""First Print return shot. Run python3 -m pbs.portrait_test."""
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from PIL import Image

from episodes.first_print import shots
from pbs.engine.palette_candidate import CANDIDATE
from pbs.acting import exposure, track


def main():
    # Record all actual mouth exposures, including the two cut boundaries.
    for contact in (195,201):
        events=[]
        last=None
        original=shots.quarter_features
        for frame in range(390):
            dt=frame-contact
            with patch.object(shots,'quarter_features',wraps=original) as draw:
                image=shots.paint({'drawing_hz':15},SimpleNamespace(n=frame,dt=dt),None,False)
            assert image.getextrema()[1] < len(CANDIDATE)
            t=exposure(dt,15)
            turning=t>0 and track(t,*shots.TURN)>0
            assert draw.call_count==int(dt>=87 and not turning)
            if dt<87 or turning:
                continue
            h,params,shape,ink,asym=draw.call_args.args
            if shape!=last:
                events.append((dt,shape))
                last=shape
            # Render the features alone at the actual tilt. Eye whites must
            # remain within the painted head, even at maximum surprise.
            head=shots.Brush(Image.new('L',(220,220),255),110,110)
            features=shots.Brush(Image.new('L',(220,220),255),110,110)
            head.tilt=features.tilt=h.tilt
            shots.quarter_head(head)
            original(features,params,shape,ink,asym)
            mask=np.asarray(features.image)==ink['white']
            assert (np.asarray(head.image)[mask]!=255).all()
            near=mask[92:130,80:140].sum()
            far=mask[92:130,145:175].sum()
            if params['open']>.65:
                assert 0<far<near,(frame,near,far)
            if dt in (110,111,112):
                assert far==near==0
        assert events==[(87,'press'),(98,'o'),(106,'part'),(110,'flat'),
                        (124,'smile'),(142,'grin')],events
        print('PASS return, socket bounds, blink and mouth holds',contact,events)
    turn()


def turn():
    """Three-quarter to frontal under the +170 blink: every in-between keeps the eyes inside the head and the
    nose moves one way only."""
    ink=dict(line=24,white=69,iris=24,pupil=49,shine=45,brow=48,skin=57,crease=59)
    p={'open':1,'squint':.3,'raise':2,'worry':0,'look':0,'look_y':0}
    noses=[]
    drawn=sorted({track(shots.exposure(dt,15),*shots.TURN) for dt in range(150,190)})
    assert drawn[0]==0 and drawn[-1]==1 and len(drawn)>=4,drawn
    for v in drawn[1:-1]:
        head=shots.Brush(Image.new('L',(220,220),255),110,110)
        features=shots.Brush(Image.new('L',(220,220),255),110,110)
        shots.turning_head(head,v)
        shots.turning_features(features,p,'grin',ink,2,v)
        mask=np.asarray(features.image)==ink['white']
        assert mask.any() and (np.asarray(head.image)[mask]!=255).all(),v
        nose=np.argwhere(np.asarray(features.image)==56)
        noses.append(nose[:,1].mean())
    assert all(a>b for a,b in zip(noses,noses[1:])),noses
    print('PASS turn in-betweens',[round(v,2) for v in drawn],'nose x',[round(n,1) for n in noses])


if __name__=='__main__':
    main()

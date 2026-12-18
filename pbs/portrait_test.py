"""First Print return shot. Run python3 -m pbs.portrait_test."""
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from PIL import Image

from episodes.first_print import shots
from pbs.engine.palette_candidate import CANDIDATE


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
            assert draw.call_count==int(dt>=87)
            if dt<87:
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
            if dt in (110,111,112,172,173):
                assert far==near==0
        assert events==[(87,'press'),(98,'o'),(106,'part'),(110,'flat'),
                        (124,'smile'),(142,'grin')],events
        print('PASS return, socket bounds, blink and mouth holds',contact,events)


if __name__=='__main__':
    main()

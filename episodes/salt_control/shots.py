"""Existing PBS stage control with exactly the same flat storyboard."""
from pathlib import Path
from functools import lru_cache
from types import SimpleNamespace
import numpy as np
from PIL import Image
from pbs.episode import Episode
from pbs.shot import validate, project, CANDIDATE

@lru_cache(maxsize=1)
def source():
    ep = Episode(Path(__file__).resolve().parents[1]/'salt_run')
    return ep.cfg, validate(ep.cfg), ep.module('shots')

def courier(t):
    p, action, art = source()
    n = round(t*30)
    dt = n-action.contact
    s = SimpleNamespace(n=n,t=t,dt=dt,phase=action.tick(n,p['drawing_hz']),
                        light=0<=dt<p['light']['frames'],fx=0<=dt<p['effects']['frames'])
    coords = project(p['camera'],[art.block(p,s)],'flat')[0]
    pixels = np.asarray(CANDIDATE,dtype=np.uint8)[np.asarray(art.paint(p,s,coords,False))]
    return {'layers':[(Image.fromarray(pixels).convert('RGBA'),1,0,0)],'cam':(240,135,1),'bloom':.22}

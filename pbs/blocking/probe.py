"""Run python3 -m pbs.blocking.probe from the project root."""
from pbs.shot import ROOT, project, validate
from pbs.episode import Episode
from types import SimpleNamespace
from time import perf_counter
import subprocess as sp
import numpy as np

episode=Episode(ROOT/'episodes/salt_run')
art=episode.module('shots')
plan=episode.cfg
camera=plan['camera']
action=validate(plan)
def compare(shift):
    frames=[]
    for n in range(300):
        dt=n-action.contact-shift
        sample=SimpleNamespace(t=n/30,dt=dt,phase=action.tick(n-shift,plan['drawing_hz']),
                               light=0<=dt<8,fx=0<=dt<25)
        frames.append(art.block(plan,sample))
    lines=[str(135/np.tan(np.deg2rad(camera['lens_deg']/2)))]
    for f in frames:
        lines.append(f"{f['yaw']} {f['height']} {f['distance']} {len(f['points'])}")
        lines.extend(' '.join(map(str,v)) for v in f['points'])
    payload='\n'.join(lines).encode()
    start=perf_counter()
    js=project(camera,frames,'three')
    mid=perf_counter()
    result=sp.check_output([ROOT/'build/probe'],input=payload)
    end=perf_counter()
    cpp=np.fromstring(result,sep=' ').reshape(-1,2)
    xyz=np.array([v or [np.nan,np.nan] for row in js for v in row])
    np.testing.assert_allclose(xyz,cpp,rtol=1e-9,atol=1e-7,equal_nan=True)
    print('shift',shift,'points',len(xyz),'Three',round(mid-start,3),'C++',round(end-mid,3),'max px',np.nanmax(abs(xyz-cpp)))
start=perf_counter()
sp.run(['clang++','-O2','-std=c++17','pbs/blocking/compare.cpp','-o','build/probe'],check=True)
print('compile',round(perf_counter()-start,3))
for shift in [0,0,6]:compare(shift)

"""Measure actual isolated drawing changes from the shared rigs. No camera motion."""
import scene as g
from scene import *
from itertools import groupby
import csv,hashlib,subprocess as sp
from collections import Counter
import soundfile as sf
def runs(seq):return [len(list(j)) for _,j in groupby(seq)]
def audit(f):
 s=json.loads(f.read_text());p=Path('out')/f.stem;pal=palette(s)
 log=list(csv.DictReader((p/'frames.csv').open()))
 assert len(log)==450 and sum(int(r['lit']) for r in log)==144
 stats=json.loads((p/'metrics.json').read_text())
 assert stats['surprise_frames']>=15
 hashes={}
 for label,n0,n1 in [('hand',75,135),('moth',150,208),('face',210,285),('grass',0,75),('door',135,174)]:
  seq=[]
  for n in range(n0,n1):
   row=log[n];g.s=s;g.n=n;g.t=n/30;g.q=float(row['pose_s']);g.w=float(row['wind_s']);g.m=float(row['flight_s']);g.cam=0;g.lit=False
   im=Image.new('L',(480,270),1);g.d=ImageDraw.Draw(im);view()
   if label=='hand':insert(False)
   if label=='grass':grass(True)
   if label=='face':face(218,118+round(6*ease((g.q-7.9)/.36)),4.3*s['face'],1 if g.q<7+s['hold']+.25 else (0 if g.q<8.22 else 2))
   if label=='door':shed(min(.99,.95*spring(max(0,g.q-4.5)*(.92+s['speed']*.7),1.05,.6)))
   if label=='moth':
    view(.82,-48,30);insect(*path(g.m),1+1.15*ease((g.m-5.7)/.55),g.m)
   seq.append(hashlib.sha256(pal[np.asarray(im)].tobytes()).hexdigest())
  h=runs(seq)
  hashes[label]={'window':[n0,n1],'distinct_per_s':round(len(set(seq))*30/(n1-n0),2),'runs_per_s':round(len(h)*30/(n1-n0),2),'holds':h}
 first,slow=[sf.read(p/(k+'-dialogue.wav'))[0] for k in ['narrated','retimed']]
 assert np.array_equal(first[600000:],slow[600000:]) and not np.array_equal(first[:600000],slow[:600000])
 assert np.max(abs(first[:120000]))==0 and np.max(abs(first[600000:602400]))>0
 assert np.flatnonzero(sf.read(p/'foley.wav')[0][:,0])[0]==B['contact']*1600
 tracks={}
 for k in ['film','silent','narrated','retimed']:
  fn=p/(k+'.mp4')
  m=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',fn]))['streams']
  assert (m[0]['width'],m[0]['height'],m[0]['nb_frames'],m[0]['r_frame_rate'])==(1920,1080,'450','30/1')
  assert len(m)==(1 if k=='silent' else 2)
  if k!='silent':
   assert abs(float(m[1]['duration'])-15)<.025
   assert abs(stats[k][0]+14)<.11 and stats[k][2]<=-1.5,(k,stats[k])
  tracks[k]=hashlib.sha256(fn.read_bytes()).hexdigest()
 stats['isolated']=hashes;stats['sha256']=tracks
 dest=Path('logs');dest.mkdir(exist_ok=True)
 (dest/(f.stem+'.json')).write_text(json.dumps(stats,indent=1)+'\n')
 (dest/(f.stem+'.csv')).write_bytes((p/'frames.csv').read_bytes())
 print(f.stem,stats['film'],[hashes[k]['distinct_per_s'] for k in hashes],flush=True)
if __name__=='__main__':
 for f in sys.argv[1:]:audit(Path(f))
